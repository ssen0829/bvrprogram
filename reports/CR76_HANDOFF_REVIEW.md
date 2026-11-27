# CR7.6 十二场交接回放复盘

依据用户交接的 `incoming/cr76_review.zip`，源码对应关系为用户确认的 `SkateGuard_v3_2_0.zip`；平台没有提供源码指纹，不能独立验证线上二进制与本地源码完全一致。

## 数据核验与结论

清单所列 48 个文件全部通过 SHA256 校验。12 场记录只有六条不同轨迹，每种条件两次运行的解析轨迹完全一致；全部保留原记录，不将重复运行视为独立胜率样本。12 场均无可访问的逐帧运行日志，评估状态文件不是动作日志。

| 对手 | 我方阵营 | 对局 ID | 平台比分（我方/对手） | 我方实际出弹/场 | 不同轨迹数 |
|---|---|---|---|---|---|
| v | 红 | 2120、2131 | 1:0，两胜 | 6 | 1 |
| v | 蓝 | 2129、2133 | 0:2，两负 | 2 | 1 |
| 第一组-ver3.1 | 红 | 2071、2116 | 2:2，两平 | 8 | 1 |
| 第一组-ver3.1 | 蓝 | 2092、2128 | 2:1，两胜 | 8 | 1 |
| airprofly-v3.8 | 红 | 2134、2136 | 1:1，两平 | 7 | 1 |
| airprofly-v3.8 | 蓝 | 2135、2137 | 2:1，两胜 | 8 | 1 |

有效记录 12、下载/解析错误 0、自对局 0；选定记录为 6 胜、4 平、2 负。这个包按对手、阵营和结果条件抽样，不能用 50% 当全平台胜率。逐场平台 ELO 增量合计 +0.55，仅是所选记录增量之和，不是连续完整评测的净积分变化。

目前确认的是三种不同瓶颈：对 v 执蓝携弹结束、对第一组执红弹尽无击杀、对 airprofly 的交战几何和中段生存差异。没有证据支持把所有问题都归为“太保守”。

## 证据引用约定

下文帧号为 ACMI `#` 记录的零基顺序，不是 Player.step 调用次数；时间为仿真秒。所引用行为是回放中的实际机动 `ManeuverType`，不是内部行为树阶段。缺少运行日志，无法引用内部阶段切换、雷达列表、排序目标、发射拒绝原因或异常堆栈。工具不会用机动名称伪造阶段名称。

### F1 已确认：对 v 执蓝的出弹机会严重不足，余弹不是零

- match 2133，blue_1 在 185 s / 帧 184 发射一枚，距离 60.2 km；该弹最近同步采样距离约 15.67 km。[发射行 952](../incoming/cr76_review/match_2133/replay.acmi:952)，最近距离证据见行 1469 / 帧 261 / 262 s。
- blue_1 最后在 305 s / 帧 304 出现，剩三枚。[行 1747](../incoming/cr76_review/match_2133/replay.acmi:1747)。敌方 272 s 发射的导弹在同帧最近约 371 m，时间和空间相符，但 ACMI 本身不是权威伤害事件。[导弹行 1744](../incoming/cr76_review/match_2133/replay.acmi:1744)。
- blue_2 在 310 s / 帧 309 发射唯一一枚，目标 red_1；最近同步采样约 700 m。[发射行 1774](../incoming/cr76_review/match_2133/replay.acmi:1774)，最近行 2084 / 帧 366 / 367 s。
- blue_2 末次记录为 514 s / 帧 513，仍剩三枚。[行 2794](../incoming/cr76_review/match_2133/replay.acmi:2794)。平台比分为蓝方 0、红方 2；不能因飞机只比比赛终止早一秒消失就把它判为存活。
- 对照 match 2131 执红：red_1 同样在 305 s 最后出现，但先发了两枚；red_2 在 294、310、356、404 s 共四枚，分别攻击 blue_2、blue_1、blue_2、blue_2。310 s 弹最近约 225 m，356 s 弹最近约 372 m。证据分别见[行 1674](../incoming/cr76_review/match_2131/replay.acmi:1674)、[行 1785](../incoming/cr76_review/match_2131/replay.acmi:1785)、[行 2052](../incoming/cr76_review/match_2131/replay.acmi:2052)、[行 2245](../incoming/cr76_review/match_2131/replay.acmi:2245)。

**判断：**优先排查 2 号机防御后重新接敌、目标选择与开火窗口，不能只提高全队发射数量。究竟被哪条门控挡住，当前证据不足。

### H1 待验证：防御后的参考目标和重新接敌可能存在问题

match 2133 的 blue_2 在后半段经过：

| 仿真秒 / 帧 | 实际机动 | 日志行 |
|---|---|---|
| 434 / 433 | EXTEND → ZONE_RESET | [2410](../incoming/cr76_review/match_2133/replay.acmi:2410) |
| 453 / 452 | ZONE_RESET → EXTEND | [2489](../incoming/cr76_review/match_2133/replay.acmi:2489) |
| 472 / 471 | EXTEND → DESCEND_ACCELERATE | [2584](../incoming/cr76_review/match_2133/replay.acmi:2584) |

