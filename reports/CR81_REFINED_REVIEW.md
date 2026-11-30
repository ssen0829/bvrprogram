# 原版 CR8.1 小幅增强对照

基线直接使用 releases/SkateGuard_v3_6_0。每个消融只改一个战术参数。

| 分支 | 同组局数 | 原版胜/平/负 | 改动后胜/平/负 | 逐条件变化 |
|---|---:|---|---|---|
| follow58 | 8 | 1/7/0 | 1/5/2 | {'unchanged': 4, 'regressed': 3, 'improved': 1} |
| interval35 | 8 | 1/7/0 | 1/7/0 | {'unchanged': 8} |
| support25 | 8 | 1/7/0 | 2/6/0 | {'unchanged': 5, 'improved': 2, 'regressed': 1} |
| support25 完整对照 | 24 | 9/14/1 | 10/14/0 | {'unchanged': 20, 'improved': 3, 'regressed': 1} |

## 改动范围

follow58：后续迎头射程 54→58 km；interval35：远距补射最短间隔 45→35 s；support25：本机非主动导引导弹的支援预算 35→25 s。
最终候选若采用 support25，则不混入另外两项或后续版本策略；首发 62 km、后续 54 km、最近合法目标、60 km/60 s 防御和 45 s 远距补射间隔沿用原版。
25 s 不是导弹必然完成自主制导的物理阈值，而是本轮对照测试的支援预算。不能据此断言所有导弹都无需后续更新。

## 逐局对照

