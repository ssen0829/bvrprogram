# CR8.5 / SkateGuard 3.11.0

用户确认平台版本对应：CR8.5 = SkateGuard 3.11.0。此前 3.10.0 未发布。提交包：`dist/CR8.5.zip`，本次仅更正外部版本记录，ZIP 未改动。
本地对照基线为未发布的 3.10.0，重新运行完整基线；这些成绩不是平台 8.4 与 8.5 的直接对照。新版平台 ELO 尚未测得。报告文件名 CR86 是内部实验批次名称。

## 实测结果

| 指标 | 旧版 3.10.0 | 新版 3.11.0 |
|---|---|---|
| 同组有效局 / 错误局 | 22 / 0 | 22 / 0 |
| 胜 / 平 / 负 | 11 / 10 / 1 | 14 / 8 / 0 |
| 原 14 场矩阵 | {'win': 7, 'draw': 6, 'loss': 1, 'error': 0} | {'win': 10, 'draw': 4, 'loss': 0, 'error': 0} |
| 平台 ELO 变化 | — | 未评测 |

逐条件变化：{'improved': 4, 'unchanged': 18}。所有红蓝比分、有效局及错误局逐条保存在 `validation/cr86_comparison.json`。
每个对手红蓝各一场；当前固定本地场景上的参数选择结果，不作为跨场景胜率估计。胜局也可能减少存活飞机或耗时变长，比分全部保留。

| 对手 | 旧版红 / 蓝 | 新版红 / 蓝 |
|---|---|---|
| releases/SkateGuard_v3_6_0/player.py | draw (2:2) / draw (2:2) | win (2:1) / win (1:2) |
| experiments/cr83/offset66proxy/player.py | loss (1:2) / draw (2:2) | draw (2:2) / draw (2:2) |
| experiments/cr84/baitproxy84/player.py | win (1:0) / draw (0:0) | win (1:0) / win (0:1) |
| benchmarks/cr77_entry54/player.py | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| releases/SkateGuard_v3_2_0/player.py | win (2:0) / win (0:2) | win (2:1) / win (1:2) |
| grind | win (1:0) / win (0:1) | win (1:0) / win (0:1) |
| benchmarks/cr77_guardian/player.py | draw (2:2) / draw (2:2) | draw (2:2) / draw (2:2) |
| wall | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| demo | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| releases/SkateGuard_v3_7_0/player.py | draw (0:0) / draw (0:0) | draw (0:0) / draw (0:0) |
| releases/SkateGuard_v3_9_1/player.py | draw (0:0) / draw (0:0) | draw (0:0) / draw (0:0) |

比分按红:蓝；win/loss 按我方视角。3.6.0 是 CR8.1 的真实历史源码。Grind/Wall/Demo 为现有基准；Entry54/Guardian 为早期候选。baitproxy84、offset66proxy 是手写压力策略，未准确复刻平台对手。

## 策略及选择依据

将固定侧切支援预算由 35 秒缩短到 18 秒，之后恢复独立接近或当前雷达目标选择；不会将 18 秒当作导弹已经转主动的证据。初期支援仍绑定实际导弹目标。
开局偏置设置：`{'red': 30, 'blue': 32}`。该参数在当前任务场景上选择，红蓝两侧都纳入对照。小幅航路时序调整对结果敏感，仍存在对固定场景过拟合的风险。
来弹防御保持 60 km / TTC 60 秒；未放宽终端来弹时的开火限制。保留己方雷达发射合法性、空中弹及待确认发射覆盖、跨局清理与 8.5 的矛盾证据修正。
缩小防御门限、64 km 提前首射、扩大防御时开火范围均出现新增败局，没有选用。完全取消开局偏置虽然改善压力对手，却使 Grind 两胜变两平；该退步保存在实验结果中。所有已完成候选检查均列入 JSON，不只展示胜出的候选。

## 改善与退步的局内证据

- 条件 `('releases/SkateGuard_v3_6_0/player.py', 'red', 0)`：improved。局 ID 为日志父目录。
  - `experiments\20261129_125237_cr86_balanced\000_SkateGuard_v3_6_0_red\red.jsonl:528`，帧 528.0，发射事件 `{'t': 528.0, 'event': 'fox3', 'shooter': 'red_1', 'target': 'blue_1', 'out_type': 'skate', 'range_km': 45.72, 'ahead_km': -3.08, 'spacing_km': 30.43}`。
  - `experiments\20261129_125237_cr86_balanced\000_SkateGuard_v3_6_0_red\red.jsonl:672`，帧 672.0，发射事件 `{'t': 672.0, 'event': 'fox3', 'shooter': 'red_2', 'target': 'blue_1', 'out_type': 'skate', 'range_km': 45.8, 'ahead_km': 28.38, 'spacing_km': 31.38}`。
  - 权威命中/脱靶记录：`experiments\20261129_125237_cr86_balanced\000_SkateGuard_v3_6_0_red/missile_outcomes.json`；未记录终结事件的导弹保留 unknown，不用视觉距离断言命中。
