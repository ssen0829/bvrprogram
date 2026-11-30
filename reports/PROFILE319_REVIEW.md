# 3.19 响应学习候选对照

父版本：3.18（CR8.4 recovery）。平台证据：RESPONSE319_PLATFORM_REVIEW.md。

## 假设与检查

最终分支记录每个目标首次已确认发射时的交火迎角。首次为15–60°的斜向主动目标，才允许根据后续4–35s内本机实时雷达看到的转冷（≥110°）启用新策略；首次正面对射维持3.18策略。
主动斜向规避目标使用44km后续射程、免除学习模块附加固定脱离；原被动目标的35s脱离保持不变。来弹防御与正常导弹支援始终保留。首次档案按目标维护，队友或后续齐射可补充证据，重置时清空。
每个目标只用当前局合法观测，不读取对手名称、排行或源码，不跨局保存学习。

| 分支 | 原版胜/平/负/错 | 候选胜/平/负/错 | 变化 |
|---|---|---|---|
| response319_active | {'win': 3, 'draw': 5, 'loss': 0, 'error': 0} | {'win': 3, 'draw': 5, 'loss': 0, 'error': 0} | {'unchanged': 8} |
| response319_active60 | {'win': 3, 'draw': 5, 'loss': 0, 'error': 0} | {'win': 1, 'draw': 6, 'loss': 1, 'error': 0} | {'unchanged': 6, 'regressed': 2} |
| response319_active60nowithdraw | {'win': 3, 'draw': 5, 'loss': 0, 'error': 0} | {'win': 4, 'draw': 4, 'loss': 0, 'error': 0} | {'unchanged': 7, 'improved': 1} |
| response319_oblique_screen | {'win': 3, 'draw': 5, 'loss': 0, 'error': 0} | {'win': 3, 'draw': 5, 'loss': 0, 'error': 0} | {'unchanged': 6, 'improved': 1, 'regressed': 1} |
| response319_profile_screen | {'win': 3, 'draw': 5, 'loss': 0, 'error': 0} | {'win': 4, 'draw': 4, 'loss': 0, 'error': 0} | {'unchanged': 7, 'improved': 1} |

完整可比条件数：28。
原版：`{'counts': {'win': 12, 'draw': 16, 'loss': 0, 'error': 0}, 'side_counts': {'red': {'draw': 9, 'win': 5}, 'blue': {'win': 7, 'draw': 7}}, 'two_zero': 7}`。
候选：`{'counts': {'win': 13, 'draw': 15, 'loss': 0, 'error': 0}, 'side_counts': {'red': {'draw': 8, 'win': 6}, 'blue': {'win': 7, 'draw': 7}}, 'two_zero': 6}`。
变化：`{'unchanged': 27, 'improved': 1}`。

| 对手 | 阵营 | 原版 | 候选 | 变化 |
|---|---|---|---|---|
| experiments/cr87review/hold48proxy87/player.py | red | draw 0:0 | draw 0:0 | unchanged |
| experiments/cr87review/hold48proxy87/player.py | blue | win 0:1 | win 0:1 | unchanged |
| benchmarks/cr77_guardian/player.py | red | draw 2:2 | win 2:1 | improved |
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
| releases/SkateGuard_v3_9_1/player.py | red | draw 0:0 | draw 0:0 | unchanged |
| releases/SkateGuard_v3_9_1/player.py | blue | draw 0:0 | draw 0:0 | unchanged |
| releases/SkateGuard_v3_11_0/player.py | red | draw 0:0 | draw 0:0 | unchanged |
| releases/SkateGuard_v3_11_0/player.py | blue | draw 0:0 | draw 0:0 | unchanged |

## 变化局与学习日志引用

- benchmarks/cr77_guardian/player.py / red：improved；原版 `experiments\20261129_233743_response319_baseline\002_cr77_guardian_red\result.json:1`，候选 `experiments\20261129_235100_response319_profile_screen\002_cr77_guardian_red\result.json:1`。
  - 帧 242.0s：{'t': 242.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 17.0, 'from_aspect': 19.44778795607772, 'to_aspect': 112.19300092902898}；`experiments\20261129_235100_response319_profile_screen\002_cr77_guardian_red\red.jsonl:242`。
- benchmarks/cr77_guardian/player.py / blue：unchanged；原版 `experiments\20261129_233743_response319_baseline\003_cr77_guardian_blue\result.json:1`，候选 `experiments\20261129_235100_response319_profile_screen\003_cr77_guardian_blue\result.json:1`。
  - 帧 243.0s：{'t': 243.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 17.0, 'from_aspect': 19.410694659604474, 'to_aspect': 112.12894617348229}；`experiments\20261129_235100_response319_profile_screen\003_cr77_guardian_blue\blue.jsonl:243`。
  - 帧 367.0s：{'t': 367.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 18.0, 'from_aspect': 18.96011289678964, 'to_aspect': 113.10152525322098}；`experiments\20261129_235100_response319_profile_screen\003_cr77_guardian_blue\blue.jsonl:367`。
