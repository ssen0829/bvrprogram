"""Wall 战术行为树, 动作接口 2.0.0。

移植自 ``bvr_actor.actor_libs.wall_bt``(``tree.py`` + ``leaves.py``): 树结构、节点名与叶子逻辑不变,
``py_trees`` 换成本文件里的无记忆 Sequence / Selector(与 ``memory=False`` 的 py_trees 语义相同),
黑板换成每架飞机一个普通 dict。条令与预设机动的对应关系见上游 ``tree.py`` 的模块说明::

    推进 / 盲转再投入         CLIMB_POSITION(机头对准威胁), 否则 ZONE_RESET 指定方向转弯
    横队保持(投入)           按领先量 CRANK_SUPPORT / OFFSET_APPROACH / FAST_APPROACH / DIRECT_APPROACH
    齐射(FOX3)               launch_select = AUTO, 与机动同一目标
    支援(Skate/Short Skate)  CRANK_SUPPORT 向外
    Banzai 侧切              BEAM_DEFEND 向外(两机反向), 15 s 后被锁定 → 脱离, 否则继续压迫
    脱离(DOR / MAR)          EXTEND 向外转; 延伸航向 45 s 内越界时 BEAM_DEFEND 沿边界
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Callable, Dict, Iterable, List, Optional

from .flight import INVALID_TARGET_INDEX, Choice, FlightPhase, WallFlight
from .geo import LAUNCH_AUTO, LAUNCH_NONE, ManeuverDirection


class Status(str, Enum):
    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"
    RUNNING = "RUNNING"


class Node:
    def __init__(self, name: str) -> None:
        self.name = name
        self.children: List["Node"] = []
        self.status: Optional[Status] = None
        self.feedback_message = ""

    def tick(self) -> Status:
        self.status = self.update()
        return self.status

    def update(self) -> Status:  # pragma: no cover - 抽象
        raise NotImplementedError


class Sequence(Node):
    def __init__(self, name: str, children: Iterable[Node]) -> None:
        super().__init__(name)
        self.children = list(children)

    def update(self) -> Status:
        for child in self.children:
            status = child.tick()
            if status != Status.SUCCESS:
                return status
        return Status.SUCCESS


class Selector(Node):
    def __init__(self, name: str, children: Iterable[Node]) -> None:
        super().__init__(name)
        self.children = list(children)

    def update(self) -> Status:
        for child in self.children:
            status = child.tick()
            if status != Status.FAILURE:
                return status
        return Status.FAILURE


class Success(Node):
    def update(self) -> Status:
        return Status.SUCCESS


# ----------------------------------------------------------------------------- blackboard


class Blackboard:
    """一架飞机的黑板。上下文由 ``Player`` 每步写入, 动作由叶子写入。

    ``target_order`` 是本地 runner 归一化后(按距离排序)的目标名列表: ``target_select`` 必须是它的索引,
    runner 会再映射回 mission 的字典顺序。
    """

    def __init__(self) -> None:
        self.raw: Optional[Dict[str, Any]] = None
        self.agent_done = False
        self.step_index = 0
        self.target_order: List[str] = []
        self.clear_action()

    def clear_action(self) -> None:
        self.maneuver: Optional[int] = None
        self.direction: Optional[int] = None
        self.target_select = 0
        self.launch_select = LAUNCH_NONE

    def index_of(self, target: Optional[str]) -> int:
        if not target or target not in self.target_order:
            return INVALID_TARGET_INDEX
        return self.target_order.index(target)

    def action(self) -> Dict[str, int]:
        """``None`` 的分量不下发: 缺少 maneuver 即继续当前机动。"""
        values = {"maneuver": self.maneuver, "direction": self.direction,
                  "target_select": self.target_select, "launch_select": self.launch_select}
        return {key: int(value) for key, value in values.items() if value is not None}


# ----------------------------------------------------------------------------- leaves


class WallLeaf(Node):
    def __init__(self, name: str, platform_id: str, flight: WallFlight, bb: Blackboard) -> None:
        super().__init__(name)
        self.pid, self.flight, self.bb = platform_id, flight, bb

    def write(self, choice: Choice) -> Status:
        """提交选择并写入黑板。``maneuver`` 为 None 时不提交新机动(活动机动继续)。"""
        choice = self.flight.commit(self.pid, choice, self.name)
        if choice.maneuver is None:
            self.bb.maneuver = None
            self.bb.direction = None
        else:
            self.bb.maneuver = int(choice.maneuver)
            self.bb.direction = int(choice.direction if choice.direction is not None else ManeuverDirection.AUTO)
        self.bb.target_select = self.bb.index_of(choice.target)
        self.feedback_message = choice.reason
        return Status.SUCCESS


class _Condition(WallLeaf):
    def __init__(self, name: str, platform_id: str, flight: WallFlight, bb: Blackboard,
                 test: Callable[[WallFlight, str], bool]) -> None:
        super().__init__(name, platform_id, flight, bb)
        self._test = test

    def update(self) -> Status:
        return Status.SUCCESS if self._test(self.flight, self.pid) else Status.FAILURE


class UpdateFlightPicture(WallLeaf):
    """刷新共享态势并推进编队相位(每个仿真步只计算一次)。"""

    def update(self) -> Status:
        self.flight.update(self.bb.raw, self.bb.step_index)
        jet = self.flight.jets.get(self.pid)
        self.feedback_message = (f"{self.flight.phase.value} "
                                 f"({self.flight.out_type.value if self.flight.out_type else '-'}), "
                                 f"slot {self.flight.slot(self.pid).value}, sorted {self.flight.sort.get(self.pid)}"
                                 if jet is not None else "down")
        return Status.SUCCESS


class IsDown(WallLeaf):
    def update(self) -> Status:
        down = self.bb.raw is None or self.bb.agent_done or self.flight.is_down(self.pid)
        return Status.SUCCESS if down else Status.FAILURE


def in_phase(name, pid, flight, bb, phases: Iterable[FlightPhase]) -> _Condition:
    wanted = frozenset(phases)
    return _Condition(name, pid, flight, bb, lambda f, _pid: f.phase in wanted)


def needs_blind_turn(name, pid, flight, bb) -> _Condition:
    return _Condition(name, pid, flight, bb,
                      lambda f, p: f.phase == FlightPhase.RECOMMIT and not f.sees_bandit(p))


_ENGAGE_PHASES = frozenset({FlightPhase.COMMIT, FlightPhase.SUPPORT, FlightPhase.RECOMMIT})


def has_sorted_target(name, pid, flight, bb) -> _Condition:
    return _Condition(name, pid, flight, bb,
                      lambda f, p: f.phase in _ENGAGE_PHASES and f.sorted_track(p) is not None)


def target_not_visible(name, pid, flight, bb) -> _Condition:
    return _Condition(name, pid, flight, bb, lambda f, p: not f.visible(p, f.sort.get(p)))


class ShotWindow(WallLeaf):
    def update(self) -> Status:
        ok, reason = self.flight.shot_window(self.pid)
        self.feedback_message = reason
        return Status.SUCCESS if ok else Status.FAILURE


class Idle(WallLeaf):
    def update(self) -> Status:
        self.feedback_message = "down"
        return Status.SUCCESS


class _Planner(WallLeaf):
    planner = ""

    def update(self) -> Status:
        return self.write(getattr(self.flight, self.planner)(self.pid))


class Abort(_Planner):
    planner = "plan_out"


class Notch(_Planner):
    planner = "plan_notch"


class BlindTurnIn(_Planner):
    planner = "plan_blind_turn"


class KeepActiveOrTurnIn(_Planner):
    planner = "plan_lost"


class CrankSupport(_Planner):
    planner = "plan_support"


class KeepWall(_Planner):
    planner = "plan_keep_wall"


class Push(_Planner):
    planner = "plan_push"


class Independent(_Planner):
    planner = "plan_independent"


class FireAuto(WallLeaf):
    """对分配目标自主发射(叠加在本 tick 已选的机动上, target_select 与机动目标相同)。"""

    def update(self) -> Status:
        track = self.flight.sorted_track(self.pid)
        if track is None:
            return Status.FAILURE
        _ok, reason = self.flight.shot_window(self.pid)
        self.bb.target_select = self.bb.index_of(track.name)
        self.bb.launch_select = LAUNCH_AUTO
        self.flight.record_shot(self.pid, track.name)
        self.flight.note_launch(self.pid, track.name, reason)
        self.feedback_message = reason
        return Status.SUCCESS


# ----------------------------------------------------------------------------- tree


def build_wall_tree(pid: str, f: WallFlight, bb: Blackboard) -> Node:
    """为 ``pid`` 构建 Wall 行为树(与僚机共用 ``f``)。结构与上游 ``build_wall_tree`` 相同。"""
    P = FlightPhase
    engage = Sequence("Engage", [
        has_sorted_target("HasSortedTarget", pid, f, bb),
        Selector("Maneuver", [
            Sequence("Lost", [target_not_visible("TargetNotVisible", pid, f, bb),
                              KeepActiveOrTurnIn("KeepActiveOrTurnIn", pid, f, bb)]),
            Sequence("Support", [in_phase("InSupport", pid, f, bb, [P.SUPPORT]),
                                 CrankSupport("CrankSupport", pid, f, bb)]),
            KeepWall("KeepWall", pid, f, bb),
        ]),
        Selector("Weapons", [
            Sequence("Shoot", [ShotWindow("ShotWindow", pid, f, bb), FireAuto("Fox3", pid, f, bb)]),
            Success("HoldFire"),
        ]),
    ])
    tactics = Selector("Tactics", [
        Sequence("Down", [IsDown("IsDown", pid, f, bb), Idle("Idle", pid, f, bb)]),
        Sequence("Out", [in_phase("InOut", pid, f, bb, [P.OUT]), Abort("Abort", pid, f, bb)]),
        Sequence("Banzai", [in_phase("InNotch", pid, f, bb, [P.NOTCH]), Notch("Notch", pid, f, bb)]),
        Sequence("BlindRecommit", [needs_blind_turn("NeedsBlindTurn", pid, f, bb),
                                   BlindTurnIn("BlindTurnIn", pid, f, bb)]),
        engage,
        Push("Push", pid, f, bb),
    ])
    independent = Sequence('Independent', [
        Independent('IndependentManeuver',pid,f,bb),
        Selector('IndependentWeapons',[
            Sequence('IndependentShoot',[ShotWindow('ShotWindow',pid,f,bb),FireAuto('Fox3',pid,f,bb)]),
            Success('HoldFire')])])
    return Sequence(f"Independent[{pid}]",[
        UpdateFlightPicture('UpdateFlightPicture',pid,f,bb),
        Selector('Live',[Sequence('Down',[IsDown('IsDown',pid,f,bb),Idle('Idle',pid,f,bb)]),independent])])


def render_tree(root: Optional[Node] = None, show_status: bool = False) -> str:
    """树结构的 ASCII 文本(``[-]`` Sequence, ``[o]`` Selector, ``-->`` 叶子)。"""
    if root is None:
        root = build_wall_tree("_viz", WallFlight("red"), Blackboard())
    lines: List[str] = []

    def walk(node: Node, depth: int) -> None:
        mark = "[-]" if isinstance(node, Sequence) else "[o]" if isinstance(node, Selector) else "-->"
        status = f" [{node.status.value}]" if show_status and node.status else ""
        lines.append(f"{'    ' * depth}{mark} {node.name}{status}")
        for child in node.children:
            walk(child, depth + 1)

    walk(root, 0)
    return "\n".join(lines)
