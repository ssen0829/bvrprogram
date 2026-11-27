"""行为树 Player 示例（BVR 2v2）

演示「行为树 → 动作」的标准写法，可直接打包成 zip 提交：
    zip -r bt_demo.zip bt_demo/

每架飞机一棵树，每步 tick 一次，叶子把动作写到黑板：

    Selector(交战
      ├── Sequence(近距压制
      │     ├── 有目标
      │     ├── 目标在 35 km 内
      │     └── Action: 保持瞄准 + 到点发射
      ├── Sequence(中距接敌
      │     ├── 有目标
      │     └── Action: 追击
      └── Action: 巡逻搜索

这套树在 AFSIM mission 上运行；换场景时观测字段可能不同，
只需改 _targets()/_self() 两个取值函数，树结构不动。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tree import Action, BehaviourTree, Condition, Selector, Sequence  # noqa: E402

LAUNCH_MAX_R = 35000.0   # 别在 40 km 外开火：Pk 太低（55km≈0.02，35km≈0.28，20km≈0.55）
CLOSE_R = 12000.0


# ── 观测适配（唯一与仿真实现相关的部分）──────────────────────────

def _self(bb: dict) -> dict:
    return (bb.get("snap", {}).get("obs") or {}).get("self") or {}


def _targets(bb: dict) -> list:
    targets = (bb.get("snap", {}).get("obs") or {}).get("targets") or []
    if isinstance(targets, dict):
        targets = list(targets.values())
    return targets


def _nearest(bb: dict):
    targets = _targets(bb)
    return min(targets, key=lambda t: float(t.get("range_m") or float("inf"))) if targets else None


# ── 条件 ────────────────────────────────────────────────────────

def has_target(bb: dict) -> bool:
    return bool(_targets(bb))


def in_launch_window(bb: dict) -> bool:
    target = _nearest(bb)
    return bool(target and target["range_m"] <= LAUNCH_MAX_R)


def is_close(bb: dict) -> bool:
    target = _nearest(bb)
    return bool(target and target["range_m"] <= CLOSE_R)


def has_missile(bb: dict) -> bool:
    return int(_self(bb).get("missiles_left", 0)) > 0


def launch_due(bb: dict) -> bool:
    """每 15 步判断一次发射，避免一次打光。"""
    return int(bb.get("step", 0)) % 15 == 0


# ── 动作 ────────────────────────────────────────────────────────

def fire_and_hold(bb: dict) -> None:
    bb["action"] = {"maneuver": 0, "target_select": 0, "launch_select": 1}


def hold_fire(bb: dict) -> None:
    bb["action"] = {"maneuver": 0, "target_select": 0, "launch_select": 0}


def pursue(bb: dict) -> None:
    bb["action"] = {"maneuver": 1, "target_select": 0, "launch_select": 0}


def patrol(bb: dict) -> None:
    bb["action"] = {"maneuver": 2 if (bb.get("step", 0) // 20) % 2 else 0,
                    "target_select": 0, "launch_select": 0}


# ── 树 ──────────────────────────────────────────────────────────

def build_tree() -> BehaviourTree:
    engage = Selector("交战", [
        Sequence("近距压制", [
            Condition("有目标", has_target),
            Condition("有弹", has_missile),
            Condition("进入发射窗口", in_launch_window),
            Condition("到发射节拍", launch_due),
            Action("瞄准并发射", fire_and_hold),
        ]),
        Sequence("中距接敌", [
            Condition("有目标", has_target),
            Condition("有弹", has_missile),
            Condition("仍在射程内", in_launch_window),
            Action("保持瞄准", hold_fire),
        ]),
        Sequence("追击", [
            Condition("有目标", has_target),
            Action("追击", pursue),
        ]),
        Action("巡逻", patrol),
    ])
    return BehaviourTree(engage)


class Player:
    """每架己方飞机一棵树，互不干扰。"""

    def __init__(self):
        self.side = "red"
        self.step_index = 0
        self.trees: dict[str, BehaviourTree] = {}
        self.platforms: list[str] = []

    # ── 生命周期 ──────────────────────────────────────────────
    def reset(self, **kwargs):
        self.side = kwargs.get("side", "red")
        self.platforms = kwargs.get("platforms") or [f"{self.side}_1", f"{self.side}_2"]
        self.step_index = 0
        self.trees = {name: build_tree() for name in self.platforms}

    def on_reset(self, **kwargs):  # 兼容 BasePlayer 风格
        self.reset(**kwargs)

    # ── 决策 ──────────────────────────────────────────────────
    def step(self, observation):
        self.step_index += 1
        actions = {}
        for name in self.platforms:
            snap = observation.get(name)
            if not snap or snap.get("agent_done"):
                continue

            tree = self.trees.setdefault(name, build_tree())
            tree.bb.clear()
            tree.bb.update({"snap": snap, "step": self.step_index, "name": name})
            tree.tick()
            actions[name] = tree.bb.get(
                "action", {"maneuver": 0, "target_select": 0, "launch_select": 0}
            )
        return actions

    def close(self):
        self.trees.clear()


Player = Player
