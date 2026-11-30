# 3.20 编队首发时序候选复盘

发布审计：`validation/initiative320_release_audit.json`，62项检查通过；发布源码与四组实测冻结源码一致，历史ZIP哈希未变。提交包`dist/CR8.1_REVENGE_initiative_candidate.zip`，42054字节，SHA256 `8ce8bf261b5a0457ed9e7bf4eb7c2ec73d850cecb76423b8fec170ca7e9fc726`。尚未上传。

完整结果：30条件，13胜16平1负→16胜14平0负；2:0总数6→6。红方6胜8平1负→7胜8平0负；蓝方7胜8平0负→9胜6平0负。4个条件胜平负改善，其余26个不变；个别平局存活比分变化仍保留在逐局表，不称为全面无代价。

回归命令：`bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_initiative320.py`，测试发布包时设置`BVR_INITIATIVE_AGENT=releases/SkateGuard_v3_20_0/player.py`。完整检查命令和输出保存在发布审计的tests中。

## 平台证据与假设

三版本平台对照见 THREE_REVENGE_COMPARISON.md。最新3.19对应CR8.1_REVENGE（截图关联，平台包哈希未提供）。
蓝方v7c对局11731首发约55km，v2对局11795首发约59km且胜；对第一组ver6.1.6，3.19对局12027蓝方1:2，v2对局11991蓝方2:1。
这些差异支持检查首发时序，尚不证明它是败因。回放位置、帧、日志行与完整发射列表保存在 validation/three_revenge_comparison.json。

## 最终行为

- 首次无发射记录时，仅本机当前雷达目标迎角≤15°的近乎正面迎头几何允许62km首发；其他首发仍58km。
- 只有实际我方导弹确认首次发射后，才共享这次交火几何。若确认是迎头开局，未首发的僚机也可用62km首发。
- 初始斜向交火保持原58km；后续48km、冷目标30km、目标覆盖限制、发射结算、来弹防御和3.19响应学习保留。
- 档案不读取对手名称、排行榜、对方源码或跨局文件；红蓝使用同一逻辑，reset清空。

## 消融与筛选

| 分支 | 原版 | 分支 | 改善/退步 |
|---|---|---|---|
| first62 | {'win': 4, 'draw': 4, 'loss': 0, 'error': 0} | {'win': 3, 'draw': 5, 'loss': 0, 'error': 0} | {'improved': 2, 'unchanged': 3, 'regressed': 3} |
| nearest | {'win': 4, 'draw': 4, 'loss': 0, 'error': 0} | {'win': 3, 'draw': 1, 'loss': 4, 'error': 0} | {'regressed': 4, 'unchanged': 4} |
| first62nearest | {'win': 4, 'draw': 4, 'loss': 0, 'error': 0} | {'win': 1, 'draw': 4, 'loss': 3, 'error': 0} | {'improved': 1, 'regressed': 5, 'unchanged': 2} |
| headon62 | {'win': 4, 'draw': 4, 'loss': 0, 'error': 0} | {'win': 4, 'draw': 4, 'loss': 0, 'error': 0} | {'unchanged': 8} |
| teamheadon | {'win': 4, 'draw': 4, 'loss': 0, 'error': 0} | {'win': 6, 'draw': 2, 'loss': 0, 'error': 0} | {'improved': 2, 'unchanged': 6} |

完整条件 30，两侧分别核对。
原版 `{'counts': {'win': 13, 'draw': 16, 'loss': 1, 'error': 0}, 'side_counts': {'red': {'draw': 8, 'win': 6, 'loss': 1}, 'blue': {'win': 7, 'draw': 8}}, 'two_zero': 6}`。
候选 `{'counts': {'win': 16, 'draw': 14, 'loss': 0, 'error': 0}, 'side_counts': {'red': {'win': 7, 'draw': 8}, 'blue': {'win': 9, 'draw': 6}}, 'two_zero': 6}`。
变化 `{'improved': 4, 'unchanged': 26}`。

