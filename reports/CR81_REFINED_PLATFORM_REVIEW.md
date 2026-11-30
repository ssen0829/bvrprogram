# 8.1 小改版上线复盘

快照：incoming\latest_platform_20261129_223904
Player 235「我已出舱感觉良好」，ELO 1573.52，评测进度 16/42。
外战 {'win': 7, 'draw': 4, 'loss': 3}；阵营 {'red': {'win': 2, 'loss': 3, 'draw': 2}, 'blue': {'draw': 2, 'win': 5}}；另有两条自对局。
截图及上下文将其关联到小改版，但平台 API 未暴露上传包哈希，因此不将源码身份标为字节核验通过。

## 全部败局

| 对局 | 对手 | 阵营 | 我方:对手 | 故障说明 |
|---|---|---|---|---|
| 11266 | u2.2 | red | 1:2 | None |
| 11264 | v6-hold48-veto | red | 1:2 | None |
| 11258 | 第四次提交v5 | red | 1:2 | None |

## 对局 11266：u2.2

| 发射机 | 目标 | 帧秒 | 雷达记录距离 km | 原始日志行 |
|---|---|---:|---:|---|
| red_2 | blue_2 | 158.0 | 58.82 | incoming\latest_platform_20261129_223904\match_11266\replay.acmi:798 |
| red_2 | blue_1 | 199.0 | 51.23 | incoming\latest_platform_20261129_223904\match_11266\replay.acmi:1045 |
| red_1 | blue_1 | 214.0 | 59.52 | incoming\latest_platform_20261129_223904\match_11266\replay.acmi:1148 |
| red_2 | blue_1 | 217.0 | 40.95 | incoming\latest_platform_20261129_223904\match_11266\replay.acmi:1176 |
| red_2 | blue_2 | 260.0 | 47.85 | incoming\latest_platform_20261129_223904\match_11266\replay.acmi:1538 |
| red_1 | blue_2 | 269.0 | 51.89 | incoming\latest_platform_20261129_223904\match_11266\replay.acmi:1616 |
| red_1 | blue_1 | 326.0 | 52.22 | incoming\latest_platform_20261129_223904\match_11266\replay.acmi:2056 |
| red_1 | blue_2 | 375.0 | 45.02 | incoming\latest_platform_20261129_223904\match_11266\replay.acmi:2367 |
| blue_1 | red_1 | 585.0 | 41.83 | incoming\latest_platform_20261129_223904\match_11266\replay.acmi:3491 |

飞机末次记录与剩余弹药：`{'red_1': {'last_seen_s': 636.0, 'last_ammo': '0.0', 'first_zero_ammo_s': 375.0, 'maneuvers': {'NONE': 1, 'CLIMB_POSITION': 3, 'FAST_APPROACH': 299, 'CRANK_SUPPORT': 96, 'EXTEND': 237}}, 'red_2': {'last_seen_s': 721.0, 'last_ammo': '0.0', 'first_zero_ammo_s': 260.0, 'maneuvers': {'NONE': 1, 'CLIMB_POSITION': 3, 'FAST_APPROACH': 190, 'CRANK_SUPPORT': 90, 'EXTEND': 437}}, 'blue_1': {'last_seen_s': 721.0, 'last_ammo': '3.0', 'first_zero_ammo_s': None, 'maneuvers': {'NONE': 1, 'CLIMB_POSITION': 3, 'FAST_APPROACH': 511, 'EXTEND': 137, 'ZONE_RESET': 46, 'CRANK_SUPPORT': 23}}, 'blue_2': {'last_seen_s': 721.0, 'last_ammo': '4.0', 'first_zero_ammo_s': None, 'maneuvers': {'NONE': 1, 'CLIMB_POSITION': 3, 'FAST_APPROACH': 425, 'EXTEND': 201, 'ZONE_RESET': 71, 'CRANK_SUPPORT': 20}}}`。

## 对局 11264：v6-hold48-veto

| 发射机 | 目标 | 帧秒 | 雷达记录距离 km | 原始日志行 |
|---|---|---:|---:|---|
| blue_2 | red_2 | 159.0 | 60.7 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:805 |
| red_2 | blue_2 | 161.0 | 59.38 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:815 |
| red_1 | blue_1 | 220.0 | 59.33 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:1227 |
| blue_1 | red_1 | 221.0 | 58.71 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:1239 |
| red_2 | blue_2 | 301.0 | 51.33 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:1778 |
| red_1 | blue_2 | 306.0 | 47.07 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:1807 |
| blue_2 | red_1 | 310.0 | 44.67 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:1840 |
| red_2 | blue_1 | 332.0 | 51.17 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:2014 |
| red_2 | blue_1 | 350.0 | 41.7 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:2177 |
| red_1 | blue_2 | 394.0 | 49.39 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:2521 |
| red_1 | blue_2 | 412.0 | 42.44 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:2661 |
| blue_2 | red_1 | 598.0 | 49.49 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:3737 |
| blue_2 | red_1 | 616.0 | 40.53 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:3846 |
| blue_1 | red_1 | 684.0 | 25.93 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:4302 |
| blue_1 | red_1 | 702.0 | 22.19 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:4413 |
| blue_1 | red_2 | 720.0 | 43.53 | incoming\latest_platform_20261129_223904\match_11264\replay.acmi:4512 |

