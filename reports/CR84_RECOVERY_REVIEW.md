# CR8.4 开局几何改动对照

目标：以原版 8.4 为父版本，减少开局偏置导致的接敌时序变化。
平台动机：8.4 对 v6 红胜蓝负，8.1 对 v6 双边败、对 v7 双边胜。重复轨迹单独核对，不能当独立样本。
平台证据见 reports/HOLD48_LATEST_REVIEW.md。该证据不能证明开局偏置是直接败因，故采用独立消融检验。

| 分支 | 条件数 | 原版胜/平/负 | 分支胜/平/负 | 改善/退步 |
|---|---:|---|---|---|
| support45 | 8 | 1/6/1 | 1/6/1 | {'unchanged': 8} |
| opening0 | 8 | 1/6/1 | 3/5/0 | {'unchanged': 5, 'improved': 3} |
| follow52 | 8 | 1/6/1 | 0/8/0 | {'unchanged': 6, 'regressed': 1, 'improved': 1} |
| weighted8 | 8 | 1/6/1 | 1/6/1 | {'unchanged': 8} |
| weighted16 | 8 | 1/6/1 | 1/6/1 | {'unchanged': 8} |
| opening0 完整对照 | 24 | 12/10/2 | 12/12/0 | {'unchanged': 18, 'improved': 4, 'regressed': 2} |

support45：支援 35→45s；opening0：关闭二号机开局35s偏置；follow52：后续射程48→52km；weighted8/16：覆盖优先改为有距离成本的目标分配。分支独立测试，不按最优单局拼接。

## 逐局结果