- 条件 `('releases/SkateGuard_v3_6_0/player.py', 'blue', 0)`：improved。局 ID 为日志父目录。
  - `experiments\20261129_125237_cr86_balanced\001_SkateGuard_v3_6_0_blue\blue.jsonl:571`，帧 571.0，发射事件 `{'t': 571.0, 'event': 'fox3', 'shooter': 'blue_1', 'target': 'red_1', 'out_type': 'skate', 'range_km': 44.64, 'ahead_km': 26.54, 'spacing_km': 17.5}`。
  - `experiments\20261129_125237_cr86_balanced\001_SkateGuard_v3_6_0_blue\blue.jsonl:667`，帧 667.0，发射事件 `{'t': 667.0, 'event': 'fox3', 'shooter': 'blue_1', 'target': 'red_1', 'out_type': 'skate', 'range_km': 42.89, 'ahead_km': 34.52, 'spacing_km': 9.74}`。
  - 权威命中/脱靶记录：`experiments\20261129_125237_cr86_balanced\001_SkateGuard_v3_6_0_blue/missile_outcomes.json`；未记录终结事件的导弹保留 unknown，不用视觉距离断言命中。
- 条件 `('experiments/cr83/offset66proxy/player.py', 'red', 0)`：improved。局 ID 为日志父目录。
  - `experiments\20261129_125237_cr86_balanced\002_offset66proxy_red\red.jsonl:482`，帧 482.0，发射事件 `{'t': 482.0, 'event': 'fox3', 'shooter': 'red_1', 'target': 'blue_1', 'out_type': 'skate', 'range_km': 45.8, 'ahead_km': 15.16, 'spacing_km': 20.79}`。
  - `experiments\20261129_125237_cr86_balanced\002_offset66proxy_red\red.jsonl:712`，帧 712.0，发射事件 `{'t': 712.0, 'event': 'fox3', 'shooter': 'red_2', 'target': 'blue_1', 'out_type': 'skate', 'range_km': 47.72, 'ahead_km': 20.65, 'spacing_km': 12.97}`。
  - 权威命中/脱靶记录：`experiments\20261129_125237_cr86_balanced\002_offset66proxy_red/missile_outcomes.json`；未记录终结事件的导弹保留 unknown，不用视觉距离断言命中。
- 条件 `('experiments/cr84/baitproxy84/player.py', 'blue', 0)`：improved。局 ID 为日志父目录。
  - `experiments\20261129_125237_cr86_balanced\005_baitproxy84_blue\blue.jsonl:438`，帧 438.0，发射事件 `{'t': 438.0, 'event': 'fox3', 'shooter': 'blue_1', 'target': 'red_1', 'out_type': 'skate', 'range_km': 41.36, 'ahead_km': 10.41, 'spacing_km': 22.71}`。
  - `experiments\20261129_125237_cr86_balanced\005_baitproxy84_blue\blue.jsonl:444`，帧 444.0，发射事件 `{'t': 444.0, 'event': 'fox3', 'shooter': 'blue_2', 'target': 'red_2', 'out_type': 'skate', 'range_km': 47.91, 'ahead_km': -10.35, 'spacing_km': 21.61}`。
  - 权威命中/脱靶记录：`experiments\20261129_125237_cr86_balanced\005_baitproxy84_blue/missile_outcomes.json`；未记录终结事件的导弹保留 unknown，不用视觉距离断言命中。

## 最新平台上下文

快照：2026-11-29T12:41:55+08:00。CR8.4 仍为 124 条，未新增；已有 63 胜、17 负、42 平，另 2 自对局，规范化轨迹 56 条（含自对局）。原始复盘见 `reports/CR85_PLATFORM_REVIEW.md`。
额外只读下载最新“第四次提交v4”红蓝两侧与“霹雳战机1.3”的回放。它们不含 CR8.4/本次候选，不计入我方版本的胜平负，也不代表新版本打赢该对手。
match 9243：第四次提交v4 执蓝，红蓝 1:2；match 9222：第四次提交v4 执红，1:1。双方 Player ID 为 186（第四次提交v4）、173（霹雳战机1.3）。
两个运行日志接口均 HTTP 403，记录 unavailable，未绕过权限。回放哈希和缓存 API 身份、比分核对见 `incoming/cr86_review/manifest.json`。

- match 9243，`incoming/cr86_review/match_9243/replay.acmi:927`，帧 184.0，red_1 发射距离 58986.8 m。
- match 9243，`incoming/cr86_review/match_9243/replay.acmi:929`，帧 184.0，red_2 发射距离 59074.4 m。
- match 9222，`incoming/cr86_review/match_9222/replay.acmi:929`，帧 184.0，blue_1 发射距离 58995.9 m。
- match 9222，`incoming/cr86_review/match_9222/replay.acmi:931`，帧 184.0，blue_2 发射距离 58897.3 m。

## 校验和运行

通过 81 次测试执行（包含继承用例的重复执行，并非同数量独立用例）。行为用例覆盖支援释放后的目标选择、支援初期绑定、己方雷达限制、来弹防御优先和跨局隔离。
旧版在新增战术行为用例上按预期失败：这是有意改变策略的检查，不能据此把旧策略定性为工程 bug。原有开局偏置和来弹防御断言继续保留，新增 34 秒前结束偏置的检查。
ZIP CRC、源码逐字节一致、冻结实测源码对照及解包导入通过。合成 1500 步 p99 0.445 ms，不代替平台超时验证。
```powershell
$env:PYTHONDONTWRITEBYTECODE="1"
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_tempo86.py
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_cr86.py
D:\python312d\python.exe scripts/report_cr86.py
```

ZIP：41477 字节；SHA256 `83a98596a98d10905b3d4fffb1d5c14f199dadae4b63ac6d0c108c3edab5d3c4`。
源码与参数通过本地实验选择；没有最新平台对手源码，未上传 Player 或创建对局。实际排名变化需要平台评测。
