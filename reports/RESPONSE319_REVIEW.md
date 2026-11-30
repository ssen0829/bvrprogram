# 3.19 响应学习候选对照

父版本：3.18（CR8.4 recovery）。平台证据：RESPONSE319_PLATFORM_REVIEW.md。

## 假设与检查

已开火且迅速转冷的对手也应被记录；有效发射后4–35s、同机实时雷达可见、初始迎角≤60°、后续≥110°才识别。
识别后对该目标将后续射击限制在44km以内；其他目标维持原策略。取消学习模块附加的35s固定脱离，来弹防御与正常导弹支援仍生效。
每个目标只用当前局合法观测，不读取对手名称、排行或源码，不跨局保存学习。

| 分支 | 原版胜/平/负/错 | 候选胜/平/负/错 | 变化 |
|---|---|---|---|
| response319_active | {'win': 3, 'draw': 5, 'loss': 0, 'error': 0} | {'win': 3, 'draw': 5, 'loss': 0, 'error': 0} | {'unchanged': 8} |
| response319_active60 | {'win': 3, 'draw': 5, 'loss': 0, 'error': 0} | {'win': 1, 'draw': 6, 'loss': 1, 'error': 0} | {'unchanged': 6, 'regressed': 2} |
| response319_active60nowithdraw | {'win': 3, 'draw': 5, 'loss': 0, 'error': 0} | {'win': 4, 'draw': 4, 'loss': 0, 'error': 0} | {'unchanged': 7, 'improved': 1} |

完整可比条件数：28。
原版：`{'counts': {'win': 12, 'draw': 16, 'loss': 0, 'error': 0}, 'side_counts': {'red': {'draw': 9, 'win': 5}, 'blue': {'win': 7, 'draw': 7}}, 'two_zero': 7}`。
候选：`{'counts': {'win': 13, 'draw': 11, 'loss': 4, 'error': 0}, 'side_counts': {'red': {'draw': 6, 'win': 6, 'loss': 2}, 'blue': {'win': 7, 'draw': 5, 'loss': 2}}, 'two_zero': 7}`。
变化：`{'unchanged': 23, 'improved': 1, 'regressed': 4}`。

| 对手 | 阵营 | 原版 | 候选 | 变化 |
|---|---|---|---|---|
| experiments/cr87review/hold48proxy87/player.py | red | draw 0:0 | draw 0:0 | unchanged |
| experiments/cr87review/hold48proxy87/player.py | blue | win 0:1 | win 0:1 | unchanged |
| benchmarks/cr77_guardian/player.py | red | draw 2:2 | win 2:0 | improved |
| benchmarks/cr77_guardian/player.py | blue | win 0:1 | win 0:2 | unchanged |
| experiments/cr83/offset66proxy/player.py | red | draw 2:2 | draw 2:2 | unchanged |
| experiments/cr83/offset66proxy/player.py | blue | win 1:2 | win 1:2 | unchanged |
| releases/SkateGuard_v3_15_0/player.py | red | draw 2:2 | draw 2:2 | unchanged |
| releases/SkateGuard_v3_15_0/player.py | blue | draw 2:2 | draw 2:2 | unchanged |
| grind | red | draw 0:0 | draw 0:0 | unchanged |
| grind | blue | draw 0:0 | draw 0:0 | unchanged |
| experiments/cr84/baitproxy84/player.py | red | win 1:0 | win 1:0 | unchanged |
| experiments/cr84/baitproxy84/player.py | blue | draw 0:0 | draw 0:0 | unchanged |
| benchmarks/cr77_entry54/player.py | red | win 2:0 | win 2:1 | unchanged |
| benchmarks/cr77_entry54/player.py | blue | win 0:2 | win 1:2 | unchanged |
| experiments/reply88/long67support55/player.py | red | draw 2:2 | draw 2:2 | unchanged |
| experiments/reply88/long67support55/player.py | blue | draw 2:2 | draw 1:1 | unchanged |
| releases/SkateGuard_v3_2_0/player.py | red | win 2:0 | win 2:0 | unchanged |
| releases/SkateGuard_v3_2_0/player.py | blue | win 0:2 | win 0:2 | unchanged |
| wall | red | win 2:0 | win 2:0 | unchanged |
| wall | blue | win 0:2 | win 0:2 | unchanged |
| demo | red | win 1:0 | win 1:0 | unchanged |
| demo | blue | win 0:2 | win 0:2 | unchanged |
| releases/SkateGuard_v3_6_0/player.py | red | draw 2:2 | draw 1:1 | unchanged |
| releases/SkateGuard_v3_6_0/player.py | blue | draw 2:2 | draw 1:1 | unchanged |
| releases/SkateGuard_v3_9_1/player.py | red | draw 0:0 | loss 0:2 | regressed |
| releases/SkateGuard_v3_9_1/player.py | blue | draw 0:0 | loss 2:0 | regressed |
| releases/SkateGuard_v3_11_0/player.py | red | draw 0:0 | loss 0:1 | regressed |
| releases/SkateGuard_v3_11_0/player.py | blue | draw 0:0 | loss 2:0 | regressed |

