"""BVR Agent: vendored Wall formation/tree plus configurable missile defense.

Standard library only; reset creates independent episode state. See PROVENANCE.md
and settings.json. Raw enemy missiles inform threat assessment; launches still
require a valid target in each jet's current radar list.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Static local import, matching the supplied bt_demo entry-point convention.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import commit322_release_core as _core
from commit322_release_core.settings import SETTINGS

WallConfig = _core.WallConfig

#: 没有原始帧时的动作: 爬升占位(沿进入航向推进), 不指定目标
_FALLBACK = {"maneuver": 7, "direction": 0, "target_select": 10, "launch_select": 0}


class Player:
    """一个阵营的 Wall 编队: 每架飞机一棵树, 两棵树共用一个 ``WallFlight``。"""

    def __init__(self, config: "WallConfig | None" = None, agent_config=None, **overrides) -> None:
        settings = SETTINGS
        overrides = {**settings.get("wall", {}), **overrides}
        base = config or WallConfig()
        self.config = WallConfig.from_mapping({**base.__dict__, **overrides}) if overrides else base
        self.agent_config = agent_config or _core.AgentConfig(**settings.get("agent", {}))
        self.side = "red"
        self.platforms: list[str] = []
        self.flight = None
        self.trees: dict = {}
        self.boards: dict = {}
        self.step_index = 0

    def reset(self, *, side: str = "red", platforms=None, **kwargs) -> None:
        self.side = side
        self.platforms = list(platforms or (f"{side}_1", f"{side}_2"))
        self.flight = _core.AdaptiveFlight(side, self.config, self.agent_config)
        self.boards = {pid: _core.Blackboard() for pid in self.platforms}
        self.trees = {pid: _core.build_wall_tree(pid, self.flight, self.boards[pid]) for pid in self.platforms}
        self.step_index = 0
        self.last_events = []
        self.last_decisions = []
        self.previous_actions = {}

    def on_reset(self, **kwargs) -> None:  # BasePlayer 风格兼容
        self.reset(**kwargs)

    def step(self, observation: dict) -> dict:
        if self.flight is None:
            self.reset(side=self.side)
        actions = {}
        for pid in self.platforms:
            snap = observation.get(pid)
            if not isinstance(snap, dict):
                continue
            obs = snap.get("obs") or {}
            raw = obs.get("raw")
            if not isinstance(raw, dict):
                if not snap.get("agent_done"):
                    actions[pid] = dict(_FALLBACK)
                continue
            bb = self.boards[pid]
            bb.raw, bb.agent_done, bb.step_index = raw, bool(snap.get("agent_done")), self.step_index
            bb.target_order = [t.get("name") for t in (obs.get("targets") or []) if isinstance(t, dict)]
            bb.clear_action()
            self.trees[pid].tick()
            # runner 对已从原始帧中移除的平台仍报 agent_done=False, 以编队态势为准
            if not bb.agent_done and not self.flight.is_down(pid):
                action = bb.action()
                if "maneuver" not in action:
                    previous = self.previous_actions.get(pid)
                    if previous:
                        action = dict(previous, launch_select=0)
                    else:
                        action = dict(_FALLBACK)
                action.setdefault("direction", 0)
                action.setdefault("target_select", 10)
                action.setdefault("launch_select", 0)
                # Re-resolve target indices on this frame when preserving a maneuver.
                if bb.maneuver is None and pid in self.flight.memory:
                    target = getattr(self.flight.memory[pid].choice, "target", None)
                    action["target_select"] = bb.index_of(target)
                actions[pid] = action
                self.previous_actions[pid] = dict(action)
        if self.flight is not None:
            # 决策/事件日志只在调试时有用, 每步清空以免长局内存增长
            self.last_events = self.flight.drain_events()
            self.last_decisions = self.flight.drain_decisions()
        self.step_index += 1
        return actions

    def close(self) -> None:
        self.trees.clear()
        self.boards.clear()
        self.flight = None


if __name__ == "__main__":
    print(_core.render_tree())