| 对手 | 阵营 | 原版 | 候选 | 原版证据 | 候选证据 |
|---|---|---|---|---|---|
| experiments/cr87review/hold48proxy87/player.py | red | draw 0:0 | draw 0:0 | experiments\20261129_230352_cr84recovery_baseline_screen\000_hold48proxy87_red/result.json:1 | experiments\20261129_230412_cr84recovery_opening0_screen\000_hold48proxy87_red/result.json:1 |
| experiments/cr87review/hold48proxy87/player.py | blue | win 0:1 | win 0:1 | experiments\20261129_230352_cr84recovery_baseline_screen\001_hold48proxy87_blue/result.json:1 | experiments\20261129_230412_cr84recovery_opening0_screen\001_hold48proxy87_blue/result.json:1 |
| releases/SkateGuard_v3_6_0/player.py | red | draw 2:2 | draw 2:2 | experiments\20261129_230352_cr84recovery_baseline_screen\002_SkateGuard_v3_6_0_red/result.json:1 | experiments\20261129_230412_cr84recovery_opening0_screen\002_SkateGuard_v3_6_0_red/result.json:1 |
| releases/SkateGuard_v3_6_0/player.py | blue | draw 2:2 | draw 2:2 | experiments\20261129_230352_cr84recovery_baseline_screen\003_SkateGuard_v3_6_0_blue/result.json:1 | experiments\20261129_230412_cr84recovery_opening0_screen\003_SkateGuard_v3_6_0_blue/result.json:1 |
| benchmarks/cr77_guardian/player.py | red | draw 2:2 | draw 2:2 | experiments\20261129_230352_cr84recovery_baseline_screen\004_cr77_guardian_red/result.json:1 | experiments\20261129_230412_cr84recovery_opening0_screen\004_cr77_guardian_red/result.json:1 |
| benchmarks/cr77_guardian/player.py | blue | draw 2:2 | win 0:1 | experiments\20261129_230352_cr84recovery_baseline_screen\005_cr77_guardian_blue/result.json:1 | experiments\20261129_230412_cr84recovery_opening0_screen\005_cr77_guardian_blue/result.json:1 |
| experiments/cr83/offset66proxy/player.py | red | loss 1:2 | draw 2:2 | experiments\20261129_230352_cr84recovery_baseline_screen\006_offset66proxy_red/result.json:1 | experiments\20261129_230412_cr84recovery_opening0_screen\006_offset66proxy_red/result.json:1 |
| experiments/cr83/offset66proxy/player.py | blue | draw 2:2 | win 1:2 | experiments\20261129_230352_cr84recovery_baseline_screen\007_offset66proxy_blue/result.json:1 | experiments\20261129_230412_cr84recovery_opening0_screen\007_offset66proxy_blue/result.json:1 |
| experiments/cr84/baitproxy84/player.py | red | win 1:0 | win 1:0 | experiments\20261129_230821_cr84recovery_baseline_holdout\000_baitproxy84_red/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\000_baitproxy84_red/result.json:1 |
| experiments/cr84/baitproxy84/player.py | blue | draw 0:0 | draw 0:0 | experiments\20261129_230821_cr84recovery_baseline_holdout\001_baitproxy84_blue/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\001_baitproxy84_blue/result.json:1 |
| benchmarks/cr77_entry54/player.py | red | win 2:0 | win 2:0 | experiments\20261129_230821_cr84recovery_baseline_holdout\002_cr77_entry54_red/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\002_cr77_entry54_red/result.json:1 |
| benchmarks/cr77_entry54/player.py | blue | win 0:2 | win 0:2 | experiments\20261129_230821_cr84recovery_baseline_holdout\003_cr77_entry54_blue/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\003_cr77_entry54_blue/result.json:1 |
| experiments/reply88/long67support55/player.py | red | draw 2:2 | draw 2:2 | experiments\20261129_230821_cr84recovery_baseline_holdout\004_long67support55_red/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\004_long67support55_red/result.json:1 |
| experiments/reply88/long67support55/player.py | blue | draw 2:2 | draw 2:2 | experiments\20261129_230821_cr84recovery_baseline_holdout\005_long67support55_blue/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\005_long67support55_blue/result.json:1 |
| releases/SkateGuard_v3_2_0/player.py | red | win 2:0 | win 2:0 | experiments\20261129_230821_cr84recovery_baseline_holdout\006_SkateGuard_v3_2_0_red/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\006_SkateGuard_v3_2_0_red/result.json:1 |
| releases/SkateGuard_v3_2_0/player.py | blue | win 0:2 | win 0:2 | experiments\20261129_230821_cr84recovery_baseline_holdout\007_SkateGuard_v3_2_0_blue/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\007_SkateGuard_v3_2_0_blue/result.json:1 |
| releases/SkateGuard_v3_15_0/player.py | red | draw 1:1 | draw 2:2 | experiments\20261129_230821_cr84recovery_baseline_holdout\008_SkateGuard_v3_15_0_red/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\008_SkateGuard_v3_15_0_red/result.json:1 |
| releases/SkateGuard_v3_15_0/player.py | blue | loss 2:1 | draw 2:2 | experiments\20261129_230821_cr84recovery_baseline_holdout\009_SkateGuard_v3_15_0_blue/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\009_SkateGuard_v3_15_0_blue/result.json:1 |
| grind | red | win 1:0 | draw 0:0 | experiments\20261129_230821_cr84recovery_baseline_holdout\010_grind_red/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\010_grind_red/result.json:1 |
| grind | blue | win 0:1 | draw 0:0 | experiments\20261129_230821_cr84recovery_baseline_holdout\011_grind_blue/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\011_grind_blue/result.json:1 |
| wall | red | win 2:0 | win 2:0 | experiments\20261129_230821_cr84recovery_baseline_holdout\012_wall_bt_red/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\012_wall_bt_red/result.json:1 |
| wall | blue | win 0:2 | win 0:2 | experiments\20261129_230821_cr84recovery_baseline_holdout\013_wall_bt_blue/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\013_wall_bt_blue/result.json:1 |
| demo | red | win 2:0 | win 1:0 | experiments\20261129_230821_cr84recovery_baseline_holdout\014_bt_demo_red/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\014_bt_demo_red/result.json:1 |
| demo | blue | win 0:2 | win 0:2 | experiments\20261129_230821_cr84recovery_baseline_holdout\015_bt_demo_blue/result.json:1 | experiments\20261129_230832_cr84recovery_opening0_holdout\015_bt_demo_blue/result.json:1 |

## 行为与变化场次证据

- ('benchmarks/cr77_guardian/player.py', 'blue', 0)：draw→win。
  - 原版 `experiments\20261129_230352_cr84recovery_baseline_screen\005_cr77_guardian_blue\blue.jsonl:4`，帧秒 4.0；官方弹药事件 `experiments\20261129_230352_cr84recovery_baseline_screen\005_cr77_guardian_blue/missile_outcomes.json`。
  - 候选 `experiments\20261129_230412_cr84recovery_opening0_screen\005_cr77_guardian_blue\blue.jsonl:161`，帧秒 161.0；官方弹药事件 `experiments\20261129_230412_cr84recovery_opening0_screen\005_cr77_guardian_blue/missile_outcomes.json`。
