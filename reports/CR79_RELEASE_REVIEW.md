# CR7.9 / SkateGuard 3.5 评测与复盘

用户最新榜单：CR7.8 第 19 名，ELO 1691，37 胜 / 13 负 / 24 平。新版本尚无平台成绩。

## 交付及策略

`dist/CR7.9.zip`，建议命名 CR7.9。来源为冻结的 CR7.8，选中 reserve66。
保留 66 km 首轮迎头压制；补射迎头/横向/背离距离为 48/44/28 km，最后一枚机载弹最多 40 km。
同目标全队最多一枚已确认在空弹；保留 45 s 同目标间隔、待确认窗口、本机雷达约束和完整防御。
未改官方物理、观测权限、击中判定、计分或终局规则。未上传 Player 或创建平台对局。

## 同条件比较与适用范围

双方均采用相同场景、同一对手源码、红蓝各一场，每场新建容器；不保证 mission 随机种子相同。
| 组别 | 有效局 | 错误 | 胜/平/负 | 固定同分 ELO 代理均值 |
|---|---:|---:|---|---:|
| 7.8 可比组 | 12 | 0 | 10/2/0 | 15.33 |
| 7.9 可比组 | 12 | 0 | 10/2/0 | 14.67 |
| 选中候选全部筛选 | 14 | 0 | 12/2/0 | 16.00 |
| 最终目录复核 | 4 | 0 | 2/2/0 | 12.00 |

可比组两版均为 10 胜 2 平，本轮没有证明对全部对手的胜率提高；代理积分也不等于平台 ELO。
选择依据是对 7.8 的直接红蓝对抗均 2:0，并在正式目录复测重现；对慢开火压力对手获胜更快。
代价：entry54 执红从 2:0 变为 1:0，Wall 执红也从 2:0 变为 1:0；guardian 仍两平。
因此这是针对弹药空耗的候选改进，不能据此承诺前三或第一。

## 完整比分

| 对手 | 阵营 | 7.8 | 7.9 | 7.9 证据目录 |
|---|---|---|---|---|
| releases/SkateGuard_v3_4_0/player.py | red | 直接对抗 | 2:0 | `experiments/20261128_225710_cr79_reserve/000_SkateGuard_v3_4_0_red` |
| releases/SkateGuard_v3_4_0/player.py | blue | 直接对抗 | 2:0 | `experiments/20261128_225710_cr79_reserve/001_SkateGuard_v3_4_0_blue` |
| benchmarks/cr77_guardian/player.py | red | 2:2 | 2:2 | `experiments/20261128_225710_cr79_reserve/002_cr77_guardian_red` |
| benchmarks/cr77_guardian/player.py | blue | 2:2 | 2:2 | `experiments/20261128_225710_cr79_reserve/003_cr77_guardian_blue` |
| experiments/cr79/late48/player.py | red | 2:1 | 2:0 | `experiments/20261128_225710_cr79_reserve/004_late48_red` |
| experiments/cr79/late48/player.py | blue | 2:1 | 1:0 | `experiments/20261128_225710_cr79_reserve/005_late48_blue` |
| releases/SkateGuard_v3_2_0/player.py | red | 2:1 | 2:1 | `experiments/20261128_225950_cr79_reserve_broad/000_SkateGuard_v3_2_0_red` |
| releases/SkateGuard_v3_2_0/player.py | blue | 2:1 | 2:1 | `experiments/20261128_225950_cr79_reserve_broad/001_SkateGuard_v3_2_0_blue` |
| benchmarks/cr77_entry54/player.py | red | 2:0 | 1:0 | `experiments/20261128_225950_cr79_reserve_broad/002_cr77_entry54_red` |
| benchmarks/cr77_entry54/player.py | blue | 2:0 | 2:0 | `experiments/20261128_225950_cr79_reserve_broad/003_cr77_entry54_blue` |
| grind | red | 1:0 | 1:0 | `experiments/20261128_225950_cr79_reserve_broad/004_grind_red` |
| grind | blue | 1:0 | 1:0 | `experiments/20261128_225950_cr79_reserve_broad/005_grind_blue` |
| wall | red | 2:0 | 1:0 | `experiments/20261128_225950_cr79_reserve_broad/006_wall_bt_red` |
| wall | blue | 1:0 | 1:0 | `experiments/20261128_225950_cr79_reserve_broad/007_wall_bt_blue` |

## 平台证据：事实与假设

原始证据包记录 70 场（64 条不同轨迹）、40 场日志可用、30 场日志 403；同名不同 ID 的 v10 没有混入。
已确认：以下原始 ACMI 行显示多轮较远距离开火，及对手后段较近距离开火。
待验证：收紧补射是否能在真实平台减少后段失利；没有用本地代理冒充平台对手。
ACMI 不包含逐帧本机雷达及内部武器门控，不能把轨迹接近或消失直接当作命中原因。

