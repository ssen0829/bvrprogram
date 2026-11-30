# CR8.8 本地逐条件比较

全部已完成测试保留；比分为红:蓝，胜平负按被测 Agent 阵营计算。种子未受控。

| 分支 | 条件数 | 胜 | 平 | 负 | 错误 | 变化 |
|---|---:|---:|---:|---:|---:|---|
| baseline28 | 28 | 11 | 17 | 0 | 0 | {} |
| sustain48 | 8 | 1 | 6 | 1 | 0 | {'regressed': 2, 'unchanged': 6} |
| steady48 | 8 | 0 | 7 | 1 | 0 | {'unchanged': 6, 'regressed': 2} |
| close_skate | 8 | 1 | 6 | 1 | 0 | {'regressed': 2, 'unchanged': 6} |
| reference314 | 8 | 1 | 6 | 1 | 0 | {'unchanged': 4, 'regressed': 3, 'improved': 1} |
| single_cover | 8 | 2 | 5 | 1 | 0 | {'unchanged': 5, 'regressed': 2, 'improved': 1} |
| defense48 | 24 | 13 | 8 | 3 | 0 | {'unchanged': 16, 'improved': 4, 'regressed': 4} |
| defense54 | 24 | 9 | 13 | 2 | 0 | {'unchanged': 21, 'regressed': 3} |
| follow62 | 24 | 12 | 12 | 0 | 0 | {'improved': 4, 'unchanged': 17, 'regressed': 3} |
| selected28 | 28 | 12 | 16 | 0 | 0 | {'improved': 4, 'unchanged': 21, 'regressed': 3} |

## 最终分支逐局

