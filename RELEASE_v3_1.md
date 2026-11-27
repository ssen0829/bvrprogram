# SkateGuard 3.1：防御连续性修复候选

CR7.4 的实际上传文件经用户确认为 `SkateGuard_v3_0_0.zip`。本版由本轮 `balanced62` 候选原样复制，提交包为 `dist/SkateGuard_v3_1_0.zip`，入口为包内 `SkateGuard_v3_1_0/player.py`。

## 改动

- 修复防御转弯被雷达掉线打断的问题。官方防御机动会保留历史目标参考；现在持续使用 EXTEND 和 AUTO，而不是掉线后切到慢速盘旋。参考来自本机曾实际观测的目标，未新增敌机真值攻击。
- 自己的新导弹需要支援时先支援，之后无弹飞机撤离；丢失雷达仍继续已有缓存脱离。
- 来袭导弹距离阈值由 45 km 提前到 60 km，径向 TTC 阈值由 45 s 改为 60 s，威胁消失后的保持时间由 20 s 改为 10 s。
- 迎头/横向目标发射申请距离由 58 km 调至 62 km，冷目标保持 42 km。保持机头偏角不超过 45°、同目标 45 s 间隔、同目标最多两枚在空，并要求本机有效雷达索引。
- 保留各机独立决策：队友受威胁不会禁止另一架飞机开火。未修改官方场景、导弹物理或命中判定。

## 实测结果

固定官方场景，每个对手红蓝各一场；比分为本版/对手的剩余飞机数。

| 对手 | 执红 | 执蓝 |
|---|---|---|
| Grind | 胜 1:0，246 s | 胜 1:0，245 s |
| Wall | 胜 2:0，284 s | 胜 2:0，284 s |
| 已上传的 3.0 | 平 2:2，超时 | 平 2:2，超时 |
| 本轮 shield（58 km） | 胜 2:1，超时 | 胜 2:1，超时 |

另对自建随机策略的种子 11、23、47、89、131 红蓝各一场：10 胜，9 场 2:0，种子 131 执红为 1:0。这不是官方 random 的泛化胜率。3.0 在此前同种子测试中十场均为 2:0，因此不能声称本版在所有指标上更强。

更激进的 68 km 候选虽然对 Grind 达到 2:0，但对 3.0 执蓝失败，未选用。17 组实验共 140 场的紧凑结果和源码指纹，包括失败方案，保存在 [validation/v3_1_results.json](validation/v3_1_results.json)。不同实验对手集合不同，不能按整体均值直接排名。

按用户提供规则加入 ELO 对照：同分情况下 2:0 为 +24、1:0/2:1 为 +16、平局为 0。报告中的同分增量是固定基准比较值，不是线上积分预测。

## 平台问题与验证边界

CR7.4 回放 664、677、689、699 等仍出现飞机携带余弹消失、对方短间隔齐射的情况。这支持继续检查生存和防御时机；一秒采样回放不足以确认每次消失的精确原因，也不足以证明导弹穿模。分析脚本中的发射距离是最近敌机距离，未必是实际被射目标距离。

本版对 3.0 两场都是双方存活平局，尚未证实能击败平台强敌。它是完成本地验证的修复候选，需要新平台回放检验，未自动上传或发起平台对局。

## 验证与复现

- `scripts/test_independent.py`：13 项，12 通过、1 跳过；跳过项针对本版没有启用的预防性脱离机制。
- `scripts/test_maneuver_contract.py`：官方防御缓存与计分规则两项通过。
- `scripts/package.py`：依赖、红蓝动作契约、解压后新进程导入检查通过。
- 发布 Python 源码指纹与已评测候选一致：`37a9e53c97ea6fe7743295e8f62d90c75c192f58afb535168fe0b3d8b1e69e59`。

```powershell
& ./bvr-mission-20261126/.venv/Scripts/python.exe scripts/test_independent.py
& ./bvr-mission-20261126/.venv/Scripts/python.exe scripts/test_maneuver_contract.py
& ./bvr-mission-20261126/.venv/Scripts/python.exe scripts/evaluate.py --agent releases/SkateGuard_v3_1_0/player.py --opponents grind wall releases/SkateGuard_v3_0_0/player.py --repeats 1 --port 19929 --label v3_1_check
& ./bvr-mission-20261126/.venv/Scripts/python.exe scripts/package.py --agent releases/SkateGuard_v3_1_0
```

内部包名 `balanced62_core` 保留已测版本名称。实验原始帧、ACMI 和平台登录状态不纳入 Git；小体积结果文件可供队友比较。