最后一枚敌弹在 451 s 发射，514 s 最近同步采样约 13.7 m，[发射行 2477](../incoming/cr76_review/match_2133/replay.acmi:2477)、[最近行 2792](../incoming/cr76_review/match_2133/replay.acmi:2792)。

本地源码 `AdaptiveFlight.commit` 在没有防御参考时确有 ZONE_RESET / DESCEND_ACCELERATE 的备用分支。然而回放没有雷达目标表、`defense_reference`、威胁保持计时器和最终动作日志，不能认定这里就是该分支，更不能确认修复缓存会改变 0:2。下一步检查应记录这些字段及每帧开火拒绝原因，并做同条件消融，而不是先改成固定向左或向右。

### F2 已确认：对第一组执红属于弹尽未取得战果

match 2116，我方 225 s 首射，对手 175 s 首射；我方八枚、对手四枚，平台最终 2:2。我方飞机最终弹量均零；全体我方导弹最近同步采样距离都大于 2.2 km。225 s 发射证据[行 1204 / 帧 224](../incoming/cr76_review/match_2116/replay.acmi:1204)，最后一枚 614 s 发射[行 3763 / 帧 613](../incoming/cr76_review/match_2116/replay.acmi:3763)，最近 2237 m 位于 674 s，[行 4195 / 帧 673](../incoming/cr76_review/match_2116/replay.acmi:4195)。

对照 match 2128 执蓝也发了八枚，541 s 发射的一枚在 604 s 最近约 231 m，敌方 red_1 随后不再出现；平台最终 2:1。[发射行 3313 / 帧 540](../incoming/cr76_review/match_2128/replay.acmi:3313)、[最近行 3761 / 帧 603](../incoming/cr76_review/match_2128/replay.acmi:3761)。

**判断：**此类平局需要提高窗口质量与协同，不是解除发射间隔就能解决。现有数据不能证明哪种射程或补射规则会提高胜率。

### F3 已确认：对 airprofly 的一枚中段导弹出现显著几何差异

- 执红 match 2136：325 s 发射，最近同步采样约 590 m，384 s；我方 red_2 最后出现在 511 s，剩一枚。[发射行 1883 / 帧 324](../incoming/cr76_review/match_2136/replay.acmi:1883)、[最近行 2358 / 帧 383](../incoming/cr76_review/match_2136/replay.acmi:2358)、[飞机末次行 3282 / 帧 510](../incoming/cr76_review/match_2136/replay.acmi:3282)。
- 执蓝 match 2137：同为 325 s 发射，最近同步采样约 381 m，385 s；敌方 red_1 最后出现在该秒，我方双机最终存活。[发射行 1886 / 帧 324](../incoming/cr76_review/match_2137/replay.acmi:1886)、[最近行 2372 / 帧 384](../incoming/cr76_review/match_2137/replay.acmi:2372)。

**判断：**两条轨迹的结果对几何有明显敏感性，值得核对初始位置、转向侧、目标航向与高度。不能用 1 Hz 采样的最近距离直接反推出精确最近接点或断言命中机制有误。

### F4 已确认：旧分析器的终场存活判断不能替代平台比分

原 `analyze_head_to_head.py` 采用“末次出现距终场超过 2 s”作为损失判断。match 2133 的 blue_2 在 514 s 最后出现、终场 515 s，旧工具会列为存活，但平台记录为 0:2。match 2131 的对手 blue_2 也有同类终场边缘情况。

新复盘工具直接保存平台比分，不从轨迹终止推导存活或把某枚导弹强行标为击杀；最近距离仅作为独立证据。没有覆盖或更改用户原始回放与分析结果。

## 实际执行的检查

```powershell
& ./bvr-mission-20261126/.venv/Scripts/python.exe scripts/review_cr76_handoff.py --input incoming/cr76_review --output validation/cr76_handoff_review.json
& ./bvr-mission-20261126/.venv/Scripts/python.exe scripts/test_review_handoff.py
```

结果：48 文件哈希通过、12 记录解析通过、六组重复轨迹得到独立核对；四项合成工程测试通过，分别检查终场损失保留平台比分、篡改哈希拒绝、帧号与秒分离、重复轨迹分组。合成数据只验证工具，不是新增对战。

本轮没有修改 Agent 战术，没有运行新的仿真或提交平台。因此没有改动前后对局成绩提升可报告；基线就是上述 CR7.6 原始平台成绩。后续对照必须保持同一对手版本、阵营和场景；需要新平台对局或本地对手实现才能验证优化因果，现有 ACMI 不能还原当时的雷达观测并重新闭环对抗。

完整逐场平台 ELO、帧号、行号、实际机动切换和导弹近距证据见 `validation/cr76_handoff_review.json`。原始交接包留在 `incoming/` 并排除 Git。
