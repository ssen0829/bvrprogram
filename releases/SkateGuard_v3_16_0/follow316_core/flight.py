"""Wall 编队长机: 共享态势、编队相位状态机与各机机动规划(纯 Python)。

移植自 ``bvr_actor.actor_libs.wall_bt.flight``, 决策逻辑不变。差异只在输入与依赖:
``update`` 直接读 mission 原始帧(见 ``picture``), 常量与几何取自本包 ``geo``, 去掉了模块级共享注册表
(编队由 ``Player`` 持有, 每局新建)。

两架飞机的行为树共用同一个 ``WallFlight``: 在编队内信息完美共享的假设下, 长机决定编队相位、
脱离方式与目标分配, 两机执行同一条 BVR 时间线(Wall 的本质: 横队、同时投入、同时齐射、同时脱离)。
``update`` 每个仿真步只计算一次(先 tick 的树执行, 后 tick 的直接返回), 结果与 tick 顺序无关。

编队相位::

    PUSH ──出现航迹──► COMMIT ──齐射──► SUPPORT(Skate/Short Skate)──导弹转主动, 或 R ≤ DOR|MAR──► OUT
                        │                 └─本轮导弹全部结束且 R 仍大于脱离距离──► COMMIT(再攻击)
                        └──齐射(Banzai)──► NOTCH 15 s ──被锁定──► OUT / 未被锁定──► COMMIT(压迫)
    OUT ──≥ out_min_s 且(推算 R ≥ MRR、≥ out_max_s 或两机都受边界限制)──► RECOMMIT ──两机都看到敌机──► COMMIT
    COMMIT / RECOMMIT / NOTCH 中, 我机与非冷态敌机的距离进入脱离距离 ──► OUT

距离 R 一律按我方航迹计算(丢失的航迹按最后航向外推, 见 ``Track.position``)。
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from enum import Enum
from typing import Any, Dict, List, Mapping, Optional, Tuple

from . import geo
from .geo import ManeuverDirection, ManeuverType

from .config import OutPolicy, OutType, WallConfig
from .picture import (ENEMY_SIDE, AxisFrame, Jet, OwnMissile, Track, aircraft_number, aircraft_side,
                      aspect_off_deg, centroid, merge_missiles, merge_tracks, off_boresight_deg,
                      read_jets, read_kills)

#: target_select 中不对应任何可见目标的索引: 本步不指定新目标, 机动沿用原参考(机动文档 4.2)
INVALID_TARGET_INDEX = 10

#: 进攻类预设(0-3)。目标不可见时规划器缓存 5 s, 过期后原地盘旋, 目标重新可见后自动恢复
OFFENSIVE = frozenset({ManeuverType.DIRECT_APPROACH, ManeuverType.FAST_APPROACH,
                       ManeuverType.OFFSET_APPROACH, ManeuverType.CRANK_SUPPORT})

_M, _D = ManeuverType, ManeuverDirection
_SLOT_CROSS_M = 2000.0        # 两机横向交叉超过该距离时重新分配左右位置
_EXTEND_SPEED_MPS = 350.0     # 估计脱离航向越界时间用的速度下限(EXTEND 指令 M1.10)
_BEAM_SPEED_MPS = 300.0       # 估计侧切航向越界时间用的速度下限
_ON_COURSE_DEG = 20.0         # 盲转中机头与威胁方向夹角不大于该值即改平推进(爬升占位锁定进入航向)
_OFF_COURSE_DEG = 60.0        # 推进中夹角大于该值(威胁移出雷达视场)时重新盲转
_BEHIND_DEG = 170.0           # 盲转时威胁几乎正后方(脱离之后): 继续向外转满一圈, 横队间隔基本不变
#: 显式方向同时决定转入方向(机动文档 4.3)。按该方向转入超过 180° + 余量时改发 AUTO(由规划器取近侧);
#: 脱离允许多转 30°, 以保持双机各自向外转
_LONG_TURN_SLACK_DEG = {ManeuverType.EXTEND: 30.0}


class FlightPhase(str, Enum):
    PUSH = "push"            # 尚无航迹: 沿威胁轴推进并爬升
    COMMIT = "commit"        # 横队投入, 等长机齐射口令
    SUPPORT = "support"      # 齐射后向外 45° 支援导弹
    NOTCH = "notch"          # Banzai: 双机反向侧切
    OUT = "out"              # 脱离
    RECOMMIT = "recommit"    # 再投入: 盲转回威胁方向并重新获得航迹


class Slot(str, Enum):
    LEFT = "left"            # 面向威胁时在左侧
    RIGHT = "right"
    SINGLE = "single"        # 单机(僚机已损失)


@dataclass
class Choice:
    """一架飞机本 tick 的动作。``target`` 为目标名, 由叶子节点转换为 target_select 索引。"""

    maneuver: Optional[ManeuverType]          # None: 不提交新机动, 继续当前机动
    direction: Optional[ManeuverDirection] = None
    target: Optional[str] = None
    launch: bool = False
    reason: str = ""
    held: bool = False                        # 编队保持的最短保持时间内沿用了上一次选择


@dataclass
class _JetMemory:
    choice: Optional[Choice] = None           # 最近一次提交的机动
    choice_time: float = -math.inf            # 该机动(动作/方向/目标)开始的时间
    turn_direction: Optional[ManeuverDirection] = None   # 盲转的转向, 在一个相位内锁定
    shot_time: float = -math.inf              # 最近一次发射指令的时间
    guarded: Optional[Tuple[Any, Any, Any]] = None       # 因长转弯改发 AUTO 的(机动, 方向, 目标)


class WallFlight:
    """一个阵营的 Wall 编队(长机视角)。见模块说明。"""

    def __init__(self, side: str, config: Optional[WallConfig] = None) -> None:
        if side not in ENEMY_SIDE:
            raise ValueError(f"unknown side {side!r}")
        self.side, self.enemy = side, ENEMY_SIDE[side]
        self.cfg = config or WallConfig()
        self.episode = 0
        self.reset()

    def reset(self) -> None:
        """清空本局状态(新一局开始时自动调用)。"""
        self.step_index: Optional[int] = None
        self.time: Optional[float] = None
        self.phase = FlightPhase.PUSH
        self.phase_since = 0.0
        self.out_type: Optional[OutType] = None
        self.jets: Dict[str, Jet] = {}
        self.tracks: Dict[str, Track] = {}
        self.kills: set = set()
        self.missiles: Dict[str, OwnMissile] = {}
        self.launched: Dict[str, int] = {}
        self.last_shot: Dict[Tuple[str, str], float] = {}
        self.cycle_shots: Dict[str, Tuple[str, float]] = {}
        self.volley_start: Optional[float] = None
        self.sort: Dict[str, str] = {}
        self.azimuth: Dict[str, str] = {}         # 方位分配(纵队时 sort 改为双机同一目标)
        self.trail: Optional[str] = None          # 敌机前后纵队时双机共同攻击的前方敌机
        self.slots: Dict[str, Slot] = {}
        self.axis = self._default_axis()
        self.frame: Optional[AxisFrame] = None
        self.along: Dict[str, float] = {}
        self.lateral: Dict[str, float] = {}
        self.memory: Dict[str, _JetMemory] = {}
        self.events: List[Dict[str, Any]] = []
        self.decisions: List[Dict[str, Any]] = []

    # =================================================================== per step

    def update(self, obs: Optional[Mapping[str, Any]], step_index: Optional[int]) -> None:
        """刷新本步态势并推进编队相位; 同一步内重复调用直接返回。``obs`` 为 mission 原始帧。"""
        if not isinstance(obs, Mapping):
            return
        now = float(obs.get("time") or 0.0)
        step = int(step_index or 0)
        if self.step_index is not None and (step < self.step_index or now < self.time):
            self.reset()
            self.episode += 1
        if self.step_index == step and self.time == now:
            return
        self.step_index, self.time = step, now
        self.jets = read_jets(obs, self.side)
        merge_tracks(obs, self.side, self.jets, self.tracks, now)
        for missile in merge_missiles(obs, self.side, self.missiles, now):
            key = (missile.shooter, missile.target)
            self.launched[missile.shooter] = self.launched.get(missile.shooter, 0) + 1
            self.last_shot[key] = max(self.last_shot.get(key, -math.inf), missile.launch_time)
            self._event("missile", missile=missile.name, shooter=missile.shooter, target=missile.target)
        for name in sorted(read_kills(obs, self.side) - self.kills):
            self.kills.add(name)
            self.tracks.pop(name, None)
            self._event("splash", target=name)
        self._update_geometry()
        if self.jets:
            self._advance_phase()

    # =================================================================== queries

    def is_down(self, pid: str) -> bool:
        return pid not in self.jets

    def mate(self, pid: str) -> Optional[str]:
        others = [name for name in self.jets if name != pid]
        return min(others, key=aircraft_number) if others else None

    def known_tracks(self) -> List[Track]:
        """未被击落且在 ``track_forget_s`` 内被看到过的敌机航迹(按名称排序)。"""
        now = self.time or 0.0
        return [t for name, t in sorted(self.tracks.items())
                if name not in self.kills and t.age(now) <= self.cfg.track_forget_s]

    def track_position(self, track: Track) -> Tuple[float, float]:
        return track.position(self.time or 0.0, self.cfg.track_coast_s)

    def range_to(self, pid: str, track: Track) -> float:
        jet = self.jets[pid]
        return geo.distance_m(jet.lat, jet.lon, *self.track_position(track))

    def sorted_track(self, pid: str) -> Optional[Track]:
        name = self.sort.get(pid)
        return None if name is None or name in self.kills else self.tracks.get(name)

    def target_range(self, pid: str) -> Optional[float]:
        track = self.sorted_track(pid)
        return None if track is None or pid not in self.jets else self.range_to(pid, track)

    def visible(self, pid: str, target: Optional[str]) -> bool:
        """``target`` 在本机自己的 targets 表中(只有这样才能用 target_select 选中)。"""
        jet = self.jets.get(pid)
        return bool(target) and jet is not None and target in jet.track_names

    def sees_bandit(self, pid: str) -> bool:
        jet = self.jets.get(pid)
        return jet is not None and any(aircraft_side(n) == self.enemy and n not in self.kills
                                       for n in jet.track_names)

    def target_index(self, pid: str, target: Optional[str]) -> int:
        """目标名在本机 targets 表中的索引; 不在表中时返回无效索引(机动保持原参考)。"""
        jet = self.jets.get(pid)
        if jet is None or not target or target not in jet.track_names:
            return INVALID_TARGET_INDEX
        return jet.track_names.index(target)

    def slot(self, pid: str) -> Slot:
        return self.slots.get(pid, Slot.SINGLE)

    def ahead_m(self, pid: str) -> Optional[float]:
        """在 BVR 时间线上领先僚机的距离(m); 单机时 None。

        两机都有分配目标时为"僚机到其目标的距离 − 本机到本机目标的距离": 敌机前后略有错开时两机仍同时
        到达 TR / DOR, 同时齐射与脱离; 前后纵队时两机都攻击前方敌机(见 ``_trail_lead``), 即对同一目标对齐。
        否则为沿威胁轴的位置差。
        """
        mate = self.mate(pid)
        if mate is None or pid not in self.along:
            return None
        mine, theirs = self.target_range(pid), self.target_range(mate)
        if mine is not None and theirs is not None:
            return theirs - mine
        return self.along[pid] - self.along[mate]

    def spacing_m(self) -> Optional[float]:
        if len(self.jets) != 2:
            return None
        first, second = self.jets
        return abs(self.lateral[first] - self.lateral[second])

    def outward(self, pid: str) -> ManeuverDirection:
        """面向威胁时偏置/侧切的外侧(偏置类 LEFT = 方位 − 偏置)。单机为 AUTO。"""
        return {Slot.LEFT: _D.LEFT, Slot.RIGHT: _D.RIGHT}.get(self.slot(pid), _D.AUTO)

    def inward(self, pid: str) -> ManeuverDirection:
        return {Slot.LEFT: _D.RIGHT, Slot.RIGHT: _D.LEFT}.get(self.slot(pid), _D.AUTO)

    def missiles_left(self, pid: str) -> int:
        jet = self.jets.get(pid)
        if jet is None:
            return 0
        if jet.missiles_left is not None:
            return jet.missiles_left
        return max(0, geo.MISSILES_PER_PLATFORM - self.launched.get(pid, 0))

    def armed(self) -> List[str]:
        return [name for name in sorted(self.jets) if self.missiles_left(name) > 0]

    def in_air_on(self, target: str) -> int:
        return sum(1 for m in self.missiles.values() if m.alive and m.target == target)

    def volley_missiles(self) -> List[OwnMissile]:
        if self.volley_start is None:
            return []
        return [m for m in self.missiles.values() if m.launch_time >= self.volley_start - 1.0]

    def presumed_enemies(self) -> int:
        """推定仍存活的敌机数: 想定为 2v2, 见过的敌机更多时以见过的为准, 减去已确认击落。"""
        seen = set(self.tracks) | self.kills
        return max(len(seen), geo.PLATFORMS_PER_SIDE) - len(self.kills)

    def aspect(self, track: Track, pid: str) -> Optional[float]:
        jet = self.jets[pid]
        return aspect_off_deg(track.heading, *self.track_position(track), jet.lat, jet.lon)

    def is_hot(self, track: Track, pid: str) -> bool:
        off = self.aspect(track, pid)
        return off is not None and off <= self.cfg.hot_aspect_deg

    def is_cold(self, track: Track, pid: str) -> bool:
        off = self.aspect(track, pid)
        return off is not None and off >= self.cfg.cold_aspect_deg

    def threat_range(self) -> Optional[float]:
        """任一我机到任一非冷态敌机的最近距离(决定脱离)。"""
        ranges = [self.range_to(pid, t) for pid in self.jets for t in self.known_tracks()
                  if not self.is_cold(t, pid)]
        return min(ranges) if ranges else None

    def nearest_range(self) -> Optional[float]:
        """任一我机到任一已知敌机的最近距离(不论姿态, 决定再投入)。"""
        ranges = [self.range_to(pid, t) for pid in self.jets for t in self.known_tracks()]
        return min(ranges) if ranges else None

    def threat_for(self, pid: str) -> Optional[Track]:
        """防御机动的参考威胁: 本机雷达上最近的敌机, 没有时取已知最近的敌机。"""
        known = self.known_tracks()
        pool = [t for t in known if self.visible(pid, t.name)] or known
        return min(pool, key=lambda t: self.range_to(pid, t)) if pool else None

    # =================================================================== volley

    def _shot_range(self) -> float:
        return self.cfg.shot_range_m(self.out_type or OutType.SKATE)

    def _out_range(self) -> float:
        return self.cfg.out_range_m(self.out_type or OutType.SKATE)

    def _out_label(self) -> str:
        return "DOR" if (self.out_type or OutType.SKATE) == OutType.SKATE else "MAR"

    def must_fire_range(self) -> float:
        """领先机最多等到该距离就不再等僚机; 不超过发射距离与脱离距离之差的一半。"""
        shot = self._shot_range()
        return shot - min(self.cfg.volley_hold_margin_m, 0.5 * max(shot - self._out_range(), 0.0))

    def volley_ready(self) -> bool:
        """长机的齐射口令: 有弹的飞机都已进入发射距离, 或其中一架已进入 ``must_fire_range``。"""
        if self.phase != FlightPhase.COMMIT:
            return False
        if self.volley_start is not None:
            return True          # 齐射已开始: 其余飞机进入发射距离即发射
        ranges = [r for r in (self.target_range(n) for n in self.armed()) if r is not None]
        if not ranges:
            return False
        return all(r <= self._shot_range() for r in ranges) or any(r <= self.must_fire_range() for r in ranges)

    def shot_window(self, pid: str) -> Tuple[bool, str]:
        """本机此刻能否对分配目标发射, 以及原因。"""
        cfg = self.cfg
        if not self.volley_ready():
            return False, "no volley call"
        if pid in self.cycle_shots:
            return False, "fired in this volley"
        if self.missiles_left(pid) <= 0:
            return False, "winchester"
        track = self.sorted_track(pid)
        if track is None or not self.visible(pid, track.name):
            return False, "sorted target not on own radar"
        rng = self.range_to(pid, track)
        if rng > self._shot_range():
            return False, f"{rng / 1000:.0f} km is outside the shot range"
        if off_boresight_deg(self.jets[pid], *self.track_position(track)) > cfg.launch_max_off_boresight_deg:
            return False, "target too far off the nose"
        if self.time - self.last_shot.get((pid, track.name), -math.inf) < cfg.same_target_interval_s:
            return False, "same-target interval"
        if self.in_air_on(track.name) >= cfg.max_in_air_per_target:
            return False, "enough missiles in the air on the target"
        if self.time - self._mem(pid).shot_time < cfg.launch_settle_s:
            return False, "launch pending"
        return True, f"FOX3 on {track.name} at {rng / 1000:.0f} km ({self.out_type.value})"

    def record_shot(self, pid: str, target: str) -> None:
        now = self.time
        self.last_shot[(pid, target)] = now
        self.cycle_shots[pid] = (target, now)
        if self.volley_start is None:
            self.volley_start = now
        self._mem(pid).shot_time = now
        rng, ahead, spacing = self.target_range(pid), self.ahead_m(pid), self.spacing_m()
        self._event("fox3", shooter=pid, target=target, out_type=self.out_type.value if self.out_type else None,
                    range_km=_km(rng), ahead_km=_km(ahead), spacing_km=_km(spacing))

    # =================================================================== planners

    def plan_push(self, pid: str) -> Choice:
        """无航迹: 沿威胁轴推进(见 ``plan_blind_turn``)。"""
        return self.plan_blind_turn(pid, "no track")

    def plan_keep_wall(self, pid: str, target: Optional[str] = None) -> Choice:
        """投入中的横队保持: 领先机偏置减慢接近, 落后机高速接近; 对齐后按横向间隔向内/外偏置。"""
        cfg = self.cfg
        target = target or self.sort.get(pid)
        if self.mate(pid) is None:
            return self._dwell(pid, Choice(_M.DIRECT_APPROACH, _D.AUTO, target, reason="single ship: direct approach"))
        ahead, spacing = self.ahead_m(pid), self.spacing_m()
        toward = self.outward(pid) if spacing < cfg.spacing_target_m else self.inward(pid)
        geometry = f"ahead {ahead / 1000:+.1f} km, spacing {spacing / 1000:.1f} km"
        rng = self.target_range(pid)
        if (self.phase == FlightPhase.COMMIT and rng is not None
                and rng <= self._shot_range() + cfg.nose_on_margin_m):
            # 临近发射: 暂停间隔修正, 机头对准目标; 领先机在必须发射距离之外仍偏置减速等僚机
            if ahead > cfg.align_tolerance_m and rng > self.must_fire_range():
                choice = Choice(_M.OFFSET_APPROACH, toward, target, reason=f"wall: {geometry}, hold for the wingman")
            elif ahead < -cfg.align_tolerance_m:
                choice = Choice(_M.FAST_APPROACH, _D.AUTO, target, reason=f"wall: {geometry}, nose on, catch up")
            else:
                choice = Choice(_M.DIRECT_APPROACH, _D.AUTO, target, reason=f"wall: {geometry}, nose on for the shot")
            return self._dwell(pid, choice)
        if ahead > cfg.align_crank_m:
            choice = Choice(_M.CRANK_SUPPORT, toward, target, reason=f"wall: {geometry}, crank to let the wingman up")
        elif ahead > cfg.align_tolerance_m:
            choice = Choice(_M.OFFSET_APPROACH, toward, target, reason=f"wall: {geometry}, offset to slow the closure")
        elif ahead < -cfg.align_tolerance_m:
            choice = Choice(_M.FAST_APPROACH, _D.AUTO, target, reason=f"wall: {geometry}, fast approach to catch up")
        elif spacing < cfg.spacing_min_m:
            choice = Choice(_M.OFFSET_APPROACH, self.outward(pid), target, reason=f"wall: {geometry}, offset outward")
        elif spacing > cfg.spacing_max_m:
            choice = Choice(_M.OFFSET_APPROACH, self.inward(pid), target, reason=f"wall: {geometry}, offset inward")
        else:
            choice = Choice(_M.DIRECT_APPROACH, _D.AUTO, target, reason=f"wall: {geometry}, line abreast")
        return self._dwell(pid, choice)

    def plan_support(self, pid: str) -> Choice:
        return Choice(_M.CRANK_SUPPORT, self.outward(pid), self.sort.get(pid),
                      reason=f"support ({self.out_type.value if self.out_type else '-'}): crank outward")

    def plan_lost(self, pid: str) -> Choice:
        """分配目标不在本机雷达上: 进攻类机动继续(规划器缓存/恢复); 否则对可见敌机保持横队或盲转。"""
        mem = self._mem(pid)
        track = self.sorted_track(pid)
        if (mem.choice is not None and mem.choice.maneuver in OFFENSIVE
                and track is not None and track.age(self.time or 0.0) <= 4.0):
            return Choice(None, None, None, reason="sorted target off my radar: keep the active maneuver")
        own = [t for t in self.known_tracks() if self.visible(pid, t.name)]
        if own:
            other = min(own, key=lambda t: self.range_to(pid, t))
            choice = self.plan_keep_wall(pid, other.name)
            choice.reason += f" (steering on {other.name})"
            return choice
        return self.plan_blind_turn(pid)

    def plan_notch(self, pid: str) -> Choice:
        track = self.sorted_track(pid) or self.threat_for(pid)
        return Choice(_M.BEAM_DEFEND, self.outward(pid), track.name if track else None,
                      reason=f"banzai: notch outward for {self.cfg.notch_time_s:.0f} s")

    def plan_out(self, pid: str) -> Choice:
        """脱离: 背离威胁延伸; 延伸航向即将越界时沿边界侧切(取余量大的一侧)。"""
        jet, guard = self.jets[pid], self.cfg.out_boundary_guard_s
        track = self.threat_for(pid)
        if track is None:
            return Choice(_M.ZONE_RESET, _D.AUTO, None, reason="out: no known threat, orbit")
        away = geo.bearing_deg(*self.track_position(track), jet.lat, jet.lon)
        room = self._room(jet, away, _EXTEND_SPEED_MPS)
        if room >= guard:
            # 两机各自向外转(左机 LEFT、右机 RIGHT)背离威胁; 转角过大时由长转弯保护改发 AUTO
            return Choice(_M.EXTEND, self.outward(pid), track.name,
                          reason=f"out ({self._out_label()}): extend away from {track.name}")
        rooms = {d: self._room(jet, away + 180.0 + (-90.0 if d == _D.LEFT else 90.0), _BEAM_SPEED_MPS)
                 for d in (_D.LEFT, _D.RIGHT)}
        side = max(rooms, key=lambda d: (rooms[d], d == self.outward(pid)))
        if not self.armed() and rooms[side] < guard:
            return Choice(_M.ZONE_RESET, _D.AUTO, None, reason="out: winchester and boxed in, orbit")
        return Choice(_M.BEAM_DEFEND, side, track.name,
                      reason=f"out: boundary in {room:.0f} s on the extend heading, drag {side.name.lower()}")

    def plan_blind_turn(self, pid: str, why: str = "recommit") -> Choice:
        """本机雷达上没有敌机时飞向威胁(最近的已知航迹, 没有时为威胁轴)。

        进攻类预设需要可见目标(否则降级盘旋), 因此: 机头已对准(≤20°)时爬升占位, 锁定进入航向推进并
        回到高高度层; 否则区域重置按锁定的方向连续转弯, 雷达扫过威胁方向后重新获得航迹。
        """
        jet, mem = self.jets[pid], self._mem(pid)
        track = self.nearest_track(pid)
        desired = self.axis if track is None else geo.bearing_deg(jet.lat, jet.lon, *self.track_position(track))
        diff = geo.signed_angle_diff(desired, jet.heading)
        pushing = mem.choice is not None and mem.choice.maneuver == _M.CLIMB_POSITION
        if abs(diff) <= (25.0 if pushing else 12.0):
            mem.turn_direction = None
            return Choice(_M.CLIMB_POSITION, _D.AUTO, None,
                          reason=f"{why}: threat {diff:+.0f} deg off the nose, push and climb")
        if mem.turn_direction is None:
            if abs(diff) >= _BEHIND_DEG and self.slot(pid) != Slot.SINGLE:
                # 威胁在正后方(脱离之后): 继续脱离时的向外转向(左机 LEFT、右机 RIGHT), 各自转满一圈,
                # 脱离转弯拉开的横向间隔在转回时收回, 横队间隔基本不变
                mem.turn_direction = self.outward(pid)
            else:
                mem.turn_direction = _D.RIGHT if diff >= 0.0 else _D.LEFT
        return Choice(_M.ZONE_RESET, mem.turn_direction, None,
                      reason=f"{why}: blind turn {mem.turn_direction.name.lower()}, threat {diff:+.0f} deg off the nose")

    def nearest_track(self, pid: str) -> Optional[Track]:
        known = self.known_tracks()
        return min(known, key=lambda t: self.range_to(pid, t)) if known else None

    # =================================================================== logging

    def commit(self, pid: str, choice: Choice, node: str) -> Choice:
        """叶子节点提交本 tick 的选择: 经过长转弯保护后记录, 返回实际下发的选择。"""
        choice = self._guard_turn(pid, choice)
        self.note(pid, choice, node)
        return choice

    def note(self, pid: str, choice: Choice, node: str) -> None:
        """记录本 tick 的选择(用于编队保持的最短保持时间与决策日志)。"""
        mem = self._mem(pid)
        if choice.maneuver is not None:
            last = mem.choice
            if last is None or (last.maneuver, last.direction, last.target) != \
                    (choice.maneuver, choice.direction, choice.target):
                mem.choice_time = self.time
            mem.choice = choice
        self.decisions.append(self._decision(pid, choice, node))

    def note_launch(self, pid: str, target: str, reason: str) -> None:
        for entry in reversed(self.decisions):
            if entry["pid"] == pid and entry["t"] == self.time:
                entry.update(launch=True, launch_target=target, launch_reason=reason)
                return
        self.decisions.append(dict(self._decision(pid, Choice(None, reason=reason), "Fox3"),
                                   launch=True, launch_target=target))

    def drain_events(self) -> List[Dict[str, Any]]:
        events, self.events = self.events, []
        return events

    def drain_decisions(self) -> List[Dict[str, Any]]:
        decisions, self.decisions = self.decisions, []
        return decisions

    # =================================================================== internals

    def _mem(self, pid: str) -> _JetMemory:
        return self.memory.setdefault(pid, _JetMemory())

    def _event(self, kind: str, **fields: Any) -> None:
        self.events.append({"t": self.time, "event": kind, **fields})

    def _decision(self, pid: str, choice: Choice, node: str) -> Dict[str, Any]:
        track = self.tracks.get(choice.target) if choice.target else None
        rng = self.range_to(pid, track) if track is not None and pid in self.jets else None
        return {
            "t": self.time, "pid": pid, "node": node, "phase": self.phase.value,
            "out_type": self.out_type.value if self.out_type else None, "slot": self.slot(pid).value,
            "sorted": self.sort.get(pid),
            "maneuver": choice.maneuver.name if choice.maneuver is not None else None,
            "direction": choice.direction.name if choice.direction is not None else None,
            "target": choice.target, "range_km": _km(rng), "ahead_km": _km(self.ahead_m(pid)),
            "spacing_km": _km(self.spacing_m()), "launch": choice.launch, "held": choice.held,
            "reason": choice.reason,
        }

    def _default_axis(self) -> float:
        if self.cfg.default_threat_bearing_deg is not None:
            return geo.normalize_heading(self.cfg.default_threat_bearing_deg)
        return 90.0 if self.side == "red" else 270.0

    def _room(self, jet: Jet, heading: float, min_speed: float) -> float:
        """沿 ``heading`` 直线飞到任务区边界的时间(s); 已在区域外为 0。"""
        t = geo.time_to_boundary(jet.lat, jet.lon, geo.normalize_heading(heading), max(jet.speed, min_speed),
                                 geo.MISSION_AREA)
        return 0.0 if t is None else t

    def _bounded(self, pid: str) -> bool:
        """延伸与两侧侧切都会在 ``out_boundary_guard_s`` 内越界。"""
        jet, track, guard = self.jets[pid], self.threat_for(pid), self.cfg.out_boundary_guard_s
        if track is None:
            return False
        away = geo.bearing_deg(*self.track_position(track), jet.lat, jet.lon)
        if self._room(jet, away, _EXTEND_SPEED_MPS) >= guard:
            return False
        return max(self._room(jet, away + 90.0, _BEAM_SPEED_MPS), self._room(jet, away - 90.0, _BEAM_SPEED_MPS)) < guard

    def _dwell(self, pid: str, choice: Choice) -> Choice:
        """编队保持机动至少保持 ``formation_dwell_s``(本相位内、目标不变时), 避免反复重新进入转弯。"""
        mem = self._mem(pid)
        last = mem.choice
        if (last is not None and last.maneuver in OFFENSIVE and last.target == choice.target
                and (last.maneuver, last.direction) != (choice.maneuver, choice.direction)
                and mem.choice_time >= self.phase_since
                and self.time - mem.choice_time < self.cfg.formation_dwell_s):
            return Choice(last.maneuver, last.direction, last.target, reason=last.reason, held=True)
        return choice

    def _guard_turn(self, pid: str, choice: Choice) -> Choice:
        """显式方向会迫使转入沿长路径转弯(超过 180° + 余量)时改发 AUTO。

        只检查会(重新)进入机动的请求; 与上一次提交相同的请求是继续执行, 不再转入。改发 AUTO 后,
        同一提议在变化前一直发 AUTO(与活动机动相同的 AUTO 请求即继续执行)。
        """
        mem = self._mem(pid)
        if choice.maneuver is None or choice.direction in (None, _D.AUTO) or pid not in self.jets:
            mem.guarded = None
            return choice
        key = (choice.maneuver, choice.direction, choice.target)
        auto = replace(choice, direction=_D.AUTO)
        if mem.guarded == key:
            auto.reason = f"{choice.reason} [AUTO: keep the side the planner chose]"
            return auto
        last = mem.choice
        if last is not None and (last.maneuver, last.direction, last.target) == key:
            return choice
        desired = self._desired_heading(pid, choice)
        if desired is None:
            return choice
        turn = geo.turn_angle(self.jets[pid].heading, desired, choice.direction)
        if turn <= 180.0 + _LONG_TURN_SLACK_DEG.get(choice.maneuver, 0.0):
            mem.guarded = None
            return choice
        mem.guarded = key
        auto.reason = f"{choice.reason} [AUTO: {choice.direction.name} would turn {turn:.0f} deg]"
        return auto

    def _desired_heading(self, pid: str, choice: Choice) -> Optional[float]:
        """按规划器的定义求该侧的期望航向(偏置类: 方位 ∓ 偏置; 脱离: 方位 + 180°)。"""
        track = self.tracks.get(choice.target) if choice.target else None
        if track is None:
            return None
        jet = self.jets[pid]
        bearing = geo.bearing_deg(jet.lat, jet.lon, *self.track_position(track))
        if choice.maneuver == _M.EXTEND:
            return geo.normalize_heading(bearing + 180.0)
        offset = geo.PRESET_OFFSET_DEG.get(choice.maneuver, 0.0)
        if not offset:
            return None
        return geo.normalize_heading(bearing - offset if choice.direction == _D.LEFT else bearing + offset)

    def _update_geometry(self) -> None:
        if not self.jets:
            self.frame, self.along, self.lateral = None, {}, {}
            return
        ref = centroid([(jet.lat, jet.lon) for jet in self.jets.values()])
        known = self.known_tracks()
        if known:
            self.axis = geo.bearing_deg(*ref, *centroid([self.track_position(t) for t in known]))
        self.frame = AxisFrame(ref[0], ref[1], self.axis)
        self.along, self.lateral = {}, {}
        for name, jet in self.jets.items():
            self.along[name], self.lateral[name] = self.frame.project(jet.lat, jet.lon)
        self._update_slots()
        self._update_sort()

    def _update_slots(self) -> None:
        """面向威胁的左/右位置; 两机交叉超过 2 km 或成员变化时重新分配, 否则保持(一次投入内锁定)。"""
        names = sorted(self.jets, key=aircraft_number)
        if len(names) == 1:
            self.slots = {names[0]: Slot.SINGLE}
            return
        if set(self.slots) == set(names):
            left = [n for n in names if self.slots[n] == Slot.LEFT]
            right = [n for n in names if self.slots[n] == Slot.RIGHT]
            if left and right and self.lateral[left[0]] <= self.lateral[right[0]] + _SLOT_CROSS_M:
                return
        ordered = sorted(names, key=lambda n: (self.lateral[n], aircraft_number(n)))
        self.slots = {name: Slot.SINGLE for name in ordered}
        self.slots[ordered[0]], self.slots[ordered[-1]] = Slot.LEFT, Slot.RIGHT
        self._event("slots", slots={name: slot.value for name, slot in self.slots.items()})

    def _update_sort(self, force: bool = False) -> None:
        """分配目标: 方位分配, 敌机前后纵队时双机都打前方一架(见 ``_trail_lead``)。

        方位分配(左机对左侧敌机、右机对右侧敌机; 只有一个敌机时两机都打它)在成员、已知敌机与目标数都不变时
        保持(一次投入内锁定), 否则重新分配。纵队判断在进入投入时与投入中齐射之前每步进行, 之后保持到下一次投入。
        """
        known = self.known_tracks()
        names = {t.name for t in known}
        base = self.azimuth
        if (force or not base or set(base) != set(self.jets) or not set(base.values()) <= names
                or len(set(base.values())) != min(len(names), len(self.jets))):
            base = self.azimuth = self._assign(known)
        margin, was_trail = None, self.trail
        if force or (self.phase == FlightPhase.COMMIT and self.volley_start is None):
            self.trail, margin = self._trail_lead(known, base)
        elif self.trail not in names:
            self.trail = None
        new = {pid: self.trail for pid in base} if self.trail else dict(base)
        if new != self.sort or self.trail != was_trail:
            self.sort = new
            if new:
                self._event("sort", sort=dict(new), picture="trail" if self.trail else "azimuth",
                            margin_km=_km(margin))

    def _trail_lead(self, known: List[Track], base: Mapping[str, str]) -> Tuple[Optional[str], Optional[float]]:
        """敌机前后纵队时双机共同攻击的前方敌机(否则 None), 以及判断所用的发射点余量(m)。

        BMS §18.3 / §18.6: 时间线(TR、DOR …)以最近的一组敌机计算, 双机到敌机的距离应相同。方位分配下, 取每架
        飞机在自己目标的发射点(沿当前视线距目标为发射距离处, 已在发射距离内时为本机位置), 余量 = 发射点到另一架
        敌机的距离 − 脱离距离。余量不足 ``trail_margin_m`` 时它会先进入另一架敌机的脱离距离, 每次投入都在发射前
        脱离, 因此双机都攻击离编队最近的敌机, 远处的一架留到下一次投入; 已判为纵队时, 余量超过
        ``trail_margin_m + trail_hysteresis_m`` 才恢复方位分配。用发射点而不是当前距离差判断: 远距离时斜向
        分开的两架敌机距离差很大, 接近后距离差会变小。
        """
        by_name = {t.name: t for t in known}
        if len(by_name) < 2 or len(self.jets) < 2:
            return None, None
        shot, out = self._shot_range(), self._out_range()
        margins = []
        for pid, jet in self.jets.items():
            target = by_name.get(base.get(pid))
            if target is None:
                continue
            tlat, tlon = self.track_position(target)
            point = geo.destination(tlat, tlon, geo.bearing_deg(tlat, tlon, jet.lat, jet.lon),
                                    min(shot, self.range_to(pid, target)))
            margins += [geo.distance_m(*point, *self.track_position(t)) - out for t in known if t is not target]
        if not margins:
            return None, None
        margin = min(margins)
        threshold = self.cfg.trail_margin_m + (self.cfg.trail_hysteresis_m if self.trail else 0.0)
        if margin >= threshold:
            return None, margin
        if self.trail in by_name:
            return self.trail, margin
        ref = centroid([(jet.lat, jet.lon) for jet in self.jets.values()])
        lead = min(known, key=lambda t: (geo.distance_m(*ref, *self.track_position(t)), t.name))
        return lead.name, margin

    def _assign(self, known: List[Track]) -> Dict[str, str]:
        if not known or not self.jets:
            return {}
        jets = sorted(self.jets, key=lambda n: (self.lateral.get(n, 0.0), aircraft_number(n)))
        if len(known) == 1:
            return {name: known[0].name for name in jets}
        if len(jets) == 1:
            return {jets[0]: min(known, key=lambda t: self.range_to(jets[0], t)).name}
        ordered = sorted(known, key=lambda t: (self.frame.project(*self.track_position(t))[1], t.name))
        return {name: ordered[round(i * (len(ordered) - 1) / (len(jets) - 1))].name for i, name in enumerate(jets)}

    def _pick_out_type(self) -> OutType:
        policy = self.cfg.out_policy
        if policy != OutPolicy.ADAPTIVE:
            return OutType(policy.value)
        return OutType.BANZAI if len(self.jets) > self.presumed_enemies() else OutType.SKATE

    def _phase_age(self) -> float:
        return (self.time or 0.0) - self.phase_since

    def _set_phase(self, phase: FlightPhase, reason: str) -> None:
        if phase == self.phase:
            return
        self._event("phase", frm=self.phase.value, to=phase.value, reason=reason,
                    out_type=self.out_type.value if self.out_type else None)
        self.phase, self.phase_since = phase, self.time
        for mem in self.memory.values():
            mem.turn_direction = None

    def _enter_commit(self, reason: str) -> None:
        self.out_type = self._pick_out_type()
        self.cycle_shots, self.volley_start = {}, None
        self._update_sort(force=True)
        self._set_phase(FlightPhase.COMMIT, reason)

    def _volley_done(self) -> bool:
        if self.volley_start is None:
            return False
        shooters = [n for n in self.jets if n in self.cycle_shots or self.missiles_left(n) > 0]
        if all(n in self.cycle_shots for n in shooters):
            return True
        return self.time - self.volley_start >= self.cfg.volley_window_s

    def _spiked(self) -> List[str]:
        """被锁定的我机(无告警数据, 以"敌机迎头且在 DR 内"近似)。"""
        return [pid for pid in sorted(self.jets)
                if any(self.is_hot(t, pid) and self.range_to(pid, t) <= self.cfg.dr_m for t in self.known_tracks())]

    def _advance_phase(self) -> None:
        cfg, phase, age = self.cfg, self.phase, self._phase_age()
        P = FlightPhase
        if phase in (P.COMMIT, P.SUPPORT, P.RECOMMIT) and not self.known_tracks():
            self._set_phase(P.PUSH, "picture lost")
            return
        threat = self.threat_range()
        inside = threat is not None and threat <= self._out_range()
        if phase == P.PUSH:
            if self.known_tracks():
                self._enter_commit("bandits on radar")
        elif phase == P.COMMIT:
            if not self.armed() and not self.cycle_shots:
                self._set_phase(P.OUT, "winchester")
            elif self._volley_done():
                self._set_phase(P.NOTCH if self.out_type == OutType.BANZAI else P.SUPPORT, "volley away")
            elif inside and age >= cfg.abort_cooldown_s:
                self._set_phase(P.OUT, f"{_km(threat)} km: inside {self._out_label()} before a shot")
        elif phase == P.SUPPORT:
            flying = [m for m in self.volley_missiles() if m.alive]
            settled = self.volley_start is None or self.time - self.volley_start >= cfg.launch_settle_s
            if inside:
                self._set_phase(P.OUT, f"{_km(threat)} km: {self._out_label()}")
            elif cfg.support_until_pitbull and flying and all(m.pitbull for m in flying):
                self._set_phase(P.OUT, "missiles pitbull")
            elif settled and not flying:
                if self.armed():
                    self._enter_commit("volley ended, re-attack")
                else:
                    self._set_phase(P.OUT, "winchester")
        elif phase == P.NOTCH:
            if inside:
                self._set_phase(P.OUT, f"{_km(threat)} km: inside MAR in the notch")
            elif age >= cfg.notch_time_s:
                spiked = self._spiked()
                if spiked:
                    self._set_phase(P.OUT, f"banzai: spiked ({', '.join(spiked)})")
                else:
                    self._enter_commit("banzai: naked, press")
        elif phase == P.OUT:
            if not self.armed() or age < cfg.out_min_s:
                return
            nearest = self.nearest_range()
            if nearest is None or nearest >= cfg.mrr_m:
                self._set_phase(P.RECOMMIT, f"estimated range {_km(nearest)} km >= MRR")
            elif age >= cfg.out_max_s:
                self._set_phase(P.RECOMMIT, "out time limit")
            elif all(self._bounded(pid) for pid in self.jets):
                self._set_phase(P.RECOMMIT, "boxed in by the boundary")
        elif phase == P.RECOMMIT:
            if inside and age >= cfg.abort_cooldown_s:
                self._set_phase(P.OUT, f"{_km(threat)} km: inside {self._out_label()} while recommitting")
            elif all(self.sees_bandit(pid) for pid in self.jets) or age >= cfg.recommit_max_s:
                self._enter_commit("recommit: bandits reacquired" if age < cfg.recommit_max_s
                                   else "recommit: time limit")


def _km(value: Optional[float]) -> Optional[float]:
    return None if value is None else round(value / 1000.0, 2)