| 对手 | 阵营 | 原版 | 候选 | 变化 | 原版证据 | 候选证据 |
|---|---|---|---|---|---|---|
| experiments/cr87review/hold48proxy87/player.py | red | draw 2:2 | win 2:1 | improved | experiments\20261129_200636_cr87_discipline_baseline\000_hold48proxy87_red/result.json:1 | experiments\20261129_202442_cr88_follow62_screen\000_hold48proxy87_red/result.json:1 |
| experiments/cr87review/hold48proxy87/player.py | blue | draw 1:1 | draw 2:2 | unchanged | experiments\20261129_200636_cr87_discipline_baseline\001_hold48proxy87_blue/result.json:1 | experiments\20261129_202442_cr88_follow62_screen\001_hold48proxy87_blue/result.json:1 |
| releases/SkateGuard_v3_6_0/player.py | red | draw 2:2 | draw 2:2 | unchanged | experiments\20261129_200636_cr87_discipline_baseline\002_SkateGuard_v3_6_0_red/result.json:1 | experiments\20261129_202442_cr88_follow62_screen\002_SkateGuard_v3_6_0_red/result.json:1 |
| releases/SkateGuard_v3_6_0/player.py | blue | draw 2:2 | draw 2:2 | unchanged | experiments\20261129_200636_cr87_discipline_baseline\003_SkateGuard_v3_6_0_blue/result.json:1 | experiments\20261129_202442_cr88_follow62_screen\003_SkateGuard_v3_6_0_blue/result.json:1 |
| releases/SkateGuard_v3_9_1/player.py | red | win 2:1 | draw 2:2 | regressed | experiments\20261129_200636_cr87_discipline_baseline\004_SkateGuard_v3_9_1_red/result.json:1 | experiments\20261129_202442_cr88_follow62_screen\004_SkateGuard_v3_9_1_red/result.json:1 |
| releases/SkateGuard_v3_9_1/player.py | blue | draw 1:1 | draw 2:2 | unchanged | experiments\20261129_200636_cr87_discipline_baseline\005_SkateGuard_v3_9_1_blue/result.json:1 | experiments\20261129_202442_cr88_follow62_screen\005_SkateGuard_v3_9_1_blue/result.json:1 |
| benchmarks/cr77_guardian/player.py | red | draw 2:2 | win 2:1 | improved | experiments\20261129_200636_cr87_discipline_baseline\006_cr77_guardian_red/result.json:1 | experiments\20261129_202442_cr88_follow62_screen\006_cr77_guardian_red/result.json:1 |
| benchmarks/cr77_guardian/player.py | blue | win 1:2 | draw 2:2 | regressed | experiments\20261129_200636_cr87_discipline_baseline\007_cr77_guardian_blue/result.json:1 | experiments\20261129_202442_cr88_follow62_screen\007_cr77_guardian_blue/result.json:1 |
| experiments/cr84/baitproxy84/player.py | red | win 1:0 | win 1:0 | unchanged | experiments\20261129_202005_cr88_baseline_holdout\000_baitproxy84_red/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\000_baitproxy84_red/result.json:1 |
| experiments/cr84/baitproxy84/player.py | blue | draw 2:2 | draw 1:1 | unchanged | experiments\20261129_202005_cr88_baseline_holdout\001_baitproxy84_blue/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\001_baitproxy84_blue/result.json:1 |
| benchmarks/cr77_entry54/player.py | red | win 2:0 | win 2:0 | unchanged | experiments\20261129_202005_cr88_baseline_holdout\002_cr77_entry54_red/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\002_cr77_entry54_red/result.json:1 |
| benchmarks/cr77_entry54/player.py | blue | draw 2:2 | win 1:2 | improved | experiments\20261129_202005_cr88_baseline_holdout\003_cr77_entry54_blue/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\003_cr77_entry54_blue/result.json:1 |
| experiments/cr83/offset66proxy/player.py | red | draw 2:2 | draw 2:2 | unchanged | experiments\20261129_202005_cr88_baseline_holdout\004_offset66proxy_red/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\004_offset66proxy_red/result.json:1 |
| experiments/cr83/offset66proxy/player.py | blue | draw 2:2 | draw 2:2 | unchanged | experiments\20261129_202005_cr88_baseline_holdout\005_offset66proxy_blue/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\005_offset66proxy_blue/result.json:1 |
| experiments/reply88/long67support55/player.py | red | draw 2:2 | draw 2:2 | unchanged | experiments\20261129_202005_cr88_baseline_holdout\006_long67support55_red/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\006_long67support55_red/result.json:1 |
| experiments/reply88/long67support55/player.py | blue | draw 2:2 | draw 2:2 | unchanged | experiments\20261129_202005_cr88_baseline_holdout\007_long67support55_blue/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\007_long67support55_blue/result.json:1 |
| releases/SkateGuard_v3_2_0/player.py | red | win 2:1 | draw 2:2 | regressed | experiments\20261129_202005_cr88_baseline_holdout\008_SkateGuard_v3_2_0_red/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\008_SkateGuard_v3_2_0_red/result.json:1 |
| releases/SkateGuard_v3_2_0/player.py | blue | draw 2:2 | win 1:2 | improved | experiments\20261129_202005_cr88_baseline_holdout\009_SkateGuard_v3_2_0_blue/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\009_SkateGuard_v3_2_0_blue/result.json:1 |
| grind | red | win 1:0 | win 1:0 | unchanged | experiments\20261129_202005_cr88_baseline_holdout\010_grind_red/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\010_grind_red/result.json:1 |
| grind | blue | win 0:1 | win 0:1 | unchanged | experiments\20261129_202005_cr88_baseline_holdout\011_grind_blue/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\011_grind_blue/result.json:1 |
| wall | red | win 2:0 | win 2:0 | unchanged | experiments\20261129_202005_cr88_baseline_holdout\012_wall_bt_red/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\012_wall_bt_red/result.json:1 |
| wall | blue | win 0:2 | win 0:2 | unchanged | experiments\20261129_202005_cr88_baseline_holdout\013_wall_bt_blue/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\013_wall_bt_blue/result.json:1 |
| demo | red | win 2:0 | win 2:0 | unchanged | experiments\20261129_202005_cr88_baseline_holdout\014_bt_demo_red/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\014_bt_demo_red/result.json:1 |
| demo | blue | win 0:2 | win 0:2 | unchanged | experiments\20261129_202005_cr88_baseline_holdout\015_bt_demo_blue/result.json:1 | experiments\20261129_202530_cr88_follow62_holdout\015_bt_demo_blue/result.json:1 |
| releases/SkateGuard_v3_13_0/player.py | red | draw 2:2 | draw 2:2 | unchanged | experiments\20261129_202804_cr88_baseline_additional\000_SkateGuard_v3_13_0_red/result.json:1 | experiments\20261129_202804_cr88_follow62_additional\000_SkateGuard_v3_13_0_red/result.json:1 |
| releases/SkateGuard_v3_13_0/player.py | blue | draw 2:2 | draw 2:2 | unchanged | experiments\20261129_202804_cr88_baseline_additional\001_SkateGuard_v3_13_0_blue/result.json:1 | experiments\20261129_202804_cr88_follow62_additional\001_SkateGuard_v3_13_0_blue/result.json:1 |
| releases/SkateGuard_v3_11_0/player.py | red | draw 2:2 | draw 2:2 | unchanged | experiments\20261129_202804_cr88_baseline_additional\002_SkateGuard_v3_11_0_red/result.json:1 | experiments\20261129_202804_cr88_follow62_additional\002_SkateGuard_v3_11_0_red/result.json:1 |
| releases/SkateGuard_v3_11_0/player.py | blue | draw 2:2 | draw 2:2 | unchanged | experiments\20261129_202804_cr88_baseline_additional\003_SkateGuard_v3_11_0_blue/result.json:1 | experiments\20261129_202804_cr88_follow62_additional\003_SkateGuard_v3_11_0_blue/result.json:1 |