| 对手 | 阵营 | 原版 | 候选 | 变化 |
|---|---|---|---|---|
| experiments/cr87review/hold48proxy87/player.py | red | draw 0:0 | win 1:0 | improved |
| experiments/cr87review/hold48proxy87/player.py | blue | win 0:1 | win 0:2 | unchanged |
| benchmarks/cr77_guardian/player.py | red | win 2:1 | win 2:1 | unchanged |
| benchmarks/cr77_guardian/player.py | blue | win 0:2 | win 0:2 | unchanged |
| experiments/cr83/offset66proxy/player.py | red | draw 2:2 | draw 2:2 | unchanged |
| experiments/cr83/offset66proxy/player.py | blue | win 1:2 | win 1:2 | unchanged |
| releases/SkateGuard_v3_9_1/player.py | red | draw 0:0 | draw 0:0 | unchanged |
| releases/SkateGuard_v3_9_1/player.py | blue | draw 0:0 | win 0:1 | improved |
| grind | red | draw 0:0 | draw 0:0 | unchanged |
| grind | blue | draw 0:0 | draw 0:0 | unchanged |
| experiments/cr84/baitproxy84/player.py | red | win 1:0 | win 1:0 | unchanged |
| experiments/cr84/baitproxy84/player.py | blue | draw 0:0 | win 0:1 | improved |
| benchmarks/cr77_entry54/player.py | red | win 2:1 | win 2:1 | unchanged |
| benchmarks/cr77_entry54/player.py | blue | win 1:2 | win 1:2 | unchanged |
| experiments/reply88/long67support55/player.py | red | draw 2:2 | draw 2:2 | unchanged |
| experiments/reply88/long67support55/player.py | blue | draw 1:1 | draw 1:1 | unchanged |
| releases/SkateGuard_v3_2_0/player.py | red | win 2:0 | win 2:0 | unchanged |
| releases/SkateGuard_v3_2_0/player.py | blue | win 0:2 | win 0:2 | unchanged |
| wall | red | win 2:0 | win 2:0 | unchanged |
| wall | blue | win 0:2 | win 0:2 | unchanged |
| demo | red | win 1:0 | win 1:0 | unchanged |
| demo | blue | win 0:2 | win 0:1 | unchanged |
| releases/SkateGuard_v3_6_0/player.py | red | draw 1:1 | draw 2:2 | unchanged |
| releases/SkateGuard_v3_6_0/player.py | blue | draw 1:1 | draw 2:2 | unchanged |
| releases/SkateGuard_v3_11_0/player.py | red | draw 0:0 | draw 0:0 | unchanged |
| releases/SkateGuard_v3_11_0/player.py | blue | draw 0:0 | draw 0:0 | unchanged |
| releases/SkateGuard_v3_13_0/player.py | red | loss 1:2 | draw 0:0 | improved |
| releases/SkateGuard_v3_13_0/player.py | blue | draw 1:1 | draw 0:0 | unchanged |
| releases/SkateGuard_v3_15_0/player.py | red | draw 2:2 | draw 2:2 | unchanged |
| releases/SkateGuard_v3_15_0/player.py | blue | draw 2:2 | draw 2:2 | unchanged |

## 变化局证据