- benchmarks/cr77_entry54/player.py / red：unchanged；原版 `experiments\20261129_234120_response319_baseline_holdA\004_cr77_entry54_red\result.json:1`，候选 `experiments\20261129_235100_response319_profile_holdA\004_cr77_entry54_red\result.json:1`。
  - 帧 239.0s：{'t': 239.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_1', 'elapsed': 19.0, 'from_aspect': 57.88514552454609, 'to_aspect': 110.87342217995149}；`experiments\20261129_235100_response319_profile_holdA\004_cr77_entry54_red\red.jsonl:239`。
- benchmarks/cr77_entry54/player.py / blue：unchanged；原版 `experiments\20261129_234120_response319_baseline_holdA\005_cr77_entry54_blue\result.json:1`，候选 `experiments\20261129_235100_response319_profile_holdA\005_cr77_entry54_blue\result.json:1`。
  - 帧 239.0s：{'t': 239.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 19.0, 'from_aspect': 57.77880421984665, 'to_aspect': 111.23885070044895}；`experiments\20261129_235100_response319_profile_holdA\005_cr77_entry54_blue\blue.jsonl:239`。
- experiments/reply88/long67support55/player.py / blue：unchanged；原版 `experiments\20261129_234120_response319_baseline_holdA\007_long67support55_blue\result.json:1`，候选 `experiments\20261129_235100_response319_profile_holdA\007_long67support55_blue\result.json:1`。
  - 帧 204.0s：{'t': 204.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_2', 'elapsed': 16.0, 'from_aspect': 29.959055654514486, 'to_aspect': 114.79761213301036}；`experiments\20261129_235100_response319_profile_holdA\007_long67support55_blue\blue.jsonl:204`。
  - 帧 313.0s：{'t': 313.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_1', 'elapsed': 13.0, 'from_aspect': 55.46224611770171, 'to_aspect': 113.38866821575834}；`experiments\20261129_235100_response319_profile_holdA\007_long67support55_blue\blue.jsonl:313`。
- releases/SkateGuard_v3_6_0/player.py / red：unchanged；原版 `experiments\20261129_234120_response319_baseline_holdB\006_SkateGuard_v3_6_0_red\result.json:1`，候选 `experiments\20261129_235100_response319_profile_holdB\006_SkateGuard_v3_6_0_red\result.json:1`。
  - 帧 203.0s：{'t': 203.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_2', 'elapsed': 16.0, 'from_aspect': 30.082625456077267, 'to_aspect': 117.505800193086}；`experiments\20261129_235100_response319_profile_holdB\006_SkateGuard_v3_6_0_red\red.jsonl:203`。
  - 帧 295.0s：{'t': 295.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_1', 'elapsed': 17.0, 'from_aspect': 26.157037814045452, 'to_aspect': 115.47904458859097}；`experiments\20261129_235100_response319_profile_holdB\006_SkateGuard_v3_6_0_red\red.jsonl:295`。
- releases/SkateGuard_v3_6_0/player.py / blue：unchanged；原版 `experiments\20261129_234120_response319_baseline_holdB\007_SkateGuard_v3_6_0_blue\result.json:1`，候选 `experiments\20261129_235100_response319_profile_holdB\007_SkateGuard_v3_6_0_blue\result.json:1`。
  - 帧 202.0s：{'t': 202.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_2', 'elapsed': 16.0, 'from_aspect': 29.889548948162115, 'to_aspect': 116.64948666033014}；`experiments\20261129_235100_response319_profile_holdB\007_SkateGuard_v3_6_0_blue\blue.jsonl:202`。
  - 帧 297.0s：{'t': 297.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_1', 'elapsed': 17.0, 'from_aspect': 26.771230835032327, 'to_aspect': 116.13479346903301}；`experiments\20261129_235100_response319_profile_holdB\007_SkateGuard_v3_6_0_blue\blue.jsonl:297`。

## 结论边界

以上为本地实测，尚未测得候选平台 ELO，不能推断全部对手红蓝必胜或保证2:0。
双方场景/阵营/对手源码指纹一致，但仿真种子未受控。只记录条件级改善，不声称统计显著。
复现：运行 scripts/build_response319.py（仅在目标目录不存在时），scripts/evaluate.py（参数保存在各实验manifest），scripts/report_response319.py。

被拒绝分支的完整28条件结果（不能只看初筛）：
- response319：{'win': 12, 'draw': 16, 'loss': 0, 'error': 0} → {'win': 13, 'draw': 11, 'loss': 4, 'error': 0}，变化 {'unchanged': 23, 'improved': 1, 'regressed': 4}；完整证据 `validation/response319_comparison.json`。
- oblique319：{'win': 12, 'draw': 16, 'loss': 0, 'error': 0} → {'win': 12, 'draw': 16, 'loss': 0, 'error': 0}，变化 {'unchanged': 26, 'improved': 1, 'regressed': 1}；完整证据 `validation/oblique319_comparison.json`。

最终构建：依次 scripts/build_response319.py、scripts/build_oblique319.py、scripts/build_profile319.py（目标目录须不存在）；报告 scripts/report_response319.py --variant profile。
每个分支都从历史父版本复制，旧版本保持不变。新候选是否发布取决于 scripts/release_profile319.py 的完整条件检查。
