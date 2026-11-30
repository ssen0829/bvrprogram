# 3.22 敌方发射后延迟反击实验

以3.19为父版；不继承3.20提前首射。当前局新鲜本机雷达与新敌导弹共同确认发射距离后，
至少等待35秒，再允许该目标迎头后续射程48→54km。35秒沿用现有支援窗口；并不声称敌方一定支援35秒。
首射58km、冷目标30km、已识别规避目标44km、来弹防御及原有发射确认规则保留。
所有档案reset清空；不根据名称、对手ID或阵营切换策略。

条件数：42。原版：{'counts': {'win': 15, 'draw': 23, 'loss': 4, 'error': 0}, 'side_counts': {'red': {'draw': 10, 'win': 8, 'loss': 3}, 'blue': {'win': 7, 'draw': 13, 'loss': 1}}, 'two_zero': 6}。
候选：{'counts': {'win': 16, 'draw': 22, 'loss': 4, 'error': 0}, 'side_counts': {'red': {'draw': 9, 'win': 9, 'loss': 3}, 'blue': {'win': 7, 'draw': 13, 'loss': 1}}, 'two_zero': 6}。
变化：{'unchanged': 41, 'improved': 1}。本地发布筛选通过：True。

重复检查：{'before': {'counts': {'win': 2, 'draw': 6, 'loss': 0, 'error': 0}, 'side_counts': {'red': {'draw': 4}, 'blue': {'win': 2, 'draw': 2}}, 'two_zero': 0}, 'after': {'counts': {'win': 4, 'draw': 4, 'loss': 0, 'error': 0}, 'side_counts': {'red': {'draw': 2, 'win': 2}, 'blue': {'win': 2, 'draw': 2}}, 'two_zero': 0}, 'transitions': {'unchanged': 6, 'improved': 2}}。
开发条件与重复检查合计的不同轨迹对数：39；相同轨迹的重复运行不作为独立胜率样本。

新样本包括高/低高度策略、近距逃逸、射后规避，以及冻结历史版本。这些均为本地开发对手，不能代表排行榜真实源码。
未控制随机种子，平台前瞻保留组未打开，未测新版本平台ELO。

|对手|阵营|原版（我方:对手）|候选（我方:对手）|变化|
|---|---|---|---|---|
|experiments/cr87review/hold48proxy87/player.py|red|draw 0:0|draw 1:1|unchanged|
|experiments/cr87review/hold48proxy87/player.py|blue|win 1:0|win 1:0|unchanged|
|benchmarks/cr77_guardian/player.py|red|win 2:1|win 2:1|unchanged|
|benchmarks/cr77_guardian/player.py|blue|win 2:0|win 2:0|unchanged|
|experiments/cr83/offset66proxy/player.py|red|draw 2:2|draw 2:2|unchanged|
|experiments/cr83/offset66proxy/player.py|blue|win 2:1|win 2:1|unchanged|
|releases/SkateGuard_v3_9_1/player.py|red|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_9_1/player.py|blue|draw 0:0|draw 0:0|unchanged|
|grind|red|draw 0:0|draw 0:0|unchanged|
|grind|blue|draw 0:0|draw 0:0|unchanged|
|experiments/cr84/baitproxy84/player.py|red|win 1:0|win 1:0|unchanged|
|experiments/cr84/baitproxy84/player.py|blue|draw 0:0|draw 0:0|unchanged|
|benchmarks/cr77_entry54/player.py|red|win 2:1|win 2:1|unchanged|
|benchmarks/cr77_entry54/player.py|blue|win 2:1|win 2:1|unchanged|
|experiments/reply88/long67support55/player.py|red|draw 2:2|win 2:1|improved|
|experiments/reply88/long67support55/player.py|blue|draw 1:1|draw 1:1|unchanged|
|releases/SkateGuard_v3_2_0/player.py|red|win 2:0|win 2:0|unchanged|
|releases/SkateGuard_v3_2_0/player.py|blue|win 2:0|win 2:0|unchanged|
|wall|red|win 2:0|win 2:0|unchanged|
|wall|blue|win 2:0|win 2:0|unchanged|
|demo|red|win 1:0|win 1:0|unchanged|
|demo|blue|win 2:0|win 2:0|unchanged|
|releases/SkateGuard_v3_6_0/player.py|red|draw 1:1|draw 1:1|unchanged|
|releases/SkateGuard_v3_6_0/player.py|blue|draw 1:1|draw 1:1|unchanged|
|releases/SkateGuard_v3_11_0/player.py|red|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_11_0/player.py|blue|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_13_0/player.py|red|loss 1:2|loss 1:2|unchanged|
|releases/SkateGuard_v3_13_0/player.py|blue|draw 1:1|draw 1:1|unchanged|
|releases/SkateGuard_v3_15_0/player.py|red|draw 2:2|draw 2:2|unchanged|
|releases/SkateGuard_v3_15_0/player.py|blue|draw 2:2|draw 2:2|unchanged|
|experiments/cr83/high83/player.py|red|draw 0:0|draw 0:0|unchanged|
|experiments/cr83/high83/player.py|blue|draw 0:0|draw 0:0|unchanged|
|experiments/cr83/low83/player.py|red|win 1:0|win 1:0|unchanged|
|experiments/cr83/low83/player.py|blue|draw 0:0|draw 0:0|unchanged|
|experiments/cr84/closeescape84/player.py|red|loss 0:2|loss 0:2|unchanged|
|experiments/cr84/closeescape84/player.py|blue|draw 1:1|draw 1:1|unchanged|
|experiments/cr84/shootskate84/player.py|red|loss 0:2|loss 0:2|unchanged|
|experiments/cr84/shootskate84/player.py|blue|loss 0:2|loss 0:2|unchanged|
|releases/SkateGuard_v3_18_0/player.py|red|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_18_0/player.py|blue|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_20_0/player.py|red|win 1:0|win 1:0|unchanged|
|releases/SkateGuard_v3_20_0/player.py|blue|draw 0:0|draw 0:0|unchanged|

