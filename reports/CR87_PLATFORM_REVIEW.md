# CR8.7 实战失败复盘

截图与新采集记录一致：Player 225，平台 ELO 1583.86，外战 17 胜 6 负 17 平，另两条自对局。
此前本地改善没有建立线上提升。不要继续用旧代理上的无败成绩代表线上强度。

## 阵营与样本

阵营统计：`{'red': {'draw': 9, 'win': 9, 'loss': 2}, 'blue': {'loss': 4, 'draw': 8, 'win': 8}}`。
本批共下载 44 条记录，含两条新增 CR8.6；42 份回放共 39 条规范化轨迹，含自对局和 CR8.6，不能直接称为 CR8.7 外战独立样本数。
两场无回放 10873、10867 为对手进程退出获胜。平台原战绩保留；扣除此类故障记录后是 15 胜 6 负 17 平。
六场败局 API fault_note 均为空，不能归因于本机 Docker 或平台异常判负。后端 eval_2991/backend.log 第 2—3 行是两次选手退出，第 4 行是任务完成统计，不是无故障证明。

## 全部败局

| 对局 | 对手 | 阵营 | 我方:对手 | 首次观察到零弹时刻 |
|---|---|---|---|---|
| 10888 | v7-hold48-nopressure | blue | 0:2 | {'blue_1': {'time': 395.0, 'line': 2608}, 'blue_2': {'time': 344.0, 'line': 2167}} |
| 10878 | v9.31-Player | blue | 1:2 | {'blue_1': {'time': 637.0, 'line': 3711}, 'blue_2': {'time': 432.0, 'line': 2649}} |
| 10876 | v6-hold48-veto | blue | 1:2 | {'blue_1': {'time': 371.0, 'line': 2296}, 'blue_2': {'time': 456.0, 'line': 2956}} |
| 10856 | v9.48-Player | blue | 1:2 | {'blue_1': {'time': 592.0, 'line': 3369}, 'blue_2': None} |
| 10853 | v6-hold48-veto | red | 1:2 | {'red_1': {'time': 475.0, 'line': 2948}, 'red_2': None} |
| 10850 | v5-hold48 | red | 1:2 | {'red_1': {'time': 455.0, 'line': 2853}, 'red_2': None} |

## 10888：已确认现象与待验证原因

CR8.7 执蓝 0:2。下表只记录回放可见的发射与导弹存续，不推断具体命中归属。

| 发射机 | 目标 | 帧/秒 | 距离 km | 原始日志行 |
|---|---|---:|---:|---|
| blue_2 | red_2 | 171.0 | 59.12 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:865 |
| blue_1 | red_2 | 184.0 | 59.83 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:942 |
| blue_2 | red_1 | 211.0 | 51.28 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:1134 |
| red_1 | blue_2 | 214.0 | 49.36 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:1153 |
| blue_1 | red_2 | 283.0 | 51.7 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:1696 |
| blue_1 | red_2 | 301.0 | 43.93 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:1805 |
| red_2 | blue_1 | 308.0 | 40.67 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:1852 |
| blue_2 | red_1 | 326.0 | 50.95 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:2001 |
| red_1 | blue_2 | 333.0 | 46.48 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:2058 |
| blue_2 | red_1 | 344.0 | 40.51 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:2169 |
| blue_1 | red_2 | 395.0 | 51.16 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:2609 |
| red_2 | blue_1 | 403.0 | 46.06 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:2659 |
| red_2 | blue_1 | 598.0 | 41.48 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:3738 |
| red_2 | blue_1 | 616.0 | 37.73 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:3847 |
| red_1 | blue_1 | 651.0 | 26.98 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:4090 |
| red_1 | blue_2 | 669.0 | 51.04 | incoming/latest_platform_20261129_200200/match_10888/replay.acmi:4231 |

已确认：我方 8 次发射均在第 395 秒之前；对手有后续发射发生在 598、616、651、669 秒。我方两架飞机末段样本为零弹，机动包含持续 EXTEND 与转向。
假设：约 51 km 的后续弹消耗使对手能保留弹药进入末段。不能据此声称所有败局由耗弹导致；10856 等场次还存在未打完弹即失去飞机样本的情况。
检查：独立实验分支只限制已发两枚、余弹不超过两枚时的 >45 km 发射；不改变首轮、支持、防御或开局。新建延迟发射/48 秒支持压力代理用于诊断，明确不是线上对手源码或等价复刻。
结果：本地对照尚在运行，不能提前称为升级或发布新提交包。

## 与旧版本的相同对手 ID + 阵营条件

- CR8.1 → CR8.7：0 个共同条件；旧版 {}，CR8.7 {}。种子未控制。
- CR8.4 → CR8.7：0 个共同条件；旧版 {}，CR8.7 {}。种子未控制。
- CR8.6 → CR8.7：40 个共同条件；旧版 {'win': 18, 'draw': 16, 'loss': 6}，CR8.7 {'loss': 6, 'win': 17, 'draw': 17}。种子未控制。

完整逐帧引用、全部胜平负和比较明细见 validation/cr87_platform_evidence.json；原始 metadata 保持不变。