- ('experiments/cr83/offset66proxy/player.py', 'red', 0)：loss→draw。
  - 原版 `experiments\20261129_230352_cr84recovery_baseline_screen\006_offset66proxy_red\red.jsonl:4`，帧秒 4.0；官方弹药事件 `experiments\20261129_230352_cr84recovery_baseline_screen\006_offset66proxy_red/missile_outcomes.json`。
  - 候选 `experiments\20261129_230412_cr84recovery_opening0_screen\006_offset66proxy_red\red.jsonl:190`，帧秒 190.0；官方弹药事件 `experiments\20261129_230412_cr84recovery_opening0_screen\006_offset66proxy_red/missile_outcomes.json`。
- ('experiments/cr83/offset66proxy/player.py', 'blue', 0)：draw→win。
  - 原版 `experiments\20261129_230352_cr84recovery_baseline_screen\007_offset66proxy_blue\blue.jsonl:4`，帧秒 4.0；官方弹药事件 `experiments\20261129_230352_cr84recovery_baseline_screen\007_offset66proxy_blue/missile_outcomes.json`。
  - 候选 `experiments\20261129_230412_cr84recovery_opening0_screen\007_offset66proxy_blue\blue.jsonl:190`，帧秒 190.0；官方弹药事件 `experiments\20261129_230412_cr84recovery_opening0_screen\007_offset66proxy_blue/missile_outcomes.json`。
- ('releases/SkateGuard_v3_15_0/player.py', 'blue', 0)：loss→draw。
  - 原版 `experiments\20261129_230821_cr84recovery_baseline_holdout\009_SkateGuard_v3_15_0_blue\blue.jsonl:4`，帧秒 4.0；官方弹药事件 `experiments\20261129_230821_cr84recovery_baseline_holdout\009_SkateGuard_v3_15_0_blue/missile_outcomes.json`。
  - 候选 `experiments\20261129_230832_cr84recovery_opening0_holdout\009_SkateGuard_v3_15_0_blue\blue.jsonl:188`，帧秒 188.0；官方弹药事件 `experiments\20261129_230832_cr84recovery_opening0_holdout\009_SkateGuard_v3_15_0_blue/missile_outcomes.json`。
- ('grind', 'red', 0)：win→draw。
  - 原版 `experiments\20261129_230821_cr84recovery_baseline_holdout\010_grind_red\red.jsonl:4`，帧秒 4.0；官方弹药事件 `experiments\20261129_230821_cr84recovery_baseline_holdout\010_grind_red/missile_outcomes.json`。
  - 候选 `experiments\20261129_230832_cr84recovery_opening0_holdout\010_grind_red\red.jsonl:158`，帧秒 158.0；官方弹药事件 `experiments\20261129_230832_cr84recovery_opening0_holdout\010_grind_red/missile_outcomes.json`。
- ('grind', 'blue', 0)：win→draw。
  - 原版 `experiments\20261129_230821_cr84recovery_baseline_holdout\011_grind_blue\blue.jsonl:4`，帧秒 4.0；官方弹药事件 `experiments\20261129_230821_cr84recovery_baseline_holdout\011_grind_blue/missile_outcomes.json`。
  - 候选 `experiments\20261129_230832_cr84recovery_opening0_holdout\011_grind_blue\blue.jsonl:158`，帧秒 158.0；官方弹药事件 `experiments\20261129_230832_cr84recovery_opening0_holdout\011_grind_blue/missile_outcomes.json`。

## 验证与限制

命令：`python scripts/test_cr84_recovery.py`；`python scripts/report_cr84_recovery.py`。
测试只证明指定本地条件表现，不证明击败真实 v6 或重回榜首。种子未受控，合成对手不是排行榜真实源码。
源码版本唯一命名空间，实测使用冻结快照；历史版本和 ZIP 不覆盖。

固定双方每局均为1500分的计分代理合计：原版 224.0，候选 248.0。这不是实际平台 ELO 增量，不做连续积分累加预测。
完整24局：两场平转胜、两场负转平；Grind 红蓝两场胜转平。总胜局相同，败局减少两场，所有退步均保留。

## 发布候选

`dist\CR8.4_recovery_candidate.zip`，40859 字节，SHA256 `30174e1419b9635a9cf0bbb80939aacde6a1a0820320c15c42a99ba75de91436`。
63 项检查通过；实测冻结源码与发布源码逐文件核验，ZIP CRC、源码字节和历史包哈希通过。未上传平台。
