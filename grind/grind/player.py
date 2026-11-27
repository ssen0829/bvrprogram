"""内置陪练：稳健追击型

规则：
  - 无目标：向前搜索
  - 有目标：远距 45 km 内尝试发射，12 km 内保持瞄准不再机动，其余时间追击
用途：新队伍上传后至少有一个可对战的对手，保证评估能跑起来。
"""


class Player:
    def __init__(self):
        self.side = "red"
        self.t = 0

    def reset(self, **kwargs):
        self.side = kwargs.get("side", "red")
        self.t = 0

    def step(self, observation):
        self.t += 1
        actions = {}
        for name, snap in observation.items():
            if snap.get("agent_done"):
                continue
            targets = (snap.get("obs") or {}).get("targets") or []
            # 真实 mission 的原始 targets 是「平台名 → 目标」字典；
            # 平台侧统一为按距离排序的列表，这里兼容两种写法。
            if isinstance(targets, dict):
                targets = list(targets.values())
            if not targets:
                actions[name] = {"maneuver": 1, "target_select": 0, "launch_select": 0}
                continue
            rng = targets[0].get("range_m") or targets[0].get("target_distance") or 0
            # 推进到 38 km 内再打，兼顾命中率与弹药余量
            maneuver = 0 if rng < 12000 else 1
            launch = 1 if (rng < 38000 and self.t % 15 == 0) else 0
            actions[name] = {
                "maneuver": maneuver,
                "target_select": 0,
                "launch_select": launch,
            }
        return actions

    def close(self):
        pass
