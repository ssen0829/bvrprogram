# 3.20退步后：观察敌方发射再调整的开发实验

??????????????????range?30???13?16?1??15?14?1????1??????????2:0??6??frontal???30???????????nearest?both??8????1??support?8?????????????????????3.20????????????????3.19????

3.20已确认上传CR8.8/255，开发组32个同条件14胜12平6负，3.19为19胜9平4负。退步不是缺失回放造成，全部32对回放已校验。

## 证据与假设

六个退步条件均可见首次发射由3.19的162s/约55km，提前到3.20的156s/约59km。这是已确认轨迹差异，不等于单独证明败因。
对应对局：v9.97蓝11758→12232、红11996→12229；airprofly-v3.36蓝11863→12243、红11768→12244；第一组-ver5.0.22红11930→12221；airprofly-v3.38红12156→12217。
原始发射帧在incoming各match目录replay.acmi；平台身份、分数和回放哈希见evaluation/reports/3.20.json的development.pairs。
待验证假设：开局几何不足以判断战术，应保留3.19开局，只在实时本机雷达和年龄≤3s的新敌导弹共同确认发射距离后调整后续行为。

## 分支

- range：已确认目标曾在46–52km或60–70km发射时，对该目标后续迎头射程48→54km；学习规避的44km门限和防御门限仍优先。
- nearest：观察到上述发射特征后，目标分配改为优先几何距离。
- both：组合上述两条。所有分支从3.19复制，3.20首发规则不继承。
- 对手名字和红蓝阵营不用于策略选择；跨局清空，缺失/陈旧/仅队友雷达不分类；敌方飞机raw字段不用于推断。

|分支|条件|原版胜/平/负/错|分支胜/平/负/错|2:0原/后|变化|
|---|---:|---|---|---|---|
|range|30|{'win': 13, 'draw': 16, 'loss': 1, 'error': 0}|{'win': 15, 'draw': 14, 'loss': 1, 'error': 0}|6/6|{'unchanged': 26, 'improved': 3, 'regressed': 1}|
|nearest|8|{'win': 4, 'draw': 4, 'loss': 0, 'error': 0}|{'win': 3, 'draw': 5, 'loss': 0, 'error': 0}|1/1|{'unchanged': 7, 'regressed': 1}|
|both|8|{'win': 4, 'draw': 4, 'loss': 0, 'error': 0}|{'win': 3, 'draw': 5, 'loss': 0, 'error': 0}|1/1|{'unchanged': 7, 'regressed': 1}|
|support|8|{'win': 4, 'draw': 4, 'loss': 0, 'error': 0}|{'win': 4, 'draw': 4, 'loss': 0, 'error': 0}|1/1|{'unchanged': 8}|
|frontal|30|{'win': 13, 'draw': 16, 'loss': 1, 'error': 0}|{'win': 13, 'draw': 16, 'loss': 1, 'error': 0}|6/6|{'unchanged': 30}|

## 逐局记录

### range