飞机末次记录与剩余弹药：`{'red_1': {'last_seen_s': 709.0, 'last_ammo': '0.0', 'first_zero_ammo_s': 412.0, 'maneuvers': {'NONE': 1, 'CLIMB_POSITION': 3, 'FAST_APPROACH': 259, 'CRANK_SUPPORT': 47, 'EXTEND': 373, 'ZONE_RESET': 26}}, 'red_2': {'last_seen_s': 721.0, 'last_ammo': '0.0', 'first_zero_ammo_s': 350.0, 'maneuvers': {'NONE': 1, 'CLIMB_POSITION': 3, 'FAST_APPROACH': 215, 'EXTEND': 412, 'ZONE_RESET': 24, 'CRANK_SUPPORT': 66}}, 'blue_1': {'last_seen_s': 721.0, 'last_ammo': '0.0', 'first_zero_ammo_s': 720.0, 'maneuvers': {'NONE': 1, 'CLIMB_POSITION': 3, 'OFFSET_APPROACH': 31, 'FAST_APPROACH': 506, 'EXTEND': 136, 'ZONE_RESET': 44}}, 'blue_2': {'last_seen_s': 721.0, 'last_ammo': '0.0', 'first_zero_ammo_s': 616.0, 'maneuvers': {'NONE': 1, 'CLIMB_POSITION': 3, 'OFFSET_APPROACH': 31, 'FAST_APPROACH': 334, 'CRANK_SUPPORT': 2, 'EXTEND': 275, 'ZONE_RESET': 75}}}`。

## 对局 11258：第四次提交v5

| 发射机 | 目标 | 帧秒 | 雷达记录距离 km | 原始日志行 |
|---|---|---:|---:|---|
| red_2 | blue_2 | 161.0 | 59.38 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:813 |
| red_2 | blue_1 | 202.0 | 51.08 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:1060 |
| blue_1 | red_2 | 208.0 | 47.25 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:1104 |
| red_1 | blue_2 | 262.0 | 56.96 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:1507 |
| red_1 | blue_1 | 299.0 | 42.52 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:1740 |
| blue_1 | red_1 | 303.0 | 40.24 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:1771 |
| red_2 | blue_1 | 311.0 | 51.08 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:1834 |
| red_2 | blue_2 | 390.0 | 51.58 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:2410 |
| red_1 | blue_2 | 398.0 | 51.02 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:2457 |
| blue_2 | red_1 | 403.0 | 47.72 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:2497 |
| blue_1 | red_2 | 416.0 | 32.72 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:2600 |
| red_1 | blue_1 | 490.0 | 51.81 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:3085 |
| blue_2 | red_1 | 598.0 | 50.96 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:3587 |
| blue_2 | red_1 | 616.0 | 50.18 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:3678 |
| blue_2 | red_1 | 634.0 | 49.52 | incoming\latest_platform_20261129_223904\match_11258\replay.acmi:3787 |

飞机末次记录与剩余弹药：`{'red_1': {'last_seen_s': 721.0, 'last_ammo': '0.0', 'first_zero_ammo_s': 490.0, 'maneuvers': {'NONE': 1, 'CLIMB_POSITION': 3, 'FAST_APPROACH': 298, 'CRANK_SUPPORT': 57, 'EXTEND': 319, 'ZONE_RESET': 43}}, 'red_2': {'last_seen_s': 451.0, 'last_ammo': '0.0', 'first_zero_ammo_s': 390.0, 'maneuvers': {'NONE': 1, 'CLIMB_POSITION': 3, 'FAST_APPROACH': 259, 'CRANK_SUPPORT': 78, 'EXTEND': 90, 'ZONE_RESET': 20}}, 'blue_1': {'last_seen_s': 721.0, 'last_ammo': '1.0', 'first_zero_ammo_s': None, 'maneuvers': {'NONE': 1, 'CLIMB_POSITION': 3, 'OFFSET_APPROACH': 31, 'FAST_APPROACH': 369, 'EXTEND': 185, 'ZONE_RESET': 67, 'BEAM_DEFEND': 7, 'CRANK_SUPPORT': 16, 'DESCEND_ACCELERATE': 42}}, 'blue_2': {'last_seen_s': 721.0, 'last_ammo': '0.0', 'first_zero_ammo_s': 634.0, 'maneuvers': {'NONE': 1, 'CLIMB_POSITION': 3, 'OFFSET_APPROACH': 31, 'FAST_APPROACH': 382, 'EXTEND': 246, 'ZONE_RESET': 58}}}`。

## 证据边界

16 份回放解析后 14 条不同轨迹（含自对局），重复组 [[11263, 11259], [11244, 11242]]。
下载日志接口可用不代表拿到了 Player 逐帧决策。ACMI 消失不能直接判定命中或具体杀伤归属。
当前首轮未完成；红蓝成绩差异支持检查交战几何，但不能证明阵营代码存在错误。
本地 24 局的收益没有建立平台收益；后续候选仍需同组对照，并保留退步场次。
