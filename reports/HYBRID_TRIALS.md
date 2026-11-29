# 三版组合策略本地试验

平台证据见 THREE_VERSION_PLATFORM_REVIEW.md、THREE_VERSION_TRAJECTORY_EVIDENCE.md。这里保留所有候选实测结果，包括退步和未完成项。
独立官方仿真容器、冻结 Agent 源码、相同场景、每对手红蓝各一场。不是平台强敌实战。

| 试验 | 状态 | 有效局 | 胜 / 平 / 负 / 错误 |
|---|---|---|---|
| experiments\20261129_132413_hybrid87_coverage62 | 完成 | 8 | 1 / 7 / 0 / 0 |
| experiments\20261129_132413_hybrid87_nearest58 | 完成 | 8 | 2 / 4 / 2 / 0 |
| experiments\20261129_132413_hybrid87_nearest62 | 完成 | 8 | 2 / 5 / 1 / 0 |
| experiments\20261129_132413_hybrid87_nearest62support | 完成 | 8 | 4 / 3 / 1 / 0 |
| experiments\20261129_132530_hybrid87_cr81_reference | 完成 | 8 | 3 / 4 / 1 / 0 |
| experiments\20261129_132530_hybrid87_cr85_reference | 完成 | 8 | 4 / 4 / 0 / 0 |
| experiments\20261129_132531_hybrid87_cr84_reference | 完成 | 8 | 3 / 4 / 1 / 0 |
| experiments\20261129_132629_hybrid87_legacy_guarded | 完成 | 8 | 1 / 7 / 0 / 0 |
| experiments\20261129_132629_hybrid87_legacy_unlearned | 完成 | 8 | 0 / 7 / 1 / 0 |
| experiments\20261129_132717_hybrid87_leader_defense | 完成 | 8 | 1 / 6 / 1 / 0 |
| experiments\20261129_132717_hybrid87_leader_support | 完成 | 8 | 2 / 6 / 0 / 0 |
| experiments\20261129_132812_hybrid87_follow54 | 完成 | 8 | 0 / 8 / 0 / 0 |
| experiments\20261129_132812_hybrid87_follow54support | 完成 | 8 | 2 / 5 / 1 / 0 |
| experiments\20261129_132927_hybrid87_lead_pressure | 完成 | 8 | 5 / 3 / 0 / 0 |
| experiments\20261129_132927_hybrid87_wing_pressure | 完成 | 8 | 1 / 6 / 1 / 0 |
| experiments\20261129_133127_hybrid87_handoff_guard | 完成 | 8 | 4 / 4 / 0 / 0 |
| experiments\20261129_133328_hybrid87_lead_validation | 完成 | 12 | 9 / 2 / 1 / 0 |
| experiments\20261129_133339_hybrid87_handoff_validation | 完成 | 12 | 10 / 2 / 0 / 0 |
| experiments\20261129_133537_hybrid87_final_source | 完成 | 2 | 2 / 0 / 0 / 0 |
| experiments\20261129_133916_hybrid87_lead60 | 完成 | 8 | 1 / 6 / 1 / 0 |
| experiments\20261129_133916_hybrid87_lead_follow | 完成 | 8 | 3 / 5 / 0 / 0 |

每场比分、阵营、实际对手源码指纹、结果及回放路径见 `validation/hybrid_trials.json`。
本轮相关试验均已完成，尚未得到可推荐替换 CR8.5 的组合；不能只取对某个旧版赢的两场忽略新增败局。
