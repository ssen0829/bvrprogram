# CR8.2 最新对抗与新榜首复盘

查询快照时间：2026-11-29T00:51:04+08:00。
累计 134 条 CR8.2 记录：{'win': 68, 'draw': 25, 'loss': 39, 'self': 2}；新增下载 16 场，全部原始回放通过字节数和 SHA256 校验。
累计只有 58 条独立规范化轨迹（含自对局），新增下载自身只有 8 条独立轨迹。
截图中的排名和 ELO 是另一时间点的快照，不与本次接口统计混合。

## 对第一组-5.0.11（Player ID 140）

| Match ID | 我方阵营 | 我方:对手 | 结果 | 相同轨迹 |
|---|---|---|---|---|
| 8383 | blue | 0:1 | loss | [8362, 8346, 8339, 8332] |
| 8375 | red | 0:2 | loss | [8358, 8342, 8335] |
| 8362 | blue | 0:1 | loss | [8383, 8346, 8339, 8332] |
| 8358 | red | 0:2 | loss | [8375, 8342, 8335] |
| 8346 | blue | 0:1 | loss | [8383, 8362, 8339, 8332] |
| 8342 | red | 0:2 | loss | [8375, 8358, 8335] |
| 8339 | blue | 0:1 | loss | [8383, 8362, 8346, 8332] |
| 8335 | red | 0:2 | loss | [8375, 8358, 8342] |
| 8332 | blue | 0:1 | loss | [8383, 8362, 8346, 8339] |

以上 9 条记录只有 2 条独立轨迹，重复场次不能当作独立样本。

## 逐帧证据（ACMI 记录行）

### Match 8342，我方 red

原始文件：`incoming\cr82_latest_review\match_8342\replay.acmi`。
我方最后飞机样本（行号，帧秒，余弹）：`{'red_1': (2724, 475.0, '1.0'), 'red_2': (1753, 297.0, '2.0')}`。

| 行号 | 帧秒 | 发射机 | 目标 | 首次样本距离 km |
|---|---|---|---|---|
| 818 | 162.0 | red_2 | blue_2 | 55.29 |
| 1288 | 241.0 | red_2 | blue_1 | 45.19 |
| 1302 | 243.0 | blue_1 | red_2 | 43.84 |
| 1327 | 247.0 | red_1 | blue_1 | 55.02 |
| 1632 | 285.0 | red_1 | blue_2 | 44.17 |
| 1638 | 285.0 | blue_2 | red_1 | 44.19 |
| 2365 | 414.0 | red_1 | blue_2 | 45.57 |
| 2397 | 420.0 | blue_1 | red_1 | 44.40 |

机动切换（行号，帧秒，飞机，沿用源码阶段/机动名）：
`[(11, 1.0, 'red_1', 'NONE'), (12, 1.0, 'red_2', 'NONE'), (13, 1.0, 'blue_1', 'NONE'), (14, 1.0, 'blue_2', 'NONE'), (16, 2.0, 'red_1', 'CLIMB_POSITION'), (17, 2.0, 'red_2', 'CLIMB_POSITION'), (18, 2.0, 'blue_1', 'ZONE_RESET'), (19, 2.0, 'blue_2', 'ZONE_RESET'), (31, 5.0, 'red_1', 'FAST_APPROACH'), (32, 5.0, 'red_2', 'FAST_APPROACH'), (33, 5.0, 'blue_1', 'CRANK_SUPPORT'), (34, 5.0, 'blue_2', 'FAST_APPROACH'), (823, 163.0, 'red_2', 'CRANK_SUPPORT'), (825, 163.0, 'blue_1', 'FAST_APPROACH'), (826, 163.0, 'blue_2', 'EXTEND'), (1027, 197.0, 'red_2', 'FAST_APPROACH'), (1269, 237.0, 'blue_2', 'ZONE_RESET'), (1283, 240.0, 'blue_1', 'DIRECT_APPROACH'), (1289, 241.0, 'blue_1', 'FAST_APPROACH'), (1293, 242.0, 'red_2', 'CRANK_SUPPORT'), (1295, 242.0, 'blue_1', 'EXTEND'), (1306, 244.0, 'red_2', 'EXTEND'), (1334, 248.0, 'red_1', 'CRANK_SUPPORT'), (1420, 258.0, 'blue_2', 'FAST_APPROACH'), (1606, 282.0, 'red_1', 'FAST_APPROACH'), (1612, 282.0, 'blue_2', 'DIRECT_APPROACH'), (1620, 283.0, 'blue_2', 'FAST_APPROACH'), (1640, 286.0, 'red_1', 'EXTEND'), (1647, 286.0, 'blue_2', 'EXTEND'), (1945, 322.0, 'blue_1', 'ZONE_RESET'), (2063, 342.0, 'red_1', 'ZONE_RESET'), (2101, 348.0, 'blue_2', 'ZONE_RESET'), (2113, 351.0, 'blue_1', 'FAST_APPROACH'), (2172, 366.0, 'red_1', 'FAST_APPROACH'), (2202, 373.0, 'blue_2', 'CRANK_SUPPORT'), (2369, 415.0, 'red_1', 'CRANK_SUPPORT'), (2372, 415.0, 'blue_2', 'EXTEND'), (2381, 417.0, 'blue_1', 'DIRECT_APPROACH'), (2386, 418.0, 'blue_1', 'FAST_APPROACH'), (2400, 421.0, 'red_1', 'EXTEND'), (2402, 421.0, 'blue_1', 'EXTEND'), (2582, 451.0, 'blue_1', 'ZONE_RESET')]`

### Match 8339，我方 blue

