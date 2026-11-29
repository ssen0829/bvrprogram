# CR8.6 候选 / SkateGuard 3.13.0 复盘与交付

当前未上传平台。以实际发布的 CR8.5（3.11.0）为对照，使用 8.1 的进攻包线、8.4/8.5 的保护机制和新的开局观测条件分工。

## 同组本地结果

| 版本 | 有效局 | 胜 | 平 | 负 | 错误 |
|---|---:|---:|---:|---:|---:|
| 实际 CR8.5 | 24 | 14 | 10 | 0 | 0 |
| 3.13.0 候选 | 24 | 17 | 7 | 0 | 0 |

逐条件变化：`{'unchanged': 21, 'improved': 3}`。每个对手红蓝各一局；对手源码指纹、场景一致，种子未受控。总胜平负之外，比分与时长也保留在 JSON，不表示同为胜局时表现完全相同。
对照版本用于直接对战时只修改了导入包名以避免 Python 模块缓存冲突，审计确认与实际 CR8.5 的所有 Python 源码归一化一致。

| 对手源码 / 压力样例 | CR8.5 红 / 蓝 | 候选 红 / 蓝 |
|---|---|---|
| experiments/reply88/long67support55/player.py | draw (2:2) / draw (2:2) | draw (2:2) / draw (2:2) |
| experiments/cr83/offset66proxy/player.py | draw (2:2) / draw (2:2) | draw (2:2) / draw (2:2) |
| releases/SkateGuard_v3_6_0/player.py | win (2:1) / win (1:2) | win (2:1) / win (1:2) |
| releases/SkateGuard_v3_9_1/player.py | draw (0:0) / draw (0:0) | draw (2:2) / win (1:2) |
| releases/SkateGuard_v3_2_0/player.py | win (2:1) / win (1:2) | win (2:1) / win (1:2) |
| releases/SkateGuard_v3_11_0/player.py | draw (0:0) / draw (0:0) | win (2:1) / win (1:2) |
| experiments/cr84/baitproxy84/player.py | win (1:0) / win (0:1) | win (1:0) / win (0:1) |
| benchmarks/cr77_guardian/player.py | draw (2:2) / draw (2:2) | draw (2:2) / draw (2:2) |
| grind | win (1:0) / win (0:1) | win (1:0) / win (0:1) |
| benchmarks/cr77_entry54/player.py | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| wall | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| demo | win (2:0) / win (0:2) | win (2:0) / win (0:2) |

比分为红:蓝，结果为我方视角。8.1、8.4、8.5、7.6 使用真实仓库历史源码；Guardian、Entry54 为固定基准，其余压力样例为手写策略，不能等同平台对手。
平台 ELO：CR8.5 最新快照 1748.58；候选尚未评测，ELO 变化缺失。不能从本地结果推算平台涨分。

## 新增平台败局与原因边界

新增 38 局为 24 胜、9 平、5 负，5 负中 4 局执蓝。原始证据见 LATEST_PLATFORM_COLLECTION.md。
- v5：match 9549（红）/9544（蓝）均我方 1:2。对方约 67 km 首射，我方一号机约 56 km 才首射，二号机最后仍余 3 发。
- 原始引用：match_9549/replay.acmi:755（帧 149，对方二号机首射 66734.5 m）；:1064（帧 201，我方一号机首射 56164 m）；:4015（帧 721，我方二号机余弹 3）。完整路径 incoming/latest_platform_20261129_171108/。
- 代码确认远弹防御与防御期间 46 km 还击门槛存在；是否为上述平台败局的主因仍待验证。日志接口 HTTP 403，缺少平台逐帧决策上下文。
- f4v2-ns（9809）与第一组-ver5.2.2（9635）中，我方先首射仍败，说明所有败局不能概括为射程不足。

## 最终改动