| 对手 | 阵营 | 原版 | 候选 | 原版证据 | 候选证据 |
|---|---|---|---|---|---|
| experiments/cr87review/hold48proxy87/player.py | red | draw 2:2 | draw 2:2 | experiments\20261129_221951_cr81refine_baseline_screen\000_hold48proxy87_red/result.json:1 | experiments\20261129_222021_cr81refine_support25_screen\000_hold48proxy87_red/result.json:1 |
| experiments/cr87review/hold48proxy87/player.py | blue | draw 2:2 | draw 1:1 | experiments\20261129_221951_cr81refine_baseline_screen\001_hold48proxy87_blue/result.json:1 | experiments\20261129_222021_cr81refine_support25_screen\001_hold48proxy87_blue/result.json:1 |
| releases/SkateGuard_v3_9_1/player.py | red | draw 2:2 | win 2:1 | experiments\20261129_221951_cr81refine_baseline_screen\002_SkateGuard_v3_9_1_red/result.json:1 | experiments\20261129_222021_cr81refine_support25_screen\002_SkateGuard_v3_9_1_red/result.json:1 |
| releases/SkateGuard_v3_9_1/player.py | blue | draw 2:2 | win 1:2 | experiments\20261129_221951_cr81refine_baseline_screen\003_SkateGuard_v3_9_1_blue/result.json:1 | experiments\20261129_222021_cr81refine_support25_screen\003_SkateGuard_v3_9_1_blue/result.json:1 |
| benchmarks/cr77_guardian/player.py | red | win 2:1 | draw 2:2 | experiments\20261129_221951_cr81refine_baseline_screen\004_cr77_guardian_red/result.json:1 | experiments\20261129_222021_cr81refine_support25_screen\004_cr77_guardian_red/result.json:1 |
| benchmarks/cr77_guardian/player.py | blue | draw 2:2 | draw 2:2 | experiments\20261129_221951_cr81refine_baseline_screen\005_cr77_guardian_blue/result.json:1 | experiments\20261129_222021_cr81refine_support25_screen\005_cr77_guardian_blue/result.json:1 |
| experiments/cr83/offset66proxy/player.py | red | draw 2:2 | draw 2:2 | experiments\20261129_221951_cr81refine_baseline_screen\006_offset66proxy_red/result.json:1 | experiments\20261129_222021_cr81refine_support25_screen\006_offset66proxy_red/result.json:1 |
| experiments/cr83/offset66proxy/player.py | blue | draw 2:2 | draw 2:2 | experiments\20261129_221951_cr81refine_baseline_screen\007_offset66proxy_blue/result.json:1 | experiments\20261129_222021_cr81refine_support25_screen\007_offset66proxy_blue/result.json:1 |
| experiments/cr84/baitproxy84/player.py | red | draw 2:2 | draw 2:2 | experiments\20261129_222421_cr81refine_baseline_holdout\000_baitproxy84_red/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\000_baitproxy84_red/result.json:1 |
| experiments/cr84/baitproxy84/player.py | blue | loss 2:0 | draw 1:1 | experiments\20261129_222421_cr81refine_baseline_holdout\001_baitproxy84_blue/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\001_baitproxy84_blue/result.json:1 |
| benchmarks/cr77_entry54/player.py | red | win 2:0 | win 2:1 | experiments\20261129_222421_cr81refine_baseline_holdout\002_cr77_entry54_red/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\002_cr77_entry54_red/result.json:1 |
| benchmarks/cr77_entry54/player.py | blue | win 0:2 | win 1:2 | experiments\20261129_222421_cr81refine_baseline_holdout\003_cr77_entry54_blue/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\003_cr77_entry54_blue/result.json:1 |
| experiments/reply88/long67support55/player.py | red | draw 2:2 | draw 2:2 | experiments\20261129_222421_cr81refine_baseline_holdout\004_long67support55_red/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\004_long67support55_red/result.json:1 |
| experiments/reply88/long67support55/player.py | blue | draw 2:2 | draw 2:2 | experiments\20261129_222421_cr81refine_baseline_holdout\005_long67support55_blue/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\005_long67support55_blue/result.json:1 |
| releases/SkateGuard_v3_2_0/player.py | red | draw 1:1 | draw 2:2 | experiments\20261129_222421_cr81refine_baseline_holdout\006_SkateGuard_v3_2_0_red/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\006_SkateGuard_v3_2_0_red/result.json:1 |
| releases/SkateGuard_v3_2_0/player.py | blue | draw 1:1 | draw 2:2 | experiments\20261129_222421_cr81refine_baseline_holdout\007_SkateGuard_v3_2_0_blue/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\007_SkateGuard_v3_2_0_blue/result.json:1 |
| releases/SkateGuard_v3_15_0/player.py | red | draw 2:2 | draw 2:2 | experiments\20261129_222421_cr81refine_baseline_holdout\008_SkateGuard_v3_15_0_red/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\008_SkateGuard_v3_15_0_red/result.json:1 |
| releases/SkateGuard_v3_15_0/player.py | blue | draw 2:2 | draw 2:2 | experiments\20261129_222421_cr81refine_baseline_holdout\009_SkateGuard_v3_15_0_blue/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\009_SkateGuard_v3_15_0_blue/result.json:1 |
| grind | red | win 1:0 | win 1:0 | experiments\20261129_222421_cr81refine_baseline_holdout\010_grind_red/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\010_grind_red/result.json:1 |
| grind | blue | win 0:1 | win 0:1 | experiments\20261129_222421_cr81refine_baseline_holdout\011_grind_blue/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\011_grind_blue/result.json:1 |
| wall | red | win 2:0 | win 2:0 | experiments\20261129_222421_cr81refine_baseline_holdout\012_wall_bt_red/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\012_wall_bt_red/result.json:1 |
| wall | blue | win 0:2 | win 0:2 | experiments\20261129_222421_cr81refine_baseline_holdout\013_wall_bt_blue/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\013_wall_bt_blue/result.json:1 |
| demo | red | win 2:0 | win 1:0 | experiments\20261129_222421_cr81refine_baseline_holdout\014_bt_demo_red/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\014_bt_demo_red/result.json:1 |
| demo | blue | win 0:2 | win 0:2 | experiments\20261129_222421_cr81refine_baseline_holdout\015_bt_demo_blue/result.json:1 | experiments\20261129_222432_cr81refine_support25_holdout\015_bt_demo_blue/result.json:1 |

## 变化场次日志引用

- `('releases/SkateGuard_v3_9_1/player.py', 'red', 0)`：improved。官方命中/脱靶事件：`experiments\20261129_222021_cr81refine_support25_screen\002_SkateGuard_v3_9_1_red\missile_outcomes.json`。
  - `experiments\20261129_222021_cr81refine_support25_screen\002_SkateGuard_v3_9_1_red\red.jsonl:157`，帧秒 157.0，发射目标 blue_2。
  - `experiments\20261129_222021_cr81refine_support25_screen\002_SkateGuard_v3_9_1_red\red.jsonl:228`，帧秒 228.0，发射目标 blue_1。
  - `experiments\20261129_222021_cr81refine_support25_screen\002_SkateGuard_v3_9_1_red\red.jsonl:185`，帧秒 185.0：red_2 在导弹年龄 25.0 s 时恢复接近。此为行为变化证据，不能单独证明胜因。