## 变化局与学习日志引用

- benchmarks/cr77_guardian/player.py / red：improved；原版 `experiments\20261129_233743_response319_baseline\002_cr77_guardian_red\result.json:1`，候选 `experiments\20261129_233743_response319_active60nowithdraw\002_cr77_guardian_red\result.json:1`。
  - 帧 179.0s：{'t': 179.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_2', 'elapsed': 18.0, 'from_aspect': 16.950584515726746, 'to_aspect': 120.6986835188874}；`experiments\20261129_233743_response319_active60nowithdraw\002_cr77_guardian_red\red.jsonl:179`。
  - 帧 242.0s：{'t': 242.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 17.0, 'from_aspect': 19.133530977923613, 'to_aspect': 111.87645396235678}；`experiments\20261129_233743_response319_active60nowithdraw\002_cr77_guardian_red\red.jsonl:242`。
- benchmarks/cr77_guardian/player.py / blue：unchanged；原版 `experiments\20261129_233743_response319_baseline\003_cr77_guardian_blue\result.json:1`，候选 `experiments\20261129_233743_response319_active60nowithdraw\003_cr77_guardian_blue\result.json:1`。
  - 帧 178.0s：{'t': 178.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 17.0, 'from_aspect': 17.98256014149183, 'to_aspect': 111.02670223477577}；`experiments\20261129_233743_response319_active60nowithdraw\003_cr77_guardian_blue\blue.jsonl:178`。
  - 帧 243.0s：{'t': 243.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 17.0, 'from_aspect': 18.92493503919735, 'to_aspect': 111.63016809884499}；`experiments\20261129_233743_response319_active60nowithdraw\003_cr77_guardian_blue\blue.jsonl:243`。
- benchmarks/cr77_entry54/player.py / red：unchanged；原版 `experiments\20261129_234120_response319_baseline_holdA\004_cr77_entry54_red\result.json:1`，候选 `experiments\20261129_234120_response319_selected_holdA\004_cr77_entry54_red\result.json:1`。
  - 帧 183.0s：{'t': 183.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_2', 'elapsed': 22.0, 'from_aspect': 16.950584515726746, 'to_aspect': 110.71313798282688}；`experiments\20261129_234120_response319_selected_holdA\004_cr77_entry54_red\red.jsonl:183`。
  - 帧 232.0s：{'t': 232.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 12.0, 'from_aspect': 58.58438411522951, 'to_aspect': 110.85979606803687}；`experiments\20261129_234120_response319_selected_holdA\004_cr77_entry54_red\red.jsonl:232`。
- benchmarks/cr77_entry54/player.py / blue：unchanged；原版 `experiments\20261129_234120_response319_baseline_holdA\005_cr77_entry54_blue\result.json:1`，候选 `experiments\20261129_234120_response319_selected_holdA\005_cr77_entry54_blue\result.json:1`。
  - 帧 183.0s：{'t': 183.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 22.0, 'from_aspect': 17.98256014149183, 'to_aspect': 111.84795393689231}；`experiments\20261129_234120_response319_selected_holdA\005_cr77_entry54_blue\blue.jsonl:183`。
  - 帧 233.0s：{'t': 233.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 13.0, 'from_aspect': 58.170027148829575, 'to_aspect': 111.18314564841228}；`experiments\20261129_234120_response319_selected_holdA\005_cr77_entry54_blue\blue.jsonl:233`。
- experiments/reply88/long67support55/player.py / blue：unchanged；原版 `experiments\20261129_234120_response319_baseline_holdA\007_long67support55_blue\result.json:1`，候选 `experiments\20261129_234120_response319_selected_holdA\007_long67support55_blue\result.json:1`。
  - 帧 204.0s：{'t': 204.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_2', 'elapsed': 16.0, 'from_aspect': 29.959055654514486, 'to_aspect': 114.79761213301036}；`experiments\20261129_234120_response319_selected_holdA\007_long67support55_blue\blue.jsonl:204`。
  - 帧 313.0s：{'t': 313.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 13.0, 'from_aspect': 55.46224611770171, 'to_aspect': 113.38866821575834}；`experiments\20261129_234120_response319_selected_holdA\007_long67support55_blue\blue.jsonl:313`。
- releases/SkateGuard_v3_6_0/player.py / red：unchanged；原版 `experiments\20261129_234120_response319_baseline_holdB\006_SkateGuard_v3_6_0_red\result.json:1`，候选 `experiments\20261129_234120_response319_selected_holdB\006_SkateGuard_v3_6_0_red\result.json:1`。
  - 帧 203.0s：{'t': 203.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_2', 'elapsed': 16.0, 'from_aspect': 30.082625456077267, 'to_aspect': 117.505800193086}；`experiments\20261129_234120_response319_selected_holdB\006_SkateGuard_v3_6_0_red\red.jsonl:203`。
  - 帧 295.0s：{'t': 295.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_1', 'elapsed': 17.0, 'from_aspect': 26.157037814045452, 'to_aspect': 115.47904458859097}；`experiments\20261129_234120_response319_selected_holdB\006_SkateGuard_v3_6_0_red\red.jsonl:295`。
- releases/SkateGuard_v3_6_0/player.py / blue：unchanged；原版 `experiments\20261129_234120_response319_baseline_holdB\007_SkateGuard_v3_6_0_blue\result.json:1`，候选 `experiments\20261129_234120_response319_selected_holdB\007_SkateGuard_v3_6_0_blue\result.json:1`。
  - 帧 202.0s：{'t': 202.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_2', 'elapsed': 16.0, 'from_aspect': 29.889548948162115, 'to_aspect': 116.64948666033014}；`experiments\20261129_234120_response319_selected_holdB\007_SkateGuard_v3_6_0_blue\blue.jsonl:202`。
  - 帧 297.0s：{'t': 297.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_1', 'elapsed': 17.0, 'from_aspect': 26.771230835032327, 'to_aspect': 116.13479346903301}；`experiments\20261129_234120_response319_selected_holdB\007_SkateGuard_v3_6_0_blue\blue.jsonl:297`。
- releases/SkateGuard_v3_9_1/player.py / red：regressed；原版 `experiments\20261129_234429_response319_baseline_holdC\000_SkateGuard_v3_9_1_red\result.json:1`，候选 `experiments\20261129_234429_response319_selected_holdC\000_SkateGuard_v3_9_1_red\result.json:1`。
  - 帧 182.0s：{'t': 182.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_2', 'elapsed': 19.0, 'from_aspect': 0.3829069947911421, 'to_aspect': 112.90703594036643}；`experiments\20261129_234429_response319_selected_holdC\000_SkateGuard_v3_9_1_red\red.jsonl:182`。
  - 帧 234.0s：{'t': 234.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 19.0, 'from_aspect': 0.3765149546201769, 'to_aspect': 110.60540094600782}；`experiments\20261129_234429_response319_selected_holdC\000_SkateGuard_v3_9_1_red\red.jsonl:234`。
- releases/SkateGuard_v3_9_1/player.py / blue：regressed；原版 `experiments\20261129_234429_response319_baseline_holdC\001_SkateGuard_v3_9_1_blue\result.json:1`，候选 `experiments\20261129_234429_response319_selected_holdC\001_SkateGuard_v3_9_1_blue\result.json:1`。
  - 帧 182.0s：{'t': 182.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 19.0, 'from_aspect': 0.3783795604581144, 'to_aspect': 112.0256932940116}；`experiments\20261129_234429_response319_selected_holdC\001_SkateGuard_v3_9_1_blue\blue.jsonl:182`。
  - 帧 234.0s：{'t': 234.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 19.0, 'from_aspect': 0.3911133878187627, 'to_aspect': 111.4934954273898}；`experiments\20261129_234429_response319_selected_holdC\001_SkateGuard_v3_9_1_blue\blue.jsonl:234`。
- releases/SkateGuard_v3_11_0/player.py / red：regressed；原版 `experiments\20261129_234429_response319_baseline_holdC\002_SkateGuard_v3_11_0_red\result.json:1`，候选 `experiments\20261129_234429_response319_selected_holdC\002_SkateGuard_v3_11_0_red\result.json:1`。
  - 帧 181.0s：{'t': 181.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_2', 'elapsed': 19.0, 'from_aspect': 0.38495072093587623, 'to_aspect': 112.87365872586383}；`experiments\20261129_234429_response319_selected_holdC\002_SkateGuard_v3_11_0_red\red.jsonl:181`。
  - 帧 234.0s：{'t': 234.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 19.0, 'from_aspect': 0.37739988831668825, 'to_aspect': 110.60882338141263}；`experiments\20261129_234429_response319_selected_holdC\002_SkateGuard_v3_11_0_red\red.jsonl:234`。
- releases/SkateGuard_v3_11_0/player.py / blue：regressed；原版 `experiments\20261129_234429_response319_baseline_holdC\003_SkateGuard_v3_11_0_blue\result.json:1`，候选 `experiments\20261129_234429_response319_selected_holdC\003_SkateGuard_v3_11_0_blue\result.json:1`。
  - 帧 181.0s：{'t': 181.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 19.0, 'from_aspect': 0.379516629642211, 'to_aspect': 112.0020281788693}；`experiments\20261129_234429_response319_selected_holdC\003_SkateGuard_v3_11_0_blue\blue.jsonl:181`。
  - 帧 234.0s：{'t': 234.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 19.0, 'from_aspect': 0.390017294188965, 'to_aspect': 111.50146199072576}；`experiments\20261129_234429_response319_selected_holdC\003_SkateGuard_v3_11_0_blue\blue.jsonl:234`。

## 结论边界

以上为本地实测，尚未测得候选平台 ELO，不能推断全部对手红蓝必胜或保证2:0。
双方场景/阵营/对手源码指纹一致，但仿真种子未受控。只记录条件级改善，不声称统计显著。
复现：运行 scripts/build_response319.py（仅在目标目录不存在时），scripts/evaluate.py（参数保存在各实验manifest），scripts/report_response319.py。
