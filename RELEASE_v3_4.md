# CR7.8 / SkateGuard 3.4 提交版

提交文件：`dist/SkateGuard_v3_4_0.zip`（37,778 字节）。平台 Player 可命名为 **CR7.8**。只上传 ZIP，沿用已成功提交 7.7 的操作；不用额外上传 JSON。源码为 `releases/SkateGuard_v3_4_0/`，内部包名 `split66_core`。

本轮选中版本实跑 **16 场：14 胜、2 平、0 负、0 错误**，包括对 7.7 红蓝均 2:1 获胜。本地固定场景成绩不代表平台胜率；尚未上传平台或发起对局。

后续用户已确认该包在平台名为 **CR7.8**。当前终局为一方飞机及导弹总数为零或达到时限；本地官方实现已包含导弹延迟结束逻辑，新增 7 项残局检查通过。详情见 [终局规则核对](reports/TERMINAL_RULES_20261128.md)。上句“尚未上传”指生成此报告时，本助手没有执行上传。

## 修改和原因

1. **首次迎头门槛 62 → 66 km。** 争取在对手导弹触发完全规避前完成首射；横向 54 km、背离 35 km 保持原门槛。发射请求与实际出弹存在延迟。本地对 guardian 的首弹从基线执蓝 382s 提前到 173s，执红从零出弹变为实际两枚。
2. **只释放明显不可达的首轮预留。** 本机到原分配目标超过 70 km、队友到其预留目标超过 70 km、自己对近处目标又至少近 10 km 时，允许使用本机的合法开火窗口。队友待确认请求或目标已被在空导弹覆盖时继续保留目标，普通双机分工不变。对应 CR7.7 两场红方回放中“二号机近处约 62 km、队友约 75 km”的假设；线上雷达与内部目标分配缺失，尚不能宣称已经闭环修复那两场。
3. **保留补射纪律和规避。** 已实际出弹后的门槛仍为迎头 54 / 横向 48 / 背离 30 km，保留本机雷达、45s 同目标间隔、同目标最多两枚在空、待确认和失败退避。本轮试过的分段防御没有进入最终包。

平台原始证据及行号见 [CR77_HANDOFF_REVIEW.md](reports/CR77_HANDOFF_REVIEW.md)。本轮不是把上一轮失败候选重命名：最终为新建的 `split66`，未采用宽泛解除队友目标预留的 `opencover`，也未采用 68 km 与分段防御的组合。

## 提交版本完整战绩

比分为本版本:对手剩余飞机；每一条件红蓝各一局。

| 对手 | 执红 | 执蓝 |
|---|---|---|
| CR7.7 / 3.3 本地源码 | 胜 2:1 | 胜 2:1 |
| guardian 本地快照 | 平 2:2 | 平 2:2 |
| entry54 本地快照 | 胜 2:0 | 胜 2:0 |
| CR7.6 / 3.2 本地源码 | 胜 2:1 | 胜 2:1 |
| Grind | 胜 1:0 | 胜 1:0 |
| Wall | 胜 2:0 | 胜 1:0 |
| 本地随机策略 seed 11 | 胜 2:0 | 胜 2:0 |
| 本地随机策略 seed 47 | 胜 2:0 | 胜 2:0 |

随机策略是自建动作基线，不是官方 builtin_random；种子是策略随机数种子，未声称改变 mission 场景。guardian、entry54 是项目本地策略，非平台强敌源码。

## 本轮新跑的同条件比较

相同官方固定场景、相同 guardian / entry54 源码，各红蓝一局；每场新建容器。没有保证 mission 随机种子一致。

| 指标 | 7.7 基线 | CR7.8 提交版 |
|---|---:|---:|
| 有效局 | 4 | 4 |
| 错误局 | 0 | 0 |
| 胜 / 平 / 负 | 2 / 1 / 1 | 2 / 2 / 0 |
| guardian 红 / 蓝 | 1:2 / 2:2 | 2:2 / 2:2 |
| entry54 红 / 蓝 | 2:0 / 2:0 | 2:0 / 2:0 |
| 固定同 ELO 平均增量 | +8.00 | +12.00 |