|对手|阵营|原版|分支|变化|
|---|---|---|---|---|
|experiments/cr87review/hold48proxy87/player.py|red|draw 0:0|draw 1:1|unchanged|
|experiments/cr87review/hold48proxy87/player.py|blue|win 0:1|win 0:1|unchanged|
|benchmarks/cr77_guardian/player.py|red|win 2:1|win 2:1|unchanged|
|benchmarks/cr77_guardian/player.py|blue|win 0:2|win 0:2|unchanged|
|experiments/cr83/offset66proxy/player.py|red|draw 2:2|win 2:1|improved|
|experiments/cr83/offset66proxy/player.py|blue|win 1:2|draw 2:2|regressed|
|releases/SkateGuard_v3_9_1/player.py|red|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_9_1/player.py|blue|draw 0:0|draw 0:0|unchanged|
|grind|red|draw 0:0|draw 0:0|unchanged|
|grind|blue|draw 0:0|draw 0:0|unchanged|
|experiments/cr84/baitproxy84/player.py|red|win 1:0|win 1:0|unchanged|
|experiments/cr84/baitproxy84/player.py|blue|draw 0:0|draw 0:0|unchanged|
|benchmarks/cr77_entry54/player.py|red|win 2:1|win 2:1|unchanged|
|benchmarks/cr77_entry54/player.py|blue|win 1:2|win 1:2|unchanged|
|experiments/reply88/long67support55/player.py|red|draw 2:2|win 2:1|improved|
|experiments/reply88/long67support55/player.py|blue|draw 1:1|win 1:2|improved|
|releases/SkateGuard_v3_2_0/player.py|red|win 2:0|win 2:0|unchanged|
|releases/SkateGuard_v3_2_0/player.py|blue|win 0:2|win 0:2|unchanged|
|wall|red|win 2:0|win 2:0|unchanged|
|wall|blue|win 0:2|win 0:2|unchanged|
|demo|red|win 1:0|win 1:0|unchanged|
|demo|blue|win 0:2|win 0:2|unchanged|
|releases/SkateGuard_v3_6_0/player.py|red|draw 1:1|draw 1:1|unchanged|
|releases/SkateGuard_v3_6_0/player.py|blue|draw 1:1|draw 1:1|unchanged|
|releases/SkateGuard_v3_11_0/player.py|red|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_11_0/player.py|blue|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_13_0/player.py|red|loss 1:2|loss 1:2|unchanged|
|releases/SkateGuard_v3_13_0/player.py|blue|draw 1:1|draw 1:1|unchanged|
|releases/SkateGuard_v3_15_0/player.py|red|draw 2:2|draw 2:2|unchanged|
|releases/SkateGuard_v3_15_0/player.py|blue|draw 2:2|draw 2:2|unchanged|

证据引用：

