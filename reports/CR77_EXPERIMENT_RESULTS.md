# CR7.7 候选实验与交付结论

日期：2026-11-28（本机）。**本轮没有发布 3.4，没有替换 CR7.7 或生成新提交 ZIP。** 各候选都有退步。可运行代码由 `scripts/build_v34_candidates.py` 重建；v34 只是实验脚本名称。

## 同条件对照

相同官方固定场景、相同对手源码、红蓝各一局，每场新建容器；未保证仿真种子一致。比分为我方:对手剩余飞机。guardian、entry54 是本地策略，并非平台对手源码。快照在 `benchmarks/cr77_guardian` 和 `benchmarks/cr77_entry54`，指纹与原实验一致。

| 方案 | guardian 红 | guardian 蓝 | entry54 红 | entry54 蓝 | 有效/错误 | 胜/平/负 | 固定同 ELO 平均增量 |
|---|---|---|---|---|---|---|---:|
| 7.7 基线 | 1:2 | 2:2 | 2:0 | 2:0 | 4/0 | 2/1/1 | +8.00 |
| stage35 | 2:2 | 2:0 | 2:0 | 2:0 | 4/0 | 3/1/0 | +18.00 |
| stage45 | 2:2 | 2:2 | 2:0 | 2:0 | 4/0 | 2/2/0 | +12.00 |
| stagecover35 | 2:1 | 2:2 | 2:0 | 2:0 | 4/0 | 3/1/0 | +16.00 |
| counter35 | 2:2 | 2:2 | 2:0 | 2:0 | 4/0 | 2/2/0 | +12.00 |
| pressure68 | 2:2 | 2:2 | 2:0 | 2:2 | 4/0 | 1/3/0 | +6.00 |
| opencover | 2:2 | 2:2 | 0:2 | 1:1 | 4/0 | 0/3/1 | -6.00 |
| pressureopen | 0:2 | 0:2 | 2:1 | 2:0 | 4/0 | 2/0/2 | -2.00 |

每行仅包含相同四个条件，不混入其他对手或自对局。固定同 ELO 换算不是平台积分或预测。新候选没有平台 ELO。

## 假设与去留

- **stage35**：远来袭先 CRANK_SUPPORT，距离或 TTC 到 35 km / 35 s 后锁定 EXTEND。上述四局改善，但对 7.7 复跑红方 1:2 负、蓝方 2:2 平；对 Wall 两侧仅 1:0（旧版已有两场 2:0）。保留实验，没有作为强版发布。
- **stage45**：更早进入硬防御；对 7.7 仍一负一平。
- **stagecover35**：分段防御叠加首轮分工；对 7.7 仍一负一平。
- **counter35**：只改远距禁射门控，沿用 EXTEND。对 7.7 红方 2:0 胜、蓝方 0:2 负，有明显阵营差异。
- **pressure68**：保持原防御，把首次迎头门槛从 62 改为 68 km。对 7.7 红蓝均 2:0，但 entry54 蓝方从胜变平。
- **opencover**：队友实际具有合法窗口、待确认请求或在空导弹时才保留首轮目标。回归能检出机会阻断，但对 7.7 一平一负、entry54 红方 0:2 负，没有采用。
- **pressureopen**：68 km 首射结合可达分工。对 7.7 红蓝均 2:1，却对 guardian 红蓝均 0:2 负；补充对 3.2 一负一平。机制检查通过不等于战术收益通过，没有采用。

## 带引用的本地样例

match `20261128_114026_cr77_review_control/000_guardian_red` 两机均零实际出弹，最终 1:2 负。证据文件：`experiments/20261128_114026_cr77_review_control/000_guardian_red/red.jsonl`。

- 第 172 行：输入帧 171，t=172s，两机进入防御禁射。
- 第 175 行：帧 174，t=175s，两机均在约 61.9 km，仍被 `defending against incoming missile` 阻挡。
- 日志保留真实共享阶段 `commit`、节点 `IndependentManeuver` 和实际动作 EXTEND，没有把机动冒充共享阶段。