1. 每局只用新观察到的敌方导弹、本机新鲜雷达航迹，记录对方首次发射时的近似距离；首次看到导弹必须为弹龄 0–3 秒。
2. 画像仅覆盖首次已观察导弹交换后 60 秒内，避免把追击阶段的近距还击误认为开局策略。
3. 有画像且已记录发射距离都在 40–58 km 内时，一号机使用 62/54 km 迎头首射/补射窗口与最近合法目标优先；二号机保持原覆盖分配。无证据或开局出现更远发射则用原 8.5 分工。
4. 保留原防御、近弹禁射、本机雷达约束、发射确认、覆盖限制、导弹实际目标支持和跨局清理。未合入放宽防御还击或推迟逃逸试验。

这些条件来自本轮调参与回放分析，存在过拟合风险。只确认本地对照收益，不宣称修复 v5 的平台败局。

## 淘汰与回归

无条件首轮还击 64/66 km 均对 8.1 新增败局；收窄还击及短时支持方案未得到胜平负收益，未合入。
不限开局时间的画像曾对 baitproxy84 蓝方由胜变平；日志 experiments/20261129_172712_reply88_observed_holdout/005_baitproxy84_blue/blue.jsonl 帧 323 将约 41 km 的迟来还击记录为画像。新增回归 test_late_retaliation_cannot_reclassify_opening 能检出旧候选，修正版不再记录这一晚期画像。
本轮试验总执行数：108；所有失败/完成状态和逐局结果保留于 validation/observed_release_comparison.json。调参执行数不等于独立样本数。

## 改善条件的日志引用

- `('releases/SkateGuard_v3_9_1/player.py', 'blue', 0)`
  - `experiments\20261129_173013_reply88_opening\001_SkateGuard_v3_9_1_blue\blue.jsonl:167`，帧秒 167.0：`{'t': 167.0, 'event': 'fox3', 'shooter': 'blue_2', 'target': 'red_2', 'out_type': 'skate', 'range_km': 57.52, 'ahead_km': 13.76, 'spacing_km': 19.38}`。
  - `experiments\20261129_173013_reply88_opening\001_SkateGuard_v3_9_1_blue\blue.jsonl:171`，帧秒 171.0：`{'t': 171.0, 'event': 'opponent_launch_profile', 'shooter': 'red_2', 'victim': 'blue_2', 'range_m': 54818.23630468356, 'missile': 'red_2_fox3_1', 'age_s': 1.0}`。
  - `experiments\20261129_173013_reply88_opening\001_SkateGuard_v3_9_1_blue\blue.jsonl:210`，帧秒 210.0：`{'t': 210.0, 'event': 'fox3', 'shooter': 'blue_1', 'target': 'red_1', 'out_type': 'skate', 'range_km': 61.79, 'ahead_km': -1.6, 'spacing_km': 12.68}`。
  - `experiments\20261129_173013_reply88_opening\001_SkateGuard_v3_9_1_blue\blue.jsonl:260`，帧秒 260.0：`{'t': 260.0, 'event': 'fox3', 'shooter': 'blue_1', 'target': 'red_2', 'out_type': 'skate', 'range_km': 53.91, 'ahead_km': 20.22, 'spacing_km': 11.19}`。
  - 官方命中/脱靶终结事件：`experiments\20261129_173013_reply88_opening\001_SkateGuard_v3_9_1_blue/missile_outcomes.json`。