- experiments/cr83/offset66proxy/player.py /red，原版 `experiments\20261130_014025_reply321_baseline_screen\004_offset66proxy_red\result.json:1`，分支 `experiments\20261130_014025_reply321_range_screen\004_offset66proxy_red\result.json:1`。
  - 帧207.0s，{'t': 207.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_2', 'elapsed': 17.0, 'from_aspect': 29.101596253038565, 'to_aspect': 110.18121495704074}；`experiments\20261130_014025_reply321_baseline_screen\004_offset66proxy_red\red.jsonl:207`。
  - 帧327.0s，{'t': 327.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 17.0, 'from_aspect': 37.98449223361126, 'to_aspect': 118.65694523344303}；`experiments\20261130_014025_reply321_baseline_screen\004_offset66proxy_red\red.jsonl:327`。
  - 帧155.0s，{'t': 155.0, 'event': 'reply_profile', 'target': 'blue_2', 'range_m': 62959.7608797801, 'missile': 'blue_2_fox3_1'}；`experiments\20261130_014025_reply321_range_screen\004_offset66proxy_red\red.jsonl:155`。
  - 帧207.0s，{'t': 207.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_2', 'elapsed': 17.0, 'from_aspect': 29.101596253038565, 'to_aspect': 110.18121495704074}；`experiments\20261130_014025_reply321_range_screen\004_offset66proxy_red\red.jsonl:207`。
  - 帧273.0s，{'t': 273.0, 'event': 'reply_profile', 'target': 'blue_1', 'range_m': 63710.35451409045, 'missile': 'blue_1_fox3_1'}；`experiments\20261130_014025_reply321_range_screen\004_offset66proxy_red\red.jsonl:273`。
  - 帧311.0s，{'t': 311.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 13.0, 'from_aspect': 54.70630686697734, 'to_aspect': 113.50803604557859}；`experiments\20261130_014025_reply321_range_screen\004_offset66proxy_red\red.jsonl:311`。
- experiments/cr83/offset66proxy/player.py /blue，原版 `experiments\20261130_014025_reply321_baseline_screen\005_offset66proxy_blue\result.json:1`，分支 `experiments\20261130_014025_reply321_range_screen\005_offset66proxy_blue\result.json:1`。
  - 帧207.0s，{'t': 207.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_2', 'elapsed': 17.0, 'from_aspect': 28.964955013568556, 'to_aspect': 110.39759436375036}；`experiments\20261130_014025_reply321_baseline_screen\005_offset66proxy_blue\blue.jsonl:207`。
  - 帧325.0s，{'t': 325.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 16.0, 'from_aspect': 52.988283885412784, 'to_aspect': 114.24386857248805}；`experiments\20261130_014025_reply321_baseline_screen\005_offset66proxy_blue\blue.jsonl:325`。
  - 帧155.0s，{'t': 155.0, 'event': 'reply_profile', 'target': 'red_2', 'range_m': 62985.90946162321, 'missile': 'red_2_fox3_1'}；`experiments\20261130_014025_reply321_range_screen\005_offset66proxy_blue\blue.jsonl:155`。
  - 帧207.0s，{'t': 207.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_2', 'elapsed': 17.0, 'from_aspect': 28.964955013568556, 'to_aspect': 110.39759436375036}；`experiments\20261130_014025_reply321_range_screen\005_offset66proxy_blue\blue.jsonl:207`。
  - 帧274.0s，{'t': 274.0, 'event': 'reply_profile', 'target': 'red_1', 'range_m': 63509.02002376704, 'missile': 'red_1_fox3_1'}；`experiments\20261130_014025_reply321_range_screen\005_offset66proxy_blue\blue.jsonl:274`。
  - 帧309.0s，{'t': 309.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 13.0, 'from_aspect': 55.2368904527315, 'to_aspect': 113.74887133434368}；`experiments\20261130_014025_reply321_range_screen\005_offset66proxy_blue\blue.jsonl:309`。
- experiments/reply88/long67support55/player.py /red，原版 `experiments\20261130_014329_reply321_baseline_hold\006_long67support55_red\result.json:1`，分支 `experiments\20261130_014319_reply321_range_hold\006_long67support55_red\result.json:1`。
  - 帧204.0s，{'t': 204.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_2', 'elapsed': 16.0, 'from_aspect': 30.161865336117103, 'to_aspect': 114.95796533673666}；`experiments\20261130_014329_reply321_baseline_hold\006_long67support55_red\red.jsonl:204`。
  - 帧326.0s，{'t': 326.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 13.0, 'from_aspect': 54.71595568117709, 'to_aspect': 112.56736690534422}；`experiments\20261130_014329_reply321_baseline_hold\006_long67support55_red\red.jsonl:326`。
  - 帧147.0s，{'t': 147.0, 'event': 'reply_profile', 'target': 'blue_2', 'range_m': 65274.42149928587, 'missile': 'blue_2_fox3_1'}；`experiments\20261130_014319_reply321_range_hold\006_long67support55_red\red.jsonl:147`。
  - 帧204.0s，{'t': 204.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_2', 'elapsed': 16.0, 'from_aspect': 30.161865336117103, 'to_aspect': 114.95796533673666}；`experiments\20261130_014319_reply321_range_hold\006_long67support55_red\red.jsonl:204`。
  - 帧264.0s，{'t': 264.0, 'event': 'reply_profile', 'target': 'blue_1', 'range_m': 65760.52179374668, 'missile': 'blue_1_fox3_1'}；`experiments\20261130_014319_reply321_range_hold\006_long67support55_red\red.jsonl:264`。
  - 帧313.0s，{'t': 313.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 13.0, 'from_aspect': 55.220474998885436, 'to_aspect': 112.44864408668087}；`experiments\20261130_014319_reply321_range_hold\006_long67support55_red\red.jsonl:313`。
- experiments/reply88/long67support55/player.py /blue，原版 `experiments\20261130_014329_reply321_baseline_hold\007_long67support55_blue\result.json:1`，分支 `experiments\20261130_014319_reply321_range_hold\007_long67support55_blue\result.json:1`。
  - 帧204.0s，{'t': 204.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_2', 'elapsed': 16.0, 'from_aspect': 29.959055654514486, 'to_aspect': 114.79761213301036}；`experiments\20261130_014329_reply321_baseline_hold\007_long67support55_blue\blue.jsonl:204`。
  - 帧313.0s，{'t': 313.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 13.0, 'from_aspect': 55.46224611770171, 'to_aspect': 113.38866821575834}；`experiments\20261130_014329_reply321_baseline_hold\007_long67support55_blue\blue.jsonl:313`。
  - 帧147.0s，{'t': 147.0, 'event': 'reply_profile', 'target': 'red_2', 'range_m': 65274.42149928587, 'missile': 'red_2_fox3_1'}；`experiments\20261130_014319_reply321_range_hold\007_long67support55_blue\blue.jsonl:147`。
  - 帧204.0s，{'t': 204.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_2', 'elapsed': 16.0, 'from_aspect': 29.959055654514486, 'to_aspect': 114.79761213301036}；`experiments\20261130_014319_reply321_range_hold\007_long67support55_blue\blue.jsonl:204`。
  - 帧265.0s，{'t': 265.0, 'event': 'reply_profile', 'target': 'red_1', 'range_m': 65690.4048470482, 'missile': 'red_1_fox3_1'}；`experiments\20261130_014319_reply321_range_hold\007_long67support55_blue\blue.jsonl:265`。
  - 帧300.0s，{'t': 300.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 13.0, 'from_aspect': 56.41116661978671, 'to_aspect': 114.7269209422924}；`experiments\20261130_014319_reply321_range_hold\007_long67support55_blue\blue.jsonl:300`。
### nearest

|对手|阵营|原版|分支|变化|
|---|---|---|---|---|
|experiments/cr87review/hold48proxy87/player.py|red|draw 0:0|draw 0:0|unchanged|
|experiments/cr87review/hold48proxy87/player.py|blue|win 0:1|win 0:1|unchanged|
|benchmarks/cr77_guardian/player.py|red|win 2:1|win 2:0|unchanged|
|benchmarks/cr77_guardian/player.py|blue|win 0:2|draw 2:2|regressed|
|experiments/cr83/offset66proxy/player.py|red|draw 2:2|draw 2:2|unchanged|
|experiments/cr83/offset66proxy/player.py|blue|win 1:2|win 1:2|unchanged|
|releases/SkateGuard_v3_9_1/player.py|red|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_9_1/player.py|blue|draw 0:0|draw 0:0|unchanged|

证据引用：

- benchmarks/cr77_guardian/player.py /blue，原版 `experiments\20261130_014025_reply321_baseline_screen\003_cr77_guardian_blue\result.json:1`，分支 `experiments\20261130_014025_reply321_nearest_screen\003_cr77_guardian_blue\result.json:1`。
  - 帧243.0s，{'t': 243.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 17.0, 'from_aspect': 19.410694659604474, 'to_aspect': 112.12894617348229}；`experiments\20261130_014025_reply321_baseline_screen\003_cr77_guardian_blue\blue.jsonl:243`。
  - 帧367.0s，{'t': 367.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 18.0, 'from_aspect': 18.96011289678964, 'to_aspect': 113.10152525322098}；`experiments\20261130_014025_reply321_baseline_screen\003_cr77_guardian_blue\blue.jsonl:367`。
  - 帧178.0s，{'t': 178.0, 'event': 'reply_profile', 'target': 'red_1', 'range_m': 64904.18783302264, 'missile': 'red_1_fox3_1'}；`experiments\20261130_014025_reply321_nearest_screen\003_cr77_guardian_blue\blue.jsonl:178`。
  - 帧250.0s，{'t': 250.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 16.0, 'from_aspect': 27.951981819076934, 'to_aspect': 111.54956916790792}；`experiments\20261130_014025_reply321_nearest_screen\003_cr77_guardian_blue\blue.jsonl:250`。
  - 帧272.0s，{'t': 272.0, 'event': 'reply_profile', 'target': 'red_2', 'range_m': 51677.01134030109, 'missile': 'red_2_fox3_1'}；`experiments\20261130_014025_reply321_nearest_screen\003_cr77_guardian_blue\blue.jsonl:272`。
  - 帧368.0s，{'t': 368.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 13.0, 'from_aspect': 38.60993048632602, 'to_aspect': 117.39581538123163}；`experiments\20261130_014025_reply321_nearest_screen\003_cr77_guardian_blue\blue.jsonl:368`。
### both

|对手|阵营|原版|分支|变化|
|---|---|---|---|---|
|experiments/cr87review/hold48proxy87/player.py|red|draw 0:0|draw 1:1|unchanged|
|experiments/cr87review/hold48proxy87/player.py|blue|win 0:1|win 0:1|unchanged|
|benchmarks/cr77_guardian/player.py|red|win 2:1|win 2:0|unchanged|
|benchmarks/cr77_guardian/player.py|blue|win 0:2|win 1:2|unchanged|
|experiments/cr83/offset66proxy/player.py|red|draw 2:2|draw 1:1|unchanged|
|experiments/cr83/offset66proxy/player.py|blue|win 1:2|draw 1:1|regressed|
|releases/SkateGuard_v3_9_1/player.py|red|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_9_1/player.py|blue|draw 0:0|draw 0:0|unchanged|

证据引用：

- experiments/cr83/offset66proxy/player.py /blue，原版 `experiments\20261130_014025_reply321_baseline_screen\005_offset66proxy_blue\result.json:1`，分支 `experiments\20261130_014025_reply321_both_screen\005_offset66proxy_blue\result.json:1`。
  - 帧207.0s，{'t': 207.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_2', 'elapsed': 17.0, 'from_aspect': 28.964955013568556, 'to_aspect': 110.39759436375036}；`experiments\20261130_014025_reply321_baseline_screen\005_offset66proxy_blue\blue.jsonl:207`。
  - 帧325.0s，{'t': 325.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 16.0, 'from_aspect': 52.988283885412784, 'to_aspect': 114.24386857248805}；`experiments\20261130_014025_reply321_baseline_screen\005_offset66proxy_blue\blue.jsonl:325`。
  - 帧155.0s，{'t': 155.0, 'event': 'reply_profile', 'target': 'red_2', 'range_m': 62985.90946162321, 'missile': 'red_2_fox3_1'}；`experiments\20261130_014025_reply321_both_screen\005_offset66proxy_blue\blue.jsonl:155`。
  - 帧207.0s，{'t': 207.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_2', 'elapsed': 17.0, 'from_aspect': 28.964955013568556, 'to_aspect': 110.39759436375036}；`experiments\20261130_014025_reply321_both_screen\005_offset66proxy_blue\blue.jsonl:207`。
  - 帧274.0s，{'t': 274.0, 'event': 'reply_profile', 'target': 'red_1', 'range_m': 63509.02002376704, 'missile': 'red_1_fox3_1'}；`experiments\20261130_014025_reply321_both_screen\005_offset66proxy_blue\blue.jsonl:274`。
  - 帧309.0s，{'t': 309.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 13.0, 'from_aspect': 55.2368904527315, 'to_aspect': 113.74887133434368}；`experiments\20261130_014025_reply321_both_screen\005_offset66proxy_blue\blue.jsonl:309`。
### support

|对手|阵营|原版|分支|变化|
|---|---|---|---|---|
|experiments/cr87review/hold48proxy87/player.py|red|draw 0:0|draw 0:0|unchanged|
|experiments/cr87review/hold48proxy87/player.py|blue|win 0:1|win 0:1|unchanged|
|benchmarks/cr77_guardian/player.py|red|win 2:1|win 2:1|unchanged|
|benchmarks/cr77_guardian/player.py|blue|win 0:2|win 0:2|unchanged|
|experiments/cr83/offset66proxy/player.py|red|draw 2:2|draw 2:2|unchanged|
|experiments/cr83/offset66proxy/player.py|blue|win 1:2|win 1:2|unchanged|
|releases/SkateGuard_v3_9_1/player.py|red|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_9_1/player.py|blue|draw 0:0|draw 0:0|unchanged|

证据引用：

### frontal

|对手|阵营|原版|分支|变化|
|---|---|---|---|---|
|experiments/cr87review/hold48proxy87/player.py|red|draw 0:0|draw 1:1|unchanged|
|experiments/cr87review/hold48proxy87/player.py|blue|win 0:1|win 0:1|unchanged|
|benchmarks/cr77_guardian/player.py|red|win 2:1|win 2:1|unchanged|
|benchmarks/cr77_guardian/player.py|blue|win 0:2|win 0:2|unchanged|
|experiments/cr83/offset66proxy/player.py|red|draw 2:2|draw 2:2|unchanged|
|experiments/cr83/offset66proxy/player.py|blue|win 1:2|win 1:2|unchanged|
|releases/SkateGuard_v3_9_1/player.py|red|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_9_1/player.py|blue|draw 0:0|draw 0:0|unchanged|
|grind|red|draw 0:0|draw 0:0|unchanged|
|grind|blue|draw 0:0|draw 0:0|unchanged|
|experiments/cr84/baitproxy84/player.py|red|win 1:0|win 1:0|unchanged|
|experiments/cr84/baitproxy84/player.py|blue|draw 0:0|draw 0:0|unchanged|
|benchmarks/cr77_entry54/player.py|red|win 2:1|win 2:1|unchanged|
|benchmarks/cr77_entry54/player.py|blue|win 1:2|win 1:2|unchanged|
|experiments/reply88/long67support55/player.py|red|draw 2:2|draw 2:2|unchanged|
|experiments/reply88/long67support55/player.py|blue|draw 1:1|draw 1:1|unchanged|
|releases/SkateGuard_v3_2_0/player.py|red|win 2:0|win 2:0|unchanged|
|releases/SkateGuard_v3_2_0/player.py|blue|win 0:2|win 0:2|unchanged|
|wall|red|win 2:0|win 2:0|unchanged|
|wall|blue|win 0:2|win 0:2|unchanged|
|demo|red|win 1:0|win 1:0|unchanged|
|demo|blue|win 0:2|win 0:2|unchanged|
|releases/SkateGuard_v3_6_0/player.py|red|draw 1:1|draw 1:1|unchanged|
|releases/SkateGuard_v3_6_0/player.py|blue|draw 1:1|draw 1:1|unchanged|
|releases/SkateGuard_v3_11_0/player.py|red|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_11_0/player.py|blue|draw 0:0|draw 0:0|unchanged|
|releases/SkateGuard_v3_13_0/player.py|red|loss 1:2|loss 1:2|unchanged|
|releases/SkateGuard_v3_13_0/player.py|blue|draw 1:1|draw 1:1|unchanged|
|releases/SkateGuard_v3_15_0/player.py|red|draw 2:2|draw 2:2|unchanged|
|releases/SkateGuard_v3_15_0/player.py|blue|draw 2:2|draw 2:2|unchanged|

证据引用：


## 结论边界

仅开发实验。即使本地有净改善也不认证平台提升；出现退步的分支不推荐直接提交。没有开启平台保留组，没有创建平台对局或修改调度。
不因急于交付而把父版重新打包称为升级；没有满足验证标准时明确不发布。
命令：python scripts/build_reply321.py（目标目录须不存在）；项目venv运行scripts/evaluate.py，参数在冻结实验manifest；python scripts/test_reply321.py；python scripts/report_reply321.py。