候选 match `20261128_113858_stage35_probe/000_guardian_red` 的 `red.jsonl:172`（帧 171，t=172s）二号机获得 56.08 km 请求；第 176 行（帧 175，t=176s）确认导弹实体并锁定硬防御。全局发射 6 枚、最终 2:2 平。请求与实际出弹分开记录。这确认了本地门控机制，不能证明平台 4022/4272 的雷达条件相同。

全部日志引用见 `validation/cr77_local_gate_evidence.json`。导弹结局见 `validation/cr77_local_missile_events.json`，采用仿真器 hits/missed 终结事件。平台证据和假设见 [CR77_HANDOFF_REVIEW.md](CR77_HANDOFF_REVIEW.md)。

## 全部运行结果

60 场尝试：59 个有效结果、1 个错误。超时保留，不折算为平局。stage35 对 7.7 执红首跑提示单局 runner 180 秒预算超时，462 步中止；复跑完成，1:2 负。没有证据说明这是单次 Player.step 超时。

| 实验后缀 | 尝试 | 胜 | 平 | 负 | 错误 |
|---|---:|---:|---:|---:|---:|
| stage35_probe | 6 | 3 | 2 | 0 | 1 |
| stage45_probe | 6 | 2 | 3 | 1 | 0 |
| cr77_review_control | 4 | 2 | 1 | 1 | 0 |
| stage35_validation | 8 | 6 | 1 | 1 | 0 |
| stagecover35_probe | 6 | 3 | 2 | 1 | 0 |
| counter35_probe | 6 | 3 | 2 | 1 | 0 |
| pressure68_probe | 6 | 3 | 3 | 0 | 0 |
| opencover_probe | 6 | 0 | 4 | 2 | 0 |
| pressureopen_probe | 6 | 4 | 0 | 2 | 0 |
| pressureopen_validation | 6 | 4 | 1 | 1 | 0 |

逐局比分、完整实验名、指纹和换算见 `validation/cr77_experiment_results.json`。不能把不同实验合并后的胜率解释为某个候选的强度。

## 回归和复现

- 交接检查 5 项通过，版本对照工具 5 项通过。
- 分段防御 6 项通过：远距反击、近距禁射、硬防御锁定、缺失雷达、reset 清理及同帧 update 幂等。
- 可达分工：旧 7.7 为 2 失败、2 通过；修正候选 4 通过。
- 组合候选：恢复检查 6 项通过，行为契约 11 通过、2 项不适用跳过，朝向门控 2 通过，官方规划及计分检查 2 通过。
- 最终脚本重建九种候选，全部指纹一致；只有七种参加对战，其余两种未声明对战成绩。

原始输出见 `validation/cr77_review_regressions.json`，重建指纹见 `validation/cr77_candidate_reproduction.json`。没有上传平台或修改官方场景、物理、命中判定及回放。

```powershell
$python = '.\bvr-mission-20261126\.venv\Scripts\python.exe'
# 使用尚不存在的输出根目录；六次调用生成不同名称。
& $python scripts/build_v34_candidates.py --output-root experiments/review_new
& $python scripts/build_v34_candidates.py --output-root experiments/review_new --coverage
& $python scripts/build_v34_candidates.py --output-root experiments/review_new --counter-only
& $python scripts/build_v34_candidates.py --output-root experiments/review_new --early-pressure
& $python scripts/build_v34_candidates.py --output-root experiments/review_new --reachable-coverage
& $python scripts/build_v34_candidates.py --output-root experiments/review_new --reachable-coverage --early-pressure
$env:BVR_STAGED_AGENT = 'experiments/review_new/stage35/player.py'
& $python scripts/test_staged_defense.py
$env:BVR_COVERAGE_AGENT = 'experiments/review_new/opencover/player.py'
& $python scripts/test_reachable_coverage.py
& $python scripts/evaluate.py --agent experiments/review_new/stage35/player.py --opponents benchmarks/cr77_guardian/player.py benchmarks/cr77_entry54/player.py releases/SkateGuard_v3_3_0/player.py --repeats 1 --port 19951 --label stage35_recheck
```

实验日志、原始 ACMI 和登录会话不提交 Git。stage35 留作下一轮相同平台对手版本、相同阵营的验证候选；目前没有证据支持“已修复平台败局”或“已经更强”。