- `('releases/SkateGuard_v3_9_1/player.py', 'blue', 0)`：improved。官方命中/脱靶事件：`experiments\20261129_222021_cr81refine_support25_screen\003_SkateGuard_v3_9_1_blue\missile_outcomes.json`。
  - `experiments\20261129_222021_cr81refine_support25_screen\003_SkateGuard_v3_9_1_blue\blue.jsonl:157`，帧秒 157.0，发射目标 red_2。
  - `experiments\20261129_222021_cr81refine_support25_screen\003_SkateGuard_v3_9_1_blue\blue.jsonl:214`，帧秒 214.0，发射目标 red_1。
  - `experiments\20261129_222021_cr81refine_support25_screen\003_SkateGuard_v3_9_1_blue\blue.jsonl:185`，帧秒 185.0：blue_2 在导弹年龄 25.0 s 时恢复接近。此为行为变化证据，不能单独证明胜因。
- `('benchmarks/cr77_guardian/player.py', 'red', 0)`：regressed。官方命中/脱靶事件：`experiments\20261129_222021_cr81refine_support25_screen\004_cr77_guardian_red\missile_outcomes.json`。
  - `experiments\20261129_222021_cr81refine_support25_screen\004_cr77_guardian_red\red.jsonl:155`，帧秒 155.0，发射目标 blue_2。
  - `experiments\20261129_222021_cr81refine_support25_screen\004_cr77_guardian_red\red.jsonl:232`，帧秒 232.0，发射目标 blue_1。
  - `experiments\20261129_222021_cr81refine_support25_screen\004_cr77_guardian_red\red.jsonl:260`，帧秒 260.0：red_1 在导弹年龄 25.0 s 时恢复接近。此为行为变化证据，不能单独证明胜因。
- `('experiments/cr84/baitproxy84/player.py', 'blue', 0)`：improved。官方命中/脱靶事件：`experiments\20261129_222432_cr81refine_support25_holdout\001_baitproxy84_blue\missile_outcomes.json`。
  - `experiments\20261129_222432_cr81refine_support25_holdout\001_baitproxy84_blue\blue.jsonl:190`，帧秒 190.0，发射目标 red_2。
  - `experiments\20261129_222432_cr81refine_support25_holdout\001_baitproxy84_blue\blue.jsonl:203`，帧秒 203.0，发射目标 red_2。
  - `experiments\20261129_222432_cr81refine_support25_holdout\001_baitproxy84_blue\blue.jsonl:218`，帧秒 218.0：blue_2 在导弹年龄 25.0 s 时恢复接近。此为行为变化证据，不能单独证明胜因。

## 验证与局限

完整结果与源码哈希在 validation/cr81_refine_comparison.json；每局保留冻结源码、决策日志、原始帧、官方弹药结果和 ACMI。
同场景、同对手源码、同阵营，但仿真种子未受控。合成压力对手只覆盖部分行为。未测候选平台 ELO，不能承诺线上胜率或榜单排名。
```powershell
$env:PYTHONDONTWRITEBYTECODE="1"
D:\python312d\python.exe scripts/test_cr81_refine.py
D:\python312d\python.exe scripts/report_cr81_refine.py
```

## 提交候选

包：`dist/CR8.1_refined_candidate.zip`，38235 字节；SHA256 `6b6cc50814f3a6c038eeb35c28cf1d17877a80bc936fb4ea7cf1132065f78144`。
源码：`releases/SkateGuard_v3_17_0`。29 项测试执行通过；旧版支援行为在对应回归检查中按预期失败。
实测冻结源码与发布源码一致（仅包命名空间变更）；相对原版 8.1 唯一战术差异为 SUPPORT_S 35→25。ZIP CRC、源码字节和全部历史 ZIP 哈希校验通过。
建议平台名称：CR8.1-refined。尚未上传，平台名称/Player ID/ELO 均未建立对应。
