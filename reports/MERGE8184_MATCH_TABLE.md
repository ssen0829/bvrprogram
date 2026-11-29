# CR8.1 / CR8.4 合并候选逐局对照

完整结论与限制见 MERGE8184_RELEASE_REVIEW.md；此表由实际 matches.json 生成。
只比较双方均完成、对手源码指纹与阵营一致的 15 个条件。种子未受控。

| 对手 | 阵营 | 原版 8.4 | 合并版 | 变化 | 原版记录 | 候选记录 |
|---|---|---|---|---|---|---|
| releases/SkateGuard_v3_6_0/player.py | red | draw (2:2) | draw (2:2) | unchanged | experiments\20261129_190349_merge8184_reference84\000_SkateGuard_v3_6_0_red/result.json:1 | experiments\20261129_190018_merge8184_nearest8184\000_SkateGuard_v3_6_0_red/result.json:1 |
| releases/SkateGuard_v3_6_0/player.py | blue | draw (2:2) | draw (2:2) | unchanged | experiments\20261129_190349_merge8184_reference84\001_SkateGuard_v3_6_0_blue/result.json:1 | experiments\20261129_190018_merge8184_nearest8184\001_SkateGuard_v3_6_0_blue/result.json:1 |
| releases/SkateGuard_v3_9_1/player.py | red | draw (0:0) | win (2:1) | improved | experiments\20261129_190349_merge8184_reference84\002_SkateGuard_v3_9_1_red/result.json:1 | experiments\20261129_190018_merge8184_nearest8184\002_SkateGuard_v3_9_1_red/result.json:1 |
| releases/SkateGuard_v3_9_1/player.py | blue | draw (0:0) | draw (1:1) | unchanged | experiments\20261129_190349_merge8184_reference84\003_SkateGuard_v3_9_1_blue/result.json:1 | experiments\20261129_190018_merge8184_nearest8184\003_SkateGuard_v3_9_1_blue/result.json:1 |
| releases/SkateGuard_v3_13_0/player.py | red | loss (1:2) | draw (2:2) | improved | experiments\20261129_190349_merge8184_reference84\004_SkateGuard_v3_13_0_red/result.json:1 | experiments\20261129_190018_merge8184_nearest8184\004_SkateGuard_v3_13_0_red/result.json:1 |
| releases/SkateGuard_v3_13_0/player.py | blue | draw (2:2) | draw (2:2) | unchanged | experiments\20261129_190349_merge8184_reference84\005_SkateGuard_v3_13_0_blue/result.json:1 | experiments\20261129_190018_merge8184_nearest8184\005_SkateGuard_v3_13_0_blue/result.json:1 |
| experiments/cr83/offset66proxy/player.py | red | loss (1:2) | draw (2:2) | improved | experiments\20261129_190349_merge8184_reference84\006_offset66proxy_red/result.json:1 | experiments\20261129_190018_merge8184_nearest8184\006_offset66proxy_red/result.json:1 |
| experiments/cr83/offset66proxy/player.py | blue | draw (2:2) | draw (2:2) | unchanged | experiments\20261129_190349_merge8184_reference84\007_offset66proxy_blue/result.json:1 | experiments\20261129_190018_merge8184_nearest8184\007_offset66proxy_blue/result.json:1 |
| experiments/cr84/baitproxy84/player.py | red | win (1:0) | win (1:0) | unchanged | experiments\20261129_190349_merge8184_reference84\008_baitproxy84_red/result.json:1 | experiments\20261129_190349_merge8184_nearest_holdout\000_baitproxy84_red/result.json:1 |
| experiments/cr84/baitproxy84/player.py | blue | draw (0:0) | draw (2:2) | unchanged | experiments\20261129_190349_merge8184_reference84\009_baitproxy84_blue/result.json:1 | experiments\20261129_190349_merge8184_nearest_holdout\001_baitproxy84_blue/result.json:1 |
| benchmarks/cr77_guardian/player.py | red | draw (2:2) | draw (2:2) | unchanged | experiments\20261129_190349_merge8184_reference84\010_cr77_guardian_red/result.json:1 | experiments\20261129_190349_merge8184_nearest_holdout\002_cr77_guardian_red/result.json:1 |
| benchmarks/cr77_guardian/player.py | blue | draw (2:2) | win (2:1) | improved | experiments\20261129_190349_merge8184_reference84\011_cr77_guardian_blue/result.json:1 | experiments\20261129_190349_merge8184_nearest_holdout\003_cr77_guardian_blue/result.json:1 |
| grind | red | win (1:0) | win (1:0) | unchanged | experiments\20261129_190349_merge8184_reference84\012_grind_red/result.json:1 | experiments\20261129_190349_merge8184_nearest_holdout\004_grind_red/result.json:1 |
| grind | blue | win (1:0) | win (1:0) | unchanged | experiments\20261129_190349_merge8184_reference84\013_grind_blue/result.json:1 | experiments\20261129_190349_merge8184_nearest_holdout\005_grind_blue/result.json:1 |
| benchmarks/cr77_entry54/player.py | red | win (2:0) | win (2:0) | unchanged | experiments\20261129_190349_merge8184_reference84\014_cr77_entry54_red/result.json:1 | experiments\20261129_190349_merge8184_nearest_holdout\006_cr77_entry54_red/result.json:1 |

## 原版未完成条件

- benchmarks/cr77_entry54/player.py / blue：error；experiments\20261129_190349_merge8184_reference84\015_cr77_entry54_blue/console.log。
- wall / red：error；experiments\20261129_190349_merge8184_reference84\016_wall_bt_red/console.log。
- wall / blue：error；experiments\20261129_190349_merge8184_reference84\017_wall_bt_blue/console.log。
- demo / red：error；experiments\20261129_190349_merge8184_reference84\018_bt_demo_red/console.log。
- demo / blue：error；experiments\20261129_190349_merge8184_reference84\019_bt_demo_blue/console.log。
- experiments/reply88/long67support55/player.py / red：error；experiments\20261129_190349_merge8184_reference84\020_long67support55_red/console.log。
- experiments/reply88/long67support55/player.py / blue：error；experiments\20261129_190349_merge8184_reference84\021_long67support55_blue/console.log。
- releases/SkateGuard_v3_2_0/player.py / red：error；experiments\20261129_190349_merge8184_reference84\022_SkateGuard_v3_2_0_red/console.log。
- releases/SkateGuard_v3_2_0/player.py / blue：error；experiments\20261129_190349_merge8184_reference84\023_SkateGuard_v3_2_0_blue/console.log。