固定同 ELO 值按用户计分公式换算，只作比较，不是平台 ELO 或预测。平台积分变化不可得。改进证据包括直接对 7.7 两胜和四局代理比较；样本不足以证明对全部平台对手都更强。

guardian 两局仍为平局，Wall 蓝方剩一架，仍有改善空间。平台第四次提交、v7.1-Player 等四个对手的源码不在本地，未伪称已战胜它们。

## 候选筛选和全部尝试

本轮共 **56 场尝试，56 场有效，0 错误**；所有结果含未选方案均保留在 `validation/v34_results.json`。

| 方案及实验 | 有效局 | 胜 / 平 / 负 |
|---|---:|---|
| pressure66 首轮 / 补充 | 6 + 6 | 4/2/0 + 6/0/0 |
| staged66 首轮 / 补充 | 6 + 6 | 3/3/0 + 6/0/0 |
| staged68 首轮 / 补充 | 6 + 6 | 4/2/0 + 5/0/1 |
| 7.7 本轮四局对照 | 4 | 2/1/1 |
| split66 最终版首轮 / 补充 | 8 + 8 | 6/2/0 + 8/0/0 |

staged66 和 staged68 让远来袭先侧偏，近威胁锁定 EXTEND；staged68 对 3.2 执蓝 1:2 败，两个分段方案对 Wall 均仅 1:0。pressure66 保留原防御、对 7.7 和 3.2 均红蓝获胜。最终 split66 在其基础上增加窄范围几何修正，完成全部配对后选择。

## 回归、性能和包校验

- 新首射检查 6 项通过；新分工检查 5 项通过，原 7.7 分别在关键新行为上失败。
- 既有恢复检查 6 通过，行为契约 12 通过、1 项不适用跳过；朝向检查 2 通过，官方缓存及计分检查 2 通过。合计 33 通过、1 跳过。
- 两机合成观测连续 1,500 次 step：中位 0.298 ms、P99 0.899 ms、最大 3.217 ms。仅代表本机合成检查，不是平台时间保证。
- 四种候选由最终构建脚本重建，源码指纹全部与实测快照一致。
- 提交源码指纹与最终两组评测快照一致；ZIP 中每个 Python 文件与提交源码逐字一致，解压后在独立进程通过导入及动作契约校验。只用标准库。
- 未修改官方场景、物理、命中判定、回放或敌机观测权限；不依据对手名称、平台 ID 或阵营选择作弊分支。

源码指纹：`3567108a1ebeccba1cb389990237d9d225df7b5573ee81afd1ec5fafa5aadd2b`。

ZIP SHA256：`b393ebe5de4960ff518b35506800608fcd030d17d8cded530bcafc394e66d1c0`。

验证文件：`validation/v34_regressions.json`、`v34_old_behavior_checks.json`、`v34_step_profile.json`、`v34_package_verification.json`。实际导弹结局由仿真器 hits/missed 记录，见 `v34_tactics.json`；逐帧门控和日志行引用见 `v34_gate_evidence.json`。未终结导弹保留 unknown，不按采样接近距离归属击杀。

```powershell
$python = '.\bvr-mission-20261126\.venv\Scripts\python.exe'
$env:BVR_CR78_AGENT = 'releases/SkateGuard_v3_4_0/player.py'
& $python scripts/test_cr78.py
& $python scripts/test_cr78_coverage.py
& $python scripts/package.py --agent releases/SkateGuard_v3_4_0
& $python scripts/evaluate.py --agent releases/SkateGuard_v3_4_0/player.py --opponents releases/SkateGuard_v3_3_0/player.py benchmarks/cr77_guardian/player.py benchmarks/cr77_entry54/player.py --repeats 1 --port 19961 --label cr78_recheck
# 输出目录须尚不存在；重建最终候选。
& $python scripts/build_cr78_candidates.py --output-root experiments/cr78_new --split-coverage
```

下一轮平台验证保留同一对手版本下红蓝配对、所有败局和平局；7.7 保留作为线上比较基线。当前只交付 ZIP，没有自动上传。
