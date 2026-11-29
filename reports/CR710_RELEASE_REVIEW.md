# CR7.10 / SkateGuard 3.6：发布与完整对照

交付：`dist/CR8.1.zip`。选中 focus62；已完成代码修改、回归、独立容器对局与提交包校验。
这是针对 7.9 有弹未充分出手问题的实验版本，不宣称已证明平台更强或能进入前三。

## 改动与边界

- 优先选择本机当前雷达上可射击的目标，取消仅凭队友名义分配而长期保留目标的开火限制。
- 本机未确认发射与未转主动导弹的支援仍保留原目标，不能每帧切目标或重复排队。
- 首轮迎头 62 km、后续迎头 54 km、横向 46 km、背离 30 km；不再强制末弹等到 40 km。
- 全队同目标最多两枚已确认在空弹；待确认窗口 6 s。45 km 内同机同目标间隔 15 s，外侧仍 45 s。
- 官方接口文档建议按目标、余弹与间隔控制延迟请求，没有 45 秒硬性接口冷却；45 秒是原策略限制。
- 完整防御门限保留。更早脱离、远距侧切等候选实测退步，未冒充修复发布。
- 不按对手名、Player ID、阵营分支；未改官方场景、物理、命中、计分或终局，也未上传或创建平台对局。

## 平台基线：完整保留整轮

CR7.9 共 42 条记录，扣除 2 条自对局后为 {'draw': 11, 'win': 17, 'loss': 12}；42 场 ACMI 已下载至 incoming/cr79_review。
12 场败局的末次观测余弹见 `validation/cr79_full_losses.json`。例如 match 7745 只发一枚，两机最后还有 4/3 枚；7732、7754 对 v14 两机都剩 2 枚。
原始行引用见 [首批平台复盘](CR79_PLATFORM_INITIAL_REVIEW.md)。日志接口虽返回 ok，实际只有一行共享 backend 启动信息，不含 Player gate 或雷达决策。
已确认：末弹/覆盖/目标预留限制能在合成检查里挡住合法开火窗口。待验证：它们是否正是平台具体败局的内部触发原因；ACMI 缺少内部观测，不能直接定责。

## 所有已跑结果，不混入平台分数

| 组别 | 有效 | 错误 | 胜/平/负 | 固定同分 ELO 代理均值 |
|---|---:|---:|---|---:|
| 7.9 可比组 | 12 | 0 | 10/2/0 | 14.67 |
| 7.10 可比组 | 12 | 0 | 8/4/0 | 13.33 |
| 选中候选全部筛选 | 14 | 0 | 8/6/0 | 11.43 |
| 正式目录复核 | 4 | 0 | 1/3/0 | 4.00 |

重要限制：相同 12 个可比条件下，7.9 为 10 胜 2 平，7.10 为 8 胜 4 平；代理积分均值也没有提高。
发布依据是覆盖与末弹限制的实际行为更改、所有选中条件零负及若干对手改善，不能把它说成总体实力已经提高。
变化：entry54 执红与 Wall 红蓝从 1:0 提高到 2:0，guardian 执红从 2:2 变为 2:1；但对 7.6 的两胜变成两平，late48 执红也从赢变平。
对 7.9 本身两场均 2:2，正式目录重复一致；没有宣称赢过 7.9。
所有本地对手都只有同一任务场景下的红蓝各一局；重复轨迹不能当独立样本。不具备 v14 等平台对手源码，未伪称复现或战胜它们。

## 选中版本逐场比分