- `('releases/SkateGuard_v3_11_0/player.py', 'red', 0)`
  - `experiments\20261129_173013_reply88_opening\002_SkateGuard_v3_11_0_red\red.jsonl:166`，帧秒 166.0：`{'t': 166.0, 'event': 'fox3', 'shooter': 'red_2', 'target': 'blue_2', 'out_type': 'skate', 'range_km': 57.68, 'ahead_km': 14.31, 'spacing_km': 18.92}`。
  - `experiments\20261129_173013_reply88_opening\002_SkateGuard_v3_11_0_red\red.jsonl:170`，帧秒 170.0：`{'t': 170.0, 'event': 'opponent_launch_profile', 'shooter': 'blue_2', 'victim': 'red_2', 'range_m': 54982.41002071278, 'missile': 'blue_2_fox3_1', 'age_s': 1.0}`。
  - `experiments\20261129_173013_reply88_opening\002_SkateGuard_v3_11_0_red\red.jsonl:210`，帧秒 210.0：`{'t': 210.0, 'event': 'fox3', 'shooter': 'red_1', 'target': 'blue_1', 'out_type': 'skate', 'range_km': 61.7, 'ahead_km': -1.48, 'spacing_km': 12.31}`。
  - `experiments\20261129_173013_reply88_opening\002_SkateGuard_v3_11_0_red\red.jsonl:261`，帧秒 261.0：`{'t': 261.0, 'event': 'fox3', 'shooter': 'red_1', 'target': 'blue_2', 'out_type': 'skate', 'range_km': 53.41, 'ahead_km': 20.14, 'spacing_km': 10.55}`。
  - 官方命中/脱靶终结事件：`experiments\20261129_173013_reply88_opening\002_SkateGuard_v3_11_0_red/missile_outcomes.json`。
- `('releases/SkateGuard_v3_11_0/player.py', 'blue', 0)`
  - `experiments\20261129_173013_reply88_opening\003_SkateGuard_v3_11_0_blue\blue.jsonl:166`，帧秒 166.0：`{'t': 166.0, 'event': 'fox3', 'shooter': 'blue_2', 'target': 'red_2', 'out_type': 'skate', 'range_km': 57.68, 'ahead_km': 13.99, 'spacing_km': 19.4}`。
  - `experiments\20261129_173013_reply88_opening\003_SkateGuard_v3_11_0_blue\blue.jsonl:170`，帧秒 170.0：`{'t': 170.0, 'event': 'opponent_launch_profile', 'shooter': 'red_2', 'victim': 'blue_2', 'range_m': 54982.41002071278, 'missile': 'red_2_fox3_1', 'age_s': 1.0}`。
  - `experiments\20261129_173013_reply88_opening\003_SkateGuard_v3_11_0_blue\blue.jsonl:210`，帧秒 210.0：`{'t': 210.0, 'event': 'fox3', 'shooter': 'blue_1', 'target': 'red_1', 'out_type': 'skate', 'range_km': 61.69, 'ahead_km': -1.06, 'spacing_km': 12.71}`。
  - `experiments\20261129_173013_reply88_opening\003_SkateGuard_v3_11_0_blue\blue.jsonl:260`，帧秒 260.0：`{'t': 260.0, 'event': 'fox3', 'shooter': 'blue_1', 'target': 'red_2', 'out_type': 'skate', 'range_km': 53.72, 'ahead_km': 20.19, 'spacing_km': 11.08}`。
  - 官方命中/脱靶终结事件：`experiments\20261129_173013_reply88_opening\003_SkateGuard_v3_11_0_blue/missile_outcomes.json`。

## 验证与产物

72 次测试执行通过（包含继承用例重复执行）；覆盖画像时效、本机雷达、矛盾证据、reset、动作合法性、终局规则及官方机动接口。
已验证新回归在旧画像候选上按预期失败；这是本地画像归纳问题，不把旧版战术本身称为工程 bug。
发布源码与两组冻结仿真源码归一化一致；ZIP CRC 和 Python 源码字节核对通过。1500 步合成观测 p99 0.431 ms，不能替代平台超时验证。
ZIP：`dist\CR8.6_candidate.zip`，43145 字节，SHA256 `ca1c36c15fe4dd143b7fb80c7881fc9432bdde76e9aef8129e8d1f8d8a6112d8`。
```powershell
$env:PYTHONDONTWRITEBYTECODE="1"
$env:PYTHONIOENCODING="utf-8"
$env:BVR_OBSERVED_AGENT="releases/SkateGuard_v3_13_0/player.py"
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_observed_pressure.py
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_observed_release.py
D:\python312d\python.exe scripts/report_observed_release.py
```
完整仿真命令、参数、对手源码指纹与冻结源码在各运行目录 manifest.json；复跑 evaluate.py 需 Docker 与官方仿真镜像。
