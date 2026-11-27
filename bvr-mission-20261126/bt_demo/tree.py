"""极简行为树（BT）内核

只保留 BVR 决策需要的节点：Sequence / Selector / Condition / Action。
不依赖 py_trees，方便本地直接跑；若之后接入仓库里的 bvr_actor.bt_support，
把这里的 Node 换成 py_trees.behaviour.Behaviour 即可，决策逻辑不用动。

约定：
  - 每个节点 tick(bb) 返回 SUCCESS / FAILURE / RUNNING
  - bb 是普通 dict（黑板），叶子节点向其中写动作："maneuver"/"target_select"/"launch_select"
"""
from __future__ import annotations

from enum import Enum
from typing import Callable, Iterable


class Status(str, Enum):
    SUCCESS = "success"
    FAILURE = "failure"
    RUNNING = "running"


class Node:
    def __init__(self, name: str):
        self.name = name

    def tick(self, bb: dict) -> Status:  # pragma: no cover - 抽象
        raise NotImplementedError


class Sequence(Node):
    """顺序节点：全部成功才成功，遇到失败立刻返回失败。"""

    def __init__(self, name: str, children: Iterable[Node]):
        super().__init__(name)
        self.children = list(children)

    def tick(self, bb: dict) -> Status:
        for child in self.children:
            status = child.tick(bb)
            if status != Status.SUCCESS:
                return status
        return Status.SUCCESS


class Selector(Node):
    """选择节点：返回第一个成功（或运行中）的子节点。"""

    def __init__(self, name: str, children: Iterable[Node]):
        super().__init__(name)
        self.children = list(children)

    def tick(self, bb: dict) -> Status:
        for child in self.children:
            status = child.tick(bb)
            if status != Status.FAILURE:
                return status
        return Status.FAILURE


class Condition(Node):
    """条件叶：函数返回 True → SUCCESS，False → FAILURE。"""

    def __init__(self, name: str, fn: Callable[[dict], bool]):
        super().__init__(name)
        self.fn = fn

    def tick(self, bb: dict) -> Status:
        return Status.SUCCESS if self.fn(bb) else Status.FAILURE


class Action(Node):
    """动作叶：函数向黑板写动作，无返回值视为成功。"""

    def __init__(self, name: str, fn: Callable[[dict], None]):
        super().__init__(name)
        self.fn = fn

    def tick(self, bb: dict) -> Status:
        self.fn(bb)
        return Status.SUCCESS


class BehaviourTree:
    def __init__(self, root: Node, blackboard: dict | None = None):
        self.root = root
        self.bb = blackboard if blackboard is not None else {}

    def tick(self) -> Status:
        return self.root.tick(self.bb)

    def reset(self) -> None:
        self.bb.clear()