| 对手 | 阵营 | 7.9 对照 | 7.10 | 证据目录 |
|---|---|---|---|---|
| releases/SkateGuard_v3_5_0/player.py | red | 直接对抗 | 2:2 | `experiments/20261128_232807_cr710_focus62/000_SkateGuard_v3_5_0_red` |
| releases/SkateGuard_v3_5_0/player.py | blue | 直接对抗 | 2:2 | `experiments/20261128_232807_cr710_focus62/001_SkateGuard_v3_5_0_blue` |
| releases/SkateGuard_v3_2_0/player.py | red | 2:1 | 1:1 | `experiments/20261128_232807_cr710_focus62/002_SkateGuard_v3_2_0_red` |
| releases/SkateGuard_v3_2_0/player.py | blue | 2:1 | 1:1 | `experiments/20261128_232807_cr710_focus62/003_SkateGuard_v3_2_0_blue` |
| benchmarks/cr77_guardian/player.py | red | 2:2 | 2:1 | `experiments/20261128_232807_cr710_focus62/004_cr77_guardian_red` |
| benchmarks/cr77_guardian/player.py | blue | 2:2 | 2:2 | `experiments/20261128_232807_cr710_focus62/005_cr77_guardian_blue` |
| experiments/cr79/late48/player.py | red | 2:0 | 1:1 | `experiments/20261128_232807_cr710_focus62/006_late48_red` |
| experiments/cr79/late48/player.py | blue | 1:0 | 2:1 | `experiments/20261128_232807_cr710_focus62/007_late48_blue` |
| benchmarks/cr77_entry54/player.py | red | 1:0 | 2:0 | `experiments/20261128_233113_cr710_focus62_broad/000_cr77_entry54_red` |
| benchmarks/cr77_entry54/player.py | blue | 2:0 | 2:0 | `experiments/20261128_233113_cr710_focus62_broad/001_cr77_entry54_blue` |
| grind | red | 1:0 | 1:0 | `experiments/20261128_233113_cr710_focus62_broad/002_grind_red` |
| grind | blue | 1:0 | 1:0 | `experiments/20261128_233113_cr710_focus62_broad/003_grind_blue` |
| wall | red | 1:0 | 2:0 | `experiments/20261128_233113_cr710_focus62_broad/004_wall_bt_red` |
| wall | blue | 1:0 | 2:0 | `experiments/20261128_233113_cr710_focus62_broad/005_wall_bt_blue` |

## 近距补射实际请求证据

