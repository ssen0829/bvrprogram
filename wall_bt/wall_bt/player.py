"""Wall 行为树基准 Player(动作接口 2.0.0)。

移植自 ``bvr_env`` 仓库的 ``bvr_actor.actor_libs.wall_bt``(注册名 ``"wall"``): 两机横队(5-10 km)沿同一条
BVR 时间线投入, 按方位分配目标, 长机下齐射口令后同时发射、同时脱离; 每次投入前按数量对比选择
Skate / Banzai。决策参数见 ``wall_core/config.py`` 的 ``WallConfig``。

只用标准库; 不继承 ``BasePlayer``, 直接实现 ``step()``。决策读本地 runner 观测中的
``obs["raw"]``(mission 原始帧, 只用我方平台与我方 targets 航迹表, 不读敌方阵营数据);
``target_select`` 输出为 ``obs["targets"]``(按距离排序)中的索引, 由 runner 映射回 mission 顺序。
观测里没有 ``raw`` 时(如上传校验的假观测)按推进动作返回。

打印树结构: ``python player.py``。
"""

from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path


def _load_core():
    """按本文件路径以唯一模块名导入 ``wall_core``, 避免与同进程里其他 Player 的同名模块冲突。"""
    here = Path(__file__).resolve().parent / "wall_core"
    name = f"_wall_core_{hashlib.sha1(str(here).encode()).hexdigest()[:10]}"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, here / "__init__.py",
                                                  submodule_search_locations=[str(here)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(name, None)
        raise
    return module


_core = _load_core()
WallConfig = _core.WallConfig

#: 没有原始帧时的动作: 爬升占位(沿进入航向推进), 不指定目标
_FALLBACK = {"maneuver": 7, "direction": 0, "target_select": 10, "launch_select": 0}


class Player:
    """一个阵营的 Wall 编队: 每架飞机一棵树, 两棵树共用一个 ``WallFlight``。"""

    def __init__(self, config: "WallConfig | None" = None, **overrides) -> None:
        base = config or WallConfig()
        self.config = WallConfig.from_mapping({**base.__dict__, **overrides}) if overrides else base
        self.side = "red"
        self.platforms: list[str] = []
        self.flight = None
        self.trees: dict = {}
        self.boards: dict = {}
        self.step_index = 0

    def reset(self, *, side: str = "red", platforms=None, **kwargs) -> None:
        self.side = side
        self.platforms = list(platforms or (f"{side}_1", f"{side}_2"))
        self.flight = _core.WallFlight(side, self.config)
        self.boards = {pid: _core.Blackboard() for pid in self.platforms}
        self.trees = {pid: _core.build_wall_tree(pid, self.flight, self.boards[pid]) for pid in self.platforms}
        self.step_index = 0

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
                actions[pid] = bb.action()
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