原始文件：`incoming\cr82_latest_review\match_8339\replay.acmi`。
我方最后飞机样本（行号，帧秒，余弹）：`{'blue_1': (3049, 556.0, '1.0'), 'blue_2': (1677, 291.0, '2.0')}`。

| 行号 | 帧秒 | 发射机 | 目标 | 首次样本距离 km |
|---|---|---|---|---|
| 935 | 185.0 | blue_2 | red_1 | 55.33 |
| 1155 | 222.0 | red_2 | blue_2 | 44.45 |
| 1166 | 223.0 | blue_2 | red_2 | 43.84 |
| 1714 | 299.0 | blue_1 | red_1 | 55.39 |
| 1802 | 317.0 | red_1 | blue_1 | 44.90 |
| 1824 | 320.0 | blue_1 | red_1 | 43.81 |
| 2233 | 392.0 | red_2 | blue_1 | 41.17 |
| 2724 | 500.0 | blue_1 | red_2 | 45.60 |
| 2777 | 511.0 | red_1 | blue_1 | 41.49 |

机动切换（行号，帧秒，飞机，沿用源码阶段/机动名）：
`[(11, 1.0, 'red_1', 'NONE'), (12, 1.0, 'red_2', 'NONE'), (13, 1.0, 'blue_1', 'NONE'), (14, 1.0, 'blue_2', 'NONE'), (16, 2.0, 'red_1', 'ZONE_RESET'), (17, 2.0, 'red_2', 'ZONE_RESET'), (18, 2.0, 'blue_1', 'CLIMB_POSITION'), (19, 2.0, 'blue_2', 'CLIMB_POSITION'), (31, 5.0, 'red_1', 'FAST_APPROACH'), (32, 5.0, 'red_2', 'CRANK_SUPPORT'), (33, 5.0, 'blue_1', 'FAST_APPROACH'), (34, 5.0, 'blue_2', 'FAST_APPROACH'), (937, 186.0, 'red_1', 'EXTEND'), (938, 186.0, 'red_2', 'FAST_APPROACH'), (940, 186.0, 'blue_2', 'CRANK_SUPPORT'), (1136, 219.0, 'red_2', 'DIRECT_APPROACH'), (1142, 220.0, 'red_2', 'FAST_APPROACH'), (1144, 220.0, 'blue_2', 'FAST_APPROACH'), (1161, 223.0, 'red_2', 'EXTEND'), (1164, 223.0, 'blue_2', 'EXTEND'), (1456, 260.0, 'red_1', 'ZONE_RESET'), (1624, 284.0, 'red_1', 'FAST_APPROACH'), (1688, 293.0, 'red_2', 'ZONE_RESET'), (1716, 300.0, 'red_1', 'EXTEND'), (1718, 300.0, 'blue_1', 'CRANK_SUPPORT'), (1787, 314.0, 'red_2', 'FAST_APPROACH'), (1810, 318.0, 'blue_1', 'EXTEND'), (2135, 368.0, 'red_1', 'ZONE_RESET'), (2145, 370.0, 'blue_1', 'ZONE_RESET'), (2220, 389.0, 'red_2', 'DIRECT_APPROACH'), (2224, 390.0, 'red_2', 'FAST_APPROACH'), (2231, 392.0, 'red_1', 'CRANK_SUPPORT'), (2236, 393.0, 'red_1', 'FAST_APPROACH'), (2237, 393.0, 'red_2', 'EXTEND'), (2239, 393.0, 'blue_1', 'EXTEND'), (2387, 423.0, 'red_2', 'CRANK_SUPPORT'), (2412, 428.0, 'red_2', 'ZONE_RESET'), (2494, 444.0, 'blue_1', 'ZONE_RESET'), (2562, 460.0, 'red_2', 'CRANK_SUPPORT'), (2595, 468.0, 'blue_1', 'FAST_APPROACH'), (2727, 501.0, 'red_2', 'EXTEND'), (2728, 501.0, 'blue_1', 'CRANK_SUPPORT'), (2761, 508.0, 'red_1', 'DIRECT_APPROACH'), (2766, 509.0, 'red_1', 'FAST_APPROACH'), (2782, 512.0, 'red_1', 'EXTEND'), (2785, 512.0, 'blue_1', 'EXTEND'), (2962, 542.0, 'red_1', 'ZONE_RESET')]`

## 事实与待验证假设

- 已确认：对方首轮对我方导弹使用 EXTEND，在后续接近中于约 41–45 km 出现导弹；我方部分飞机仍有余弹时轨迹结束。
- 待验证：对方是否使用协同诱导/轮换进攻；我方过长支援、对退却目标的发射或防御还击门控是否降低了反击机会。仅凭机动切换不能证明内部策略。
- 未确认：具体雷达锁定丢失、命中判定异常、超时或异常退出。原始 ACMI 和 HTTP 403 无法提供这些证据。
- 3.8 候选本地 14 场为 10 胜 3 平 1 负，基线 9 胜 4 平 1 负；尚未在平台与此榜首交战，不能声称已解决。
- 日志接口权限不足如实保留 unavailable，不做绕过。可访问列表缺少其他队伍互相对战记录，未混用其他版本或虚构补齐。

## 文件与复现

新增原始文件：`incoming/cr83_iteration/match_<id>/`。此前文件分布在 `incoming/cr82_review/` 与 `incoming/cr82_latest_review/`。
逐场身份、比分、平台 ELO、原始文件路径、SHA256、重复关系和日志缺失：`incoming/cr83_iteration/manifest.json`。
```powershell
D:\python312d\python.exe scripts/review_cr84_evidence.py
```