下表引用的是已实际执行的本地逐帧日志中的发射请求，不将请求当作命中；命中/未命中仅由同目录 missile_outcomes.json 中官方事件确认。
| 时间(s) | 飞机→目标 | 距离(km) | 与前次请求间隔(s) | JSONL 原始行 |
|---:|---|---:|---:|---|
| 362.0 | red_1→blue_2 | 43.09 | 18.0 | [362](../experiments/20261128_232807_cr710_focus62/000_SkateGuard_v3_5_0_red/red.jsonl#L362) |
| 362.0 | blue_1→red_2 | 42.59 | 18.0 | [362](../experiments/20261128_232807_cr710_focus62/001_SkateGuard_v3_5_0_blue/blue.jsonl#L362) |
| 375.0 | red_2→blue_2 | 43.99 | 18.0 | [375](../experiments/20261128_232807_cr710_focus62/002_SkateGuard_v3_2_0_red/red.jsonl#L375) |
| 517.0 | red_1→blue_1 | 36.01 | 18.0 | [517](../experiments/20261128_232807_cr710_focus62/002_SkateGuard_v3_2_0_red/red.jsonl#L517) |
| 376.0 | blue_2→red_2 | 44.04 | 18.0 | [376](../experiments/20261128_232807_cr710_focus62/003_SkateGuard_v3_2_0_blue/blue.jsonl#L376) |
| 523.0 | blue_1→red_1 | 34.66 | 18.0 | [523](../experiments/20261128_232807_cr710_focus62/003_SkateGuard_v3_2_0_blue/blue.jsonl#L523) |
| 427.0 | red_1→blue_1 | 44.61 | 18.0 | [427](../experiments/20261128_232807_cr710_focus62/004_cr77_guardian_red/red.jsonl#L427) |
| 427.0 | blue_1→red_1 | 44.74 | 18.0 | [427](../experiments/20261128_232807_cr710_focus62/005_cr77_guardian_blue/blue.jsonl#L427) |
| 214.0 | red_2→blue_1 | 43.28 | 18.0 | [214](../experiments/20261128_232807_cr710_focus62/006_late48_red/red.jsonl#L214) |
| 277.0 | red_1→blue_2 | 44.55 | 18.0 | [277](../experiments/20261128_232807_cr710_focus62/006_late48_red/red.jsonl#L277) |
| 395.0 | red_1→blue_2 | 38.14 | 18.0 | [395](../experiments/20261128_232807_cr710_focus62/006_late48_red/red.jsonl#L395) |
| 215.0 | blue_2→red_1 | 43.16 | 18.0 | [215](../experiments/20261128_232807_cr710_focus62/007_late48_blue/blue.jsonl#L215) |
| 293.0 | blue_1→red_2 | 43.87 | 18.0 | [293](../experiments/20261128_232807_cr710_focus62/007_late48_blue/blue.jsonl#L293) |
| 421.0 | red_1→blue_2 | 42.55 | 18.0 | [421](../experiments/20261128_233113_cr710_focus62_broad/000_cr77_entry54_red/red.jsonl#L421) |
| 428.0 | blue_1→red_2 | 44.13 | 18.0 | [428](../experiments/20261128_233113_cr710_focus62_broad/001_cr77_entry54_blue/blue.jsonl#L428) |
| 181.0 | red_2→blue_2 | 44.61 | 29.0 | [181](../experiments/20261128_233113_cr710_focus62_broad/002_grind_red/red.jsonl#L181) |
| 246.0 | red_1→blue_1 | 43.63 | 18.0 | [246](../experiments/20261128_233113_cr710_focus62_broad/002_grind_red/red.jsonl#L246) |
| 181.0 | blue_2→red_2 | 44.6 | 29.0 | [181](../experiments/20261128_233113_cr710_focus62_broad/003_grind_blue/blue.jsonl#L181) |
| 246.0 | blue_1→red_1 | 43.85 | 18.0 | [246](../experiments/20261128_233113_cr710_focus62_broad/003_grind_blue/blue.jsonl#L246) |
| 280.0 | red_1→blue_1 | 39.74 | 18.0 | [280](../experiments/20261128_233113_cr710_focus62_broad/004_wall_bt_red/red.jsonl#L280) |
| 280.0 | blue_1→red_1 | 39.91 | 18.0 | [280](../experiments/20261128_233113_cr710_focus62_broad/005_wall_bt_blue/blue.jsonl#L280) |

## 全部尝试

| 实验 | 有效 | 错误 | 胜/平/负 |
|---|---:|---:|---|
| 20261128_231626_cr710_guard48 | 8 | 0 | 2/3/3 |
| 20261128_231626_cr710_recover | 8 | 0 | 1/4/3 |
| 20261128_231930_cr710_rescue60 | 8 | 0 | 3/4/1 |
| 20261128_231930_cr710_rescueguard | 8 | 0 | 0/2/6 |
| 20261128_232016_cr710_repair | 8 | 0 | 3/4/1 |
| 20261128_232016_cr710_repairguard | 8 | 0 | 0/2/6 |
| 20261128_232118_cr710_notch24 | 8 | 0 | 1/3/4 |
| 20261128_232244_cr710_split20 | 8 | 0 | 4/4/0 |
| 20261128_232244_cr710_split40 | 8 | 0 | 4/4/0 |
| 20261128_232424_cr710_pause40 | 8 | 0 | 3/5/0 |
| 20261128_232425_cr710_pause20 | 8 | 0 | 4/4/0 |
| 20261128_232600_cr710_window20 | 8 | 0 | 5/2/1 |
| 20261128_232807_cr710_focus58 | 8 | 0 | 4/3/1 |
| 20261128_232807_cr710_focus62 | 8 | 0 | 2/6/0 |
| 20261128_233027_cr710_focus58_broad | 6 | 0 | 4/2/0 |
| 20261128_233113_cr710_focus62_broad | 6 | 0 | 6/0/0 |
| 20261128_233210_cr710_release | 4 | 0 | 1/3/0 |
| 20261128_233253_cr710_splitrecover | 8 | 0 | 4/4/0 |

split20/split40 的早期实现仅在无航迹时盘旋，实测约第 5 秒即退出，两者行为轨迹重复；保留记录但不视为独立证据。
提前脱离、侧切及部分机会等待实验表现退步，未进入提交包。所有失败保存在上述 JSON 与原实验目录。

## 检查与复跑

27 项通过；四项行为差异检查在 7.9 上均产生预期断言失败：名义预留、近距间隔、单弹覆盖、末弹 46 km 窗口。
ZIP CRC 正常，全部 Python 文件与发布源码逐字节相同；与实测冻结源码在包名替换后相同。已在独立解压目录验证导入与红蓝动作契约。
包：{"path": "dist\\SkateGuard_v3_6_0.zip", "bytes": 38471, "sha256": "f40f2a046f70f1a27d90bdd3bf9778f466c4684b21353b0f3821013d46a31cce", "python_files": 11, "crc_ok": true, "source_bytes_match": true, "tested_frozen_python_source_match_after_package_rename": true}
1500 步双机合成观测性能：{"steps": 1500, "median_ms": 0.32490002922713757, "p99_ms": 0.9285998530685902, "max_ms": 2.7809999883174896, "note": "Synthetic observations; not a platform deadline guarantee."}

```powershell
$python = ".\bvr-mission-20261126\.venv\Scripts\python.exe"
& $python scripts/audit_cr710.py
& $python scripts/evaluate.py --agent releases/SkateGuard_v3_6_0/player.py --opponents releases/SkateGuard_v3_5_0/player.py releases/SkateGuard_v3_2_0/player.py benchmarks/cr77_guardian/player.py benchmarks/cr77_entry54/player.py grind wall --repeats 1 --port 19997 --label cr710_recheck
```

汇总及逐场数据：`validation/cr710_comparison.json`；实际运行检查输出：`validation/cr710_release_audit.json`。
