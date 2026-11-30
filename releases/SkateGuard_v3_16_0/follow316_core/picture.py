"""Wall 编队的态势读取与几何计算(纯函数)。

与上游 ``bvr_actor.actor_libs.wall_bt.picture`` 相同, 只是直接读 mission 原始帧(本地 runner 的
``obs["raw"]``, 即 ``env.unwrapped.data``)的字典, 而不是 ``StructureObsWrapper`` 的 dataclass。
字段名与 dataclass 一一对应。数据来源只限于:

* 我方飞机与导弹: ``raw[<我方阵营>]``(位置、航向、速度、剩余导弹、导弹导引头状态);
* 敌机: 我方各机 ``targets`` 航迹表的合并(编队内信息完美共享), **不读取** ``raw[<敌方阵营>]``;
* 击落: 本步 ``raw["hits"]`` 中我方导弹的命中事件(上游另外读 ``WpnEvaluateWrapper`` 指标, 其来源也是 hits)。
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence, Set, Tuple

from . import geo

ENEMY_SIDE = {"red": "blue", "blue": "red"}
_AIRCRAFT_NAME = re.compile(r"^(red|blue)_(\d+)$")


def aircraft_side(name: Optional[str]) -> Optional[str]:
    """``red_1`` -> ``red``; 不是飞机名(如导弹 ``red_1_fox3_1``)时返回 None。"""
    match = _AIRCRAFT_NAME.match(name or "")
    return match.group(1) if match else None


def aircraft_number(name: str) -> int:
    match = _AIRCRAFT_NAME.match(name or "")
    return int(match.group(2)) if match else 0


def _num(value: Any, default: Optional[float] = None) -> Optional[float]:
    try:
        return default if value is None else float(value)
    except (TypeError, ValueError):
        return default


def _dict(value: Any) -> Mapping[str, Any]:
    return value if isinstance(value, Mapping) else {}


def _alive(platform: Mapping[str, Any]) -> bool:
    flag = platform.get("is_alive")
    return flag is None or bool(flag)   # 与机动规划器一致: 缺失视为存活


# --------------------------------------------------------------------------- data


@dataclass
class Jet:
    """我方一架飞机在本步的状态。"""

    name: str
    number: int
    lat: float
    lon: float
    alt: float
    heading: float
    speed: float
    track_names: Tuple[str, ...]      # 本机 targets 表的键顺序
    missiles_left: Optional[int]      # weapons["fox3"].count; 观测中没有时为 None


@dataclass
class Track:
    """一个敌机的合并航迹。"""

    name: str
    lat: float
    lon: float
    alt: float
    heading: Optional[float]
    speed: Optional[float]
    time: float                        # 最后一次被我方任一飞机看到的仿真时间
    seen_by: Tuple[str, ...] = ()

    def age(self, now: float) -> float:
        return max(0.0, now - self.time)

    def position(self, now: float, coast_s: float) -> Tuple[float, float]:
        """推算位置: 沿最后航向按最后速度外推 min(航迹年龄, coast_s) 秒, 之后停在推算点。"""
        dt = min(self.age(now), coast_s)
        if dt <= 0.0 or self.heading is None or not self.speed:
            return self.lat, self.lon
        return geo.destination(self.lat, self.lon, self.heading, self.speed * dt)


@dataclass
class OwnMissile:
    """我方一枚在空(或已结束)导弹。"""

    name: str
    shooter: str
    target: str
    launch_time: float
    pitbull: bool = False              # 导引头已有航迹(active_track_count > 0)
    alive: bool = True
    last_seen: float = 0.0


# --------------------------------------------------------------------------- readers


def read_jets(raw: Mapping[str, Any], side: str) -> Dict[str, Jet]:
    """我方存活飞机(``<side>_<n>``, 不含导弹)。"""
    jets: Dict[str, Jet] = {}
    for name, platform in _dict(raw.get(side)).items():
        if aircraft_side(name) != side or not isinstance(platform, Mapping) or not _alive(platform):
            continue
        if platform.get("entity_type") == "missile":
            continue
        pos, att = _dict(platform.get("pos")), _dict(platform.get("att"))
        lat, lon = _num(pos.get("latitude")), _num(pos.get("longitude"))
        if lat is None or lon is None:
            continue
        weapon = _dict(platform.get("weapons")).get("fox3")
        count = _num(weapon.get("count")) if isinstance(weapon, Mapping) else None
        jets[name] = Jet(
            name=name, number=aircraft_number(name), lat=lat, lon=lon,
            alt=_num(pos.get("altitude"), 0.0),
            heading=geo.normalize_heading(_num(att.get("heading"), 0.0)),
            speed=_num(platform.get("speed"), 0.0),
            track_names=tuple(_dict(platform.get("targets")).keys()),
            missiles_left=None if count is None else int(round(count)))
    return jets


def merge_tracks(raw: Mapping[str, Any], side: str, jets: Mapping[str, Jet],
                 tracks: Dict[str, Track], now: float) -> None:
    """用我方各机 ``targets`` 表刷新合并航迹(就地更新; 未被看到的航迹保留最后观测)。"""
    enemy = ENEMY_SIDE[side]
    platforms = _dict(raw.get(side))
    seen: Dict[str, List[str]] = {}
    for jet_name in sorted(jets):
        targets = _dict(_dict(platforms.get(jet_name)).get("targets"))
        for name, target in targets.items():
            if aircraft_side(name) != enemy or not isinstance(target, Mapping):
                continue
            lat, lon = _num(target.get("target_latitude")), _num(target.get("target_longitude"))
            if lat is None or lon is None:
                continue
            seen.setdefault(name, []).append(jet_name)
            tracks[name] = Track(
                name=name, lat=lat, lon=lon, alt=_num(target.get("target_altitude"), 0.0),
                heading=_num(target.get("target_heading")), speed=_num(target.get("target_speed")),
                time=now, seen_by=tuple(seen[name]))


def merge_missiles(raw: Mapping[str, Any], side: str, missiles: Dict[str, OwnMissile],
                   now: float) -> List[OwnMissile]:
    """刷新我方导弹(就地更新), 返回本步新出现的导弹。观测中消失的导弹标记为已结束。"""
    present: Set[str] = set()
    new: List[OwnMissile] = []
    for name, platform in _dict(raw.get(side)).items():
        if not isinstance(platform, Mapping) or platform.get("entity_type") != "missile":
            continue
        shooter = platform.get("firing_platform") or "_".join(name.split("_")[:2])
        if aircraft_side(shooter) != side:
            continue
        present.add(name)
        missile = missiles.get(name)
        if missile is None:
            age = _num(platform.get("time_since_creation"), 0.0)
            missile = OwnMissile(name=name, shooter=shooter, target=platform.get("target_platform_name") or "",
                                 launch_time=now - age)
            missiles[name] = missile
            new.append(missile)
        if platform.get("target_platform_name"):
            missile.target = platform["target_platform_name"]
        missile.alive = _alive(platform)
        missile.pitbull = bool(platform.get("active_track_count") or 0)
        missile.last_seen = now
    for name, missile in missiles.items():
        if name not in present:
            missile.alive = False
    return new


def read_kills(raw: Mapping[str, Any], side: str) -> Set[str]:
    """本步被我方导弹命中的敌机名(``raw["hits"]``: 武器名 -> 命中事件)。"""
    enemy = ENEMY_SIDE[side]
    kills: Set[str] = set()
    for weapon_name, hit in _dict(raw.get("hits")).items():
        if not isinstance(hit, Mapping):
            continue
        shooter = hit.get("firing_platform") or "_".join(str(weapon_name).split("_")[:2])
        target = hit.get("target_name")
        if aircraft_side(shooter) == side and aircraft_side(target) == enemy:
            kills.add(target)
    return kills


# --------------------------------------------------------------------------- geometry


@dataclass(frozen=True)
class AxisFrame:
    """以编队中心为原点、沿威胁轴的局部坐标: along 指向威胁, lateral 向右为正(m)。"""

    ref_lat: float
    ref_lon: float
    bearing: float

    def project(self, lat: float, lon: float) -> Tuple[float, float]:
        east, north = geo.to_local(lat, lon, self.ref_lat, self.ref_lon)
        s, c = math.sin(math.radians(self.bearing)), math.cos(math.radians(self.bearing))
        return east * s + north * c, east * c - north * s


def centroid(points: Sequence[Tuple[float, float]]) -> Tuple[float, float]:
    """(lat, lon) 点集的平均位置(任务区尺度下足够精确)。"""
    return (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))


def aspect_off_deg(track_heading: Optional[float], track_lat: float, track_lon: float,
                   lat: float, lon: float) -> Optional[float]:
    """敌机机头与"敌机→我机"方向的夹角 [0, 180]: 0 为正对我机(迎头), 180 为背离。航向未知时 None。"""
    if track_heading is None:
        return None
    line_of_sight = geo.bearing_deg(track_lat, track_lon, lat, lon)
    return abs(geo.signed_angle_diff(track_heading, line_of_sight))


def off_boresight_deg(jet: Jet, lat: float, lon: float) -> float:
    """目标偏离本机机头的角度 [0, 180]。"""
    return abs(geo.signed_angle_diff(geo.bearing_deg(jet.lat, jet.lon, lat, lon), jet.heading))