- experiments/cr87review/hold48proxy87/player.py / red：improved。原版 `experiments\20261130_005329_initiative320_baseline_screen\000_hold48proxy87_red\result.json:1`，候选 `experiments\20261130_005806_initiative320_teamheadon_screen\000_hold48proxy87_red\result.json:1`。
  - before，帧178.0s，{'t': 178.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_2', 'elapsed': 20.0, 'from_aspect': 0.38498578802455086, 'to_aspect': 119.19102440347513}；`experiments\20261130_005329_initiative320_baseline_screen\000_hold48proxy87_red\red.jsonl:178`。
  - after，帧156.0s，{'t': 156.0, 'event': 'opening_geometry_confirmed', 'jet': 'red_2', 'target': 'blue_2', 'aspect': 0.40668317629808826, 'headon': True}；`experiments\20261130_005806_initiative320_teamheadon_screen\000_hold48proxy87_red\red.jsonl:156`。
  - after，帧172.0s，{'t': 172.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_2', 'elapsed': 20.0, 'from_aspect': 0.40668317629808826, 'to_aspect': 119.24254851907699}；`experiments\20261130_005806_initiative320_teamheadon_screen\000_hold48proxy87_red\red.jsonl:172`。
- experiments/cr87review/hold48proxy87/player.py / blue：unchanged。原版 `experiments\20261130_005329_initiative320_baseline_screen\001_hold48proxy87_blue\result.json:1`，候选 `experiments\20261130_005806_initiative320_teamheadon_screen\001_hold48proxy87_blue\result.json:1`。
  - before，帧178.0s，{'t': 178.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 20.0, 'from_aspect': 0.3815071226797784, 'to_aspect': 118.29087971489872}；`experiments\20261130_005329_initiative320_baseline_screen\001_hold48proxy87_blue\blue.jsonl:178`。
  - after，帧156.0s，{'t': 156.0, 'event': 'opening_geometry_confirmed', 'jet': 'blue_2', 'target': 'red_2', 'aspect': 0.40346644052459624, 'headon': True}；`experiments\20261130_005806_initiative320_teamheadon_screen\001_hold48proxy87_blue\blue.jsonl:156`。
  - after，帧172.0s，{'t': 172.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 20.0, 'from_aspect': 0.40346644052459624, 'to_aspect': 118.29744238641928}；`experiments\20261130_005806_initiative320_teamheadon_screen\001_hold48proxy87_blue\blue.jsonl:172`。
- releases/SkateGuard_v3_9_1/player.py / blue：improved。原版 `experiments\20261130_005329_initiative320_baseline_screen\007_SkateGuard_v3_9_1_blue\result.json:1`，候选 `experiments\20261130_005806_initiative320_teamheadon_screen\007_SkateGuard_v3_9_1_blue\result.json:1`。
  - after，帧161.0s，{'t': 161.0, 'event': 'opening_geometry_confirmed', 'jet': 'blue_2', 'target': 'red_2', 'aspect': 0.400279031906166, 'headon': True}；`experiments\20261130_005806_initiative320_teamheadon_screen\007_SkateGuard_v3_9_1_blue\blue.jsonl:161`。
  - after，帧177.0s，{'t': 177.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 20.0, 'from_aspect': 0.400279031906166, 'to_aspect': 118.38899344334118}；`experiments\20261130_005806_initiative320_teamheadon_screen\007_SkateGuard_v3_9_1_blue\blue.jsonl:177`。
  - after，帧227.0s，{'t': 227.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 13.0, 'from_aspect': 59.27752134767931, 'to_aspect': 118.41474804788231}；`experiments\20261130_005806_initiative320_teamheadon_screen\007_SkateGuard_v3_9_1_blue\blue.jsonl:227`。
- experiments/cr84/baitproxy84/player.py / blue：improved。原版 `experiments\20261130_005846_initiative320_baseline_hold\003_baitproxy84_blue\result.json:1`，候选 `experiments\20261130_005806_initiative320_teamheadon_holdA\003_baitproxy84_blue\result.json:1`。
  - before，帧321.0s，{'t': 321.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_2', 'elapsed': 14.0, 'from_aspect': 58.03776828362024, 'to_aspect': 117.23584459037357}；`experiments\20261130_005846_initiative320_baseline_hold\003_baitproxy84_blue\blue.jsonl:321`。
  - after，帧194.0s，{'t': 194.0, 'event': 'opening_geometry_confirmed', 'jet': 'blue_2', 'target': 'red_2', 'aspect': 2.3561516714517268, 'headon': True}；`experiments\20261130_005806_initiative320_teamheadon_holdA\003_baitproxy84_blue\blue.jsonl:194`。
  - after，帧213.0s，{'t': 213.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 23.0, 'from_aspect': 2.3561516714517268, 'to_aspect': 114.04192566401076}；`experiments\20261130_005806_initiative320_teamheadon_holdA\003_baitproxy84_blue\blue.jsonl:213`。
- demo / blue：unchanged。原版 `experiments\20261130_005846_initiative320_baseline_hold\013_bt_demo_blue\result.json:1`，候选 `experiments\20261130_005806_initiative320_teamheadon_holdB\005_bt_demo_blue\result.json:1`。
  - after，帧156.0s，{'t': 156.0, 'event': 'opening_geometry_confirmed', 'jet': 'blue_2', 'target': 'red_2', 'aspect': 0.40350762986258815, 'headon': True}；`experiments\20261130_005806_initiative320_teamheadon_holdB\005_bt_demo_blue\blue.jsonl:156`。
- releases/SkateGuard_v3_6_0/player.py / red：unchanged。原版 `experiments\20261130_005846_initiative320_baseline_hold\014_SkateGuard_v3_6_0_red\result.json:1`，候选 `experiments\20261130_005806_initiative320_teamheadon_holdB\006_SkateGuard_v3_6_0_red\result.json:1`。
  - before，帧203.0s，{'t': 203.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_2', 'elapsed': 16.0, 'from_aspect': 30.082625456077267, 'to_aspect': 117.505800193086}；`experiments\20261130_005846_initiative320_baseline_hold\014_SkateGuard_v3_6_0_red\red.jsonl:203`。
  - before，帧295.0s，{'t': 295.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_1', 'elapsed': 17.0, 'from_aspect': 26.157037814045452, 'to_aspect': 115.47904458859097}；`experiments\20261130_005846_initiative320_baseline_hold\014_SkateGuard_v3_6_0_red\red.jsonl:295`。
  - after，帧156.0s，{'t': 156.0, 'event': 'opening_geometry_confirmed', 'jet': 'red_2', 'target': 'blue_2', 'aspect': 0.40668317629808826, 'headon': True}；`experiments\20261130_005806_initiative320_teamheadon_holdB\006_SkateGuard_v3_6_0_red\red.jsonl:156`。
- releases/SkateGuard_v3_6_0/player.py / blue：unchanged。原版 `experiments\20261130_005846_initiative320_baseline_hold\015_SkateGuard_v3_6_0_blue\result.json:1`，候选 `experiments\20261130_005806_initiative320_teamheadon_holdB\007_SkateGuard_v3_6_0_blue\result.json:1`。
  - before，帧202.0s，{'t': 202.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_2', 'elapsed': 16.0, 'from_aspect': 29.889548948162115, 'to_aspect': 116.64948666033014}；`experiments\20261130_005846_initiative320_baseline_hold\015_SkateGuard_v3_6_0_blue\blue.jsonl:202`。
  - before，帧297.0s，{'t': 297.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_1', 'elapsed': 17.0, 'from_aspect': 26.771230835032327, 'to_aspect': 116.13479346903301}；`experiments\20261130_005846_initiative320_baseline_hold\015_SkateGuard_v3_6_0_blue\blue.jsonl:297`。
  - after，帧156.0s，{'t': 156.0, 'event': 'opening_geometry_confirmed', 'jet': 'blue_2', 'target': 'red_2', 'aspect': 0.40346644052459624, 'headon': True}；`experiments\20261130_005806_initiative320_teamheadon_holdB\007_SkateGuard_v3_6_0_blue\blue.jsonl:156`。
- releases/SkateGuard_v3_13_0/player.py / red：improved。原版 `experiments\20261130_010139_initiative320_baseline_holdC\002_SkateGuard_v3_13_0_red\result.json:1`，候选 `experiments\20261130_010139_initiative320_teamheadon_holdC\002_SkateGuard_v3_13_0_red\result.json:1`。
  - before，帧342.0s，{'t': 342.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 18.0, 'from_aspect': 16.58969817732202, 'to_aspect': 119.25098751815543}；`experiments\20261130_010139_initiative320_baseline_holdC\002_SkateGuard_v3_13_0_red\red.jsonl:342`。
  - after，帧160.0s，{'t': 160.0, 'event': 'opening_geometry_confirmed', 'jet': 'red_2', 'target': 'blue_2', 'aspect': 0.4069267489437607, 'headon': True}；`experiments\20261130_010139_initiative320_teamheadon_holdC\002_SkateGuard_v3_13_0_red\red.jsonl:160`。
  - after，帧176.0s，{'t': 176.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_2', 'elapsed': 20.0, 'from_aspect': 0.4069267489437607, 'to_aspect': 119.32223422183137}；`experiments\20261130_010139_initiative320_teamheadon_holdC\002_SkateGuard_v3_13_0_red\red.jsonl:176`。
  - after，帧231.0s，{'t': 231.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 17.0, 'from_aspect': 28.414820931330382, 'to_aspect': 116.96635212555202}；`experiments\20261130_010139_initiative320_teamheadon_holdC\002_SkateGuard_v3_13_0_red\red.jsonl:231`。
- releases/SkateGuard_v3_13_0/player.py / blue：unchanged。原版 `experiments\20261130_010139_initiative320_baseline_holdC\003_SkateGuard_v3_13_0_blue\result.json:1`，候选 `experiments\20261130_010139_initiative320_teamheadon_holdC\003_SkateGuard_v3_13_0_blue\result.json:1`。
  - after，帧160.0s，{'t': 160.0, 'event': 'opening_geometry_confirmed', 'jet': 'blue_2', 'target': 'red_2', 'aspect': 0.40142089036720563, 'headon': True}；`experiments\20261130_010139_initiative320_teamheadon_holdC\003_SkateGuard_v3_13_0_blue\blue.jsonl:160`。
  - after，帧176.0s，{'t': 176.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 20.0, 'from_aspect': 0.40142089036720563, 'to_aspect': 118.37738915825764}；`experiments\20261130_010139_initiative320_teamheadon_holdC\003_SkateGuard_v3_13_0_blue\blue.jsonl:176`。
  - after，帧231.0s，{'t': 231.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 17.0, 'from_aspect': 28.449339557404414, 'to_aspect': 116.70726205931226}；`experiments\20261130_010139_initiative320_teamheadon_holdC\003_SkateGuard_v3_13_0_blue\blue.jsonl:231`。

## 研究、验证与限制

已联网读取三篇BVR研究的公开摘要，来源和适用范围见 BVR320_RESEARCH.md。未声称训练神经网络或复现论文结果。
本地实测不能证明击败平台v7c/v7d，也不保证红蓝必胜或2:0。种子未受控；合成压力对手仅检查部分行为。
平台只读，未创建比赛、修改配对调度或上传Agent。新版本平台ELO尚未测量。
动作合法性、导弹确认、跨局状态与退化防御检查：scripts/test_initiative320.py及发布审计。
复现：构建脚本 scripts/build_initiative320.py、scripts/build_headon320.py、scripts/build_teaminitiative320.py；每局运行参数与冻结源码在对应实验manifest。
最终汇总：python scripts/report_initiative320.py。历史发布目录和ZIP不覆盖。