| 对局 | 时间/帧(s) | 发射方 | 目标 | 距离(km) | 原始行 |
|---|---:|---|---|---:|---|
| 7458 | 152 | blue_2 | red_2 | 63.4 | [770](../incoming/cr78_review/match_7458/replay.acmi#L770) |
| 7458 | 180 | blue_1 | red_2 | 63.8 | [937](../incoming/cr78_review/match_7458/replay.acmi#L937) |
| 7458 | 195 | blue_2 | red_1 | 51.3 | [1045](../incoming/cr78_review/match_7458/replay.acmi#L1045) |
| 7458 | 414 | blue_1 | red_2 | 51.0 | [2609](../incoming/cr78_review/match_7458/replay.acmi#L2609) |
| 7458 | 429 | blue_2 | red_2 | 51.6 | [2711](../incoming/cr78_review/match_7458/replay.acmi#L2711) |
| 7458 | 446 | red_1 | blue_2 | 47.1 | [2842](../incoming/cr78_review/match_7458/replay.acmi#L2842) |
| 7458 | 535 | blue_1 | red_1 | 51.3 | [3438](../incoming/cr78_review/match_7458/replay.acmi#L3438) |
| 6654 | 151 | blue_2 | red_2 | 63.1 | [765](../incoming/cr78_review/match_6654/replay.acmi#L765) |
| 6654 | 199 | blue_2 | red_1 | 51.3 | [1054](../incoming/cr78_review/match_6654/replay.acmi#L1054) |
| 6654 | 514 | blue_1 | red_1 | 46.7 | [3085](../incoming/cr78_review/match_6654/replay.acmi#L3085) |
| 6654 | 584 | red_2 | blue_1 | 32.4 | [3492](../incoming/cr78_review/match_6654/replay.acmi#L3492) |
| 6654 | 587 | red_2 | blue_1 | 31.8 | [3511](../incoming/cr78_review/match_6654/replay.acmi#L3511) |
| 6654 | 590 | red_2 | blue_1 | 31.1 | [3533](../incoming/cr78_review/match_6654/replay.acmi#L3533) |
| 6645 | 178 | blue_1 | red_2 | 63.1 | [899](../incoming/cr78_review/match_6645/replay.acmi#L899) |
| 6645 | 178 | blue_2 | red_1 | 63.0 | [901](../incoming/cr78_review/match_6645/replay.acmi#L901) |
| 6645 | 407 | red_1 | blue_2 | 40.4 | [2559](../incoming/cr78_review/match_6645/replay.acmi#L2559) |
| 6645 | 441 | blue_1 | red_2 | 43.9 | [2801](../incoming/cr78_review/match_6645/replay.acmi#L2801) |
| 6630 | 173 | blue_1 | red_2 | 63.4 | [874](../incoming/cr78_review/match_6630/replay.acmi#L874) |
| 6630 | 173 | blue_2 | red_1 | 63.4 | [876](../incoming/cr78_review/match_6630/replay.acmi#L876) |
| 6630 | 503 | blue_2 | red_2 | 47.6 | [3153](../incoming/cr78_review/match_6630/replay.acmi#L3153) |
| 6630 | 525 | red_1 | blue_2 | 32.6 | [3283](../incoming/cr78_review/match_6630/replay.acmi#L3283) |

## 所有尝试，包括未选方案

| 实验 | 有效 | 错误 | 胜/平/负 |
|---|---:|---:|---|
| cr79_balanced | 6 | 0 | 3/1/2 |
| cr79_hybrid | 6 | 0 | 1/3/2 |
| cr79_reserve | 6 | 0 | 4/2/0 |
| cr79_reserve_broad | 8 | 0 | 8/0/0 |
| cr79_baseline | 4 | 0 | 2/2/0 |
| cr79_baseline_broad | 8 | 0 | 8/0/0 |
| cr79_release | 4 | 0 | 2/2/0 |
| cr79_terminal | 8 | 0 | 5/2/1 |

balanced60、hybrid66 放宽防御后均输给 7.8，未进入发布。terminal66 的较宽近距覆盖也保留完整结果，未进入发布。

## 回归与包验证

32 项通过、1 项旧策略专用检查跳过。新回归中的 51 km 补射、末弹 46 km 使用、远距重复覆盖三项在 7.8 上均产生预期断言失败。
ZIP CRC 正常，包中全部 Python 文件逐字节等于发布源码；解压到独立目录后验证了导入及红蓝动作契约。
1500 步双机合成观测性能：{"steps": 1500, "median_ms": 0.2832000609487295, "p99_ms": 0.6428000051528215, "max_ms": 1.0240001138299704, "note": "Synthetic two-jet observations; not a platform timeout guarantee."}。
包校验：{"path": "dist\\SkateGuard_v3_5_0.zip", "bytes": 39465, "sha256": "4f7266001d542c7661c309dfb4eee05873a7449896ab1c3f36a0f95a9bf376a2", "python_files": 12, "crc_ok": true, "all_sources_match": true}

复跑命令（项目 venv）:

```powershell
$python = ".\bvr-mission-20261126\.venv\Scripts\python.exe"
& $python scripts/audit_cr79.py
& $python scripts/evaluate.py --agent releases/SkateGuard_v3_5_0/player.py --opponents releases/SkateGuard_v3_4_0/player.py releases/SkateGuard_v3_2_0/player.py benchmarks/cr77_guardian/player.py benchmarks/cr77_entry54/player.py grind wall --repeats 1 --port 19977 --label cr79_recheck
```

逐场 JSON：`validation/cr79_comparison.json`；原始回放、帧日志和 hits/missed 事件保存在对应 experiments 目录。