## 决策分歧证据

- experiments/cr87review/hold48proxy87/player.py /red，unchanged；首次动作分歧 356.0s，原版 `experiments\20261130_014025_reply321_baseline_screen\000_hold48proxy87_red\red.jsonl:356`，候选 `experiments\20261130_021348_commit322_delayed_screen\000_hold48proxy87_red\red.jsonl:356`。
  - 178.0s {'t': 178.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_2', 'elapsed': 20.0, 'from_aspect': 0.38498578802455086, 'to_aspect': 119.19102440347513}，`experiments\20261130_021348_commit322_delayed_screen\000_hold48proxy87_red\red.jsonl:178`。
  - 201.0s {'t': 201.0, 'event': 'reply_profile', 'target': 'blue_1', 'range_m': 47236.18619363345, 'missile': 'blue_1_fox3_1'}，`experiments\20261130_021348_commit322_delayed_screen\000_hold48proxy87_red\red.jsonl:201`。
  - 291.0s {'t': 291.0, 'event': 'reply_profile', 'target': 'blue_2', 'range_m': 46830.08079102678, 'missile': 'blue_2_fox3_1'}，`experiments\20261130_021348_commit322_delayed_screen\000_hold48proxy87_red\red.jsonl:291`。
- experiments/cr83/offset66proxy/player.py /red，unchanged；首次动作分歧 308.0s，原版 `experiments\20261130_014025_reply321_baseline_screen\004_offset66proxy_red\red.jsonl:308`，候选 `experiments\20261130_021348_commit322_delayed_screen\004_offset66proxy_red\red.jsonl:308`。
  - 155.0s {'t': 155.0, 'event': 'reply_profile', 'target': 'blue_2', 'range_m': 62959.7608797801, 'missile': 'blue_2_fox3_1'}，`experiments\20261130_021348_commit322_delayed_screen\004_offset66proxy_red\red.jsonl:155`。
  - 207.0s {'t': 207.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_2', 'elapsed': 17.0, 'from_aspect': 29.101596253038565, 'to_aspect': 110.18121495704074}，`experiments\20261130_021348_commit322_delayed_screen\004_offset66proxy_red\red.jsonl:207`。
  - 273.0s {'t': 273.0, 'event': 'reply_profile', 'target': 'blue_1', 'range_m': 63710.35451409045, 'missile': 'blue_1_fox3_1'}，`experiments\20261130_021348_commit322_delayed_screen\004_offset66proxy_red\red.jsonl:273`。
  - 324.0s {'t': 324.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 16.0, 'from_aspect': 53.074085683473356, 'to_aspect': 114.263224550926}，`experiments\20261130_021348_commit322_delayed_screen\004_offset66proxy_red\red.jsonl:324`。
- experiments/reply88/long67support55/player.py /red，improved；首次动作分歧 300.0s，原版 `experiments\20261130_014329_reply321_baseline_hold\006_long67support55_red\red.jsonl:300`，候选 `experiments\20261130_021405_commit322_delayed_extended\006_long67support55_red\red.jsonl:300`。
  - 147.0s {'t': 147.0, 'event': 'reply_profile', 'target': 'blue_2', 'range_m': 65274.42149928587, 'missile': 'blue_2_fox3_1'}，`experiments\20261130_021405_commit322_delayed_extended\006_long67support55_red\red.jsonl:147`。
  - 204.0s {'t': 204.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_2', 'elapsed': 16.0, 'from_aspect': 30.161865336117103, 'to_aspect': 114.95796533673666}，`experiments\20261130_021405_commit322_delayed_extended\006_long67support55_red\red.jsonl:204`。
  - 264.0s {'t': 264.0, 'event': 'reply_profile', 'target': 'blue_1', 'range_m': 65760.52179374668, 'missile': 'blue_1_fox3_1'}，`experiments\20261130_021405_commit322_delayed_extended\006_long67support55_red\red.jsonl:264`。
  - 313.0s {'t': 313.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 13.0, 'from_aspect': 55.220474998885436, 'to_aspect': 112.44864408668087}，`experiments\20261130_021405_commit322_delayed_extended\006_long67support55_red\red.jsonl:313`。
- releases/SkateGuard_v3_13_0/player.py /blue，unchanged；首次动作分歧 441.0s，原版 `experiments\20261130_014329_reply321_baseline_hold\019_SkateGuard_v3_13_0_blue\blue.jsonl:441`，候选 `experiments\20261130_021405_commit322_delayed_extended\019_SkateGuard_v3_13_0_blue\blue.jsonl:441`。
  - 263.0s {'t': 263.0, 'event': 'reply_profile', 'target': 'red_1', 'range_m': 50784.576716887794, 'missile': 'red_1_fox3_2'}，`experiments\20261130_021405_commit322_delayed_extended\019_SkateGuard_v3_13_0_blue\blue.jsonl:263`。
- releases/SkateGuard_v3_15_0/player.py /blue，unchanged；首次动作分歧 566.0s，原版 `experiments\20261130_014329_reply321_baseline_hold\021_SkateGuard_v3_15_0_blue\blue.jsonl:566`，候选 `experiments\20261130_021405_commit322_delayed_extended\021_SkateGuard_v3_15_0_blue\blue.jsonl:566`。
  - 218.0s {'t': 218.0, 'event': 'reply_profile', 'target': 'red_1', 'range_m': 60055.9110681284, 'missile': 'red_1_fox3_1'}，`experiments\20261130_021405_commit322_delayed_extended\021_SkateGuard_v3_15_0_blue\blue.jsonl:218`。
  - 293.0s {'t': 293.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_1', 'elapsed': 17.0, 'from_aspect': 32.19814442220641, 'to_aspect': 115.68285575729526}，`experiments\20261130_021405_commit322_delayed_extended\021_SkateGuard_v3_15_0_blue\blue.jsonl:293`。
  - 345.0s {'t': 345.0, 'event': 'reply_profile', 'target': 'red_2', 'range_m': 50972.09650331377, 'missile': 'red_2_fox3_2'}，`experiments\20261130_021405_commit322_delayed_extended\021_SkateGuard_v3_15_0_blue\blue.jsonl:345`。

## 复现

`python scripts/build_commit322.py`（仅在目标目录不存在时运行）；`python scripts/test_commit322.py`；
`python scripts/report_commit322.py`。逐局evaluate命令、源码指纹和源代码快照保存在实验manifest.json及agent_source中。
完整逐局结果和所有动作差异见validation/commit322_comparison.json。

## ??????

- ??????`dist/CR8.1_REVENGE_delayed_candidate.zip`???3.22.0?42416???
- SHA256?`8f149103700a54ccce20a96631bb054dfac7f7d60384ca3fe70f6259c9886aad`?
- 62???????????35??????????????????range?????????????????????
- ?????4????????Python????????ZIP??????ZIP???????validation/commit322_release_audit.json?
- 42??????8??????50??????39???????????????????????
- ??????incoming/recent_platform_20261130_021529???37????????????HTTP403?3.20????38?????16?14?8??3.19?22?10?6??????????????????
- 3.22???evaluation/candidates/3.22.json???????????ID???????????????

???????`python scripts/release_commit322.py`??????????????????????????????????venv??scripts/test_commit322.py?????????BVR_TEST_AGENT?BVR_RESPONSE_AGENT?BVR_RECOVERY_AGENT?BVR_TERMINAL_AGENT??releases/SkateGuard_v3_22_0/player.py????????????
