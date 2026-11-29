# 三版互补分工实验 / SkateGuard 3.12.0：出现退步，不作为正式升级

实验包：`dist\EXPERIMENTAL_roles62_v3_12_0.zip`；源码：`releases/SkateGuard_v3_12_0/`。原拟 CR8.6，因对旧版 7.6 出现新败局，改为实验标记，不推荐替代当前正式版。当前实际 CR8.5 仍是 3.11.0，未混用此前未发布的 3.10.0。

## 结果与实际取舍

| 同组本地条件 | 实际 CR8.5 | 新候选 |
|---|---|---|
| 有效局 / 错误局 | 20 / 0 | 20 / 0 |
| 胜 / 平 / 负 | 14 / 6 / 0 | 14 / 5 / 1 |
| 平台 ELO 改善 | — | 未评测 |

条件转移：{'regressed': 3, 'unchanged': 14, 'improved': 3}。改善和退步均保留。对真实 8.4 红蓝两胜；对真实 8.1 一胜一平。最终发布源码对真实 8.5 另跑红蓝两场：{'win': 2, 'draw': 0, 'loss': 0, 'error': 0}。
旧版基线来自本轮已冻结的实际 8.5 对照（cr86_balanced / cr86_balanced_extra）；对手源码、场景、阵营一致，种子未受控。当前 20 条来自原 22 条中去掉未在本轮候选复测的 3.7 两场，未按结果选择删除。

| 对手源码 | CR8.5 红 / 蓝 | 候选红 / 蓝 |
|---|---|---|
| releases/SkateGuard_v3_6_0/player.py | win (2:1) / win (1:2) | draw (2:2) / win (1:2) |
| experiments/cr83/offset66proxy/player.py | draw (2:2) / draw (2:2) | win (2:1) / draw (2:2) |
| experiments/cr84/baitproxy84/player.py | win (1:0) / win (0:1) | win (1:0) / draw (1:1) |
| benchmarks/cr77_entry54/player.py | win (2:0) / win (0:2) | win (2:1) / win (0:2) |
| releases/SkateGuard_v3_2_0/player.py | win (2:1) / win (1:2) | loss (0:1) / win (1:2) |
| grind | win (1:0) / win (0:1) | win (1:0) / win (0:1) |
| benchmarks/cr77_guardian/player.py | draw (2:2) / draw (2:2) | draw (2:2) / draw (2:2) |
| wall | win (2:0) / win (0:2) | win (1:0) / win (0:2) |
| demo | win (2:0) / win (0:2) | win (1:0) / win (0:1) |
| releases/SkateGuard_v3_9_1/player.py | draw (0:0) / draw (0:0) | win (2:1) / win (1:2) |

比分按红:蓝，结果按我方视角。三版均为本仓库真实历史源码；压力样例是手写策略，不是平台对手克隆。
退步项：对 8.1 红方原胜变平；对 baitproxy84 蓝方原胜变平；对 7.6 红方原胜变负。改善项：对 8.4 红蓝原平变胜；对 offset66proxy 红方原平变胜。部分仍获胜的条件也可能损失飞机或更慢，比分和时长在 JSON 中完整保留。

## 合并了什么

- 一号机恢复 8.1 的迎头首射/补射 62/54 km 窗口，以及合法目标中近目标优先、在空弹覆盖次之。
- 二号机保留 8.5 的 58/48 km 窗口及覆盖优先目标分配；不把两架都改成一种激进打法。
- 继承 8.4 的待确认发射覆盖和可观测局内反应识别，保留 8.5 的矛盾证据修正、18 秒固定支援预算与开局时序。
- 60 km / TTC 60 秒来弹防御、终端威胁禁射、己方雷达约束、实际导弹目标初期支援和 reset 隔离不变。
机号来自己方编号；不读取对手版本名、平台身份、未来观测或敌机真值。修改主要位于 roles312_core/focus.py。角色分工来自本地试验选择，不能视为跨场景最优。

## 三版平台证据与规律

已下载 CR8.5 首批 42 条，28 胜 4 负 8 平，另 2 自对局；32 条独立轨迹（含自对局）。共同 8 格中 8.1 为 8 胜，8.5 为 6 胜 1 平 1 负，不能以总体 70% 胜率认定 8.5 全面更强。
airprofly-v3.28：8.1 两胜、8.4 两平、8.5 红负蓝平。8.1 首轮约 59–60 km，后续多次约 51 km；8.4/8.5 首轮约 55 km，后续多次约 45 km。仅确认发射时序差异，尚未证明败因。
重点原始引用：match 8244 / 8216（8.1），8491 / 8473（8.4），9374 / 9399（8.5）。ACMI 逐行引用见 THREE_VERSION_TRAJECTORY_EVIDENCE.md；元数据、Player ID 与种子见 validation/three_version_platform_review.json。
具体规律与未验证假设见 STRATEGY_LESSONS.md。任务 eval2956 日志第 1–2 行说明 42 局并发 3、42 成功、0 失败、completed；首批已完成而非 Agent 卡住，下一批调度时间不能由此确定。

## 同一组八场重新对照三版

| 真实源码版本 | 胜 / 平 / 负 / 错误 |
|---|---|
| CR8.1 | {'win': 3, 'draw': 4, 'loss': 1, 'error': 0} |
| CR8.4 | {'win': 3, 'draw': 4, 'loss': 1, 'error': 0} |
| CR8.5 | {'win': 4, 'draw': 4, 'loss': 0, 'error': 0} |
| 新候选 | {'win': 4, 'draw': 4, 'loss': 0, 'error': 0} |

八场包含两种压力样例、Guardian、Grind 的红蓝两侧；这组中候选与 8.5 总胜平负相同，改善主要来自对真实旧版的直接交战，不宣称所有对手类型均提升。
所有完成与失败候选结果见 HYBRID_TRIALS.md / validation/hybrid_trials.json，未只展示选中版本。

## 变化条件的日志引用

- `('releases/SkateGuard_v3_6_0/player.py', 'red', 0)`：regressed，本地局 ID 为日志父目录。
  - `experiments\20261129_132927_hybrid87_lead_pressure\000_SkateGuard_v3_6_0_red\red.jsonl:566`，帧 566.0，`{'t': 566.0, 'event': 'fox3', 'shooter': 'red_2', 'target': 'blue_1', 'out_type': 'skate', 'range_km': 47.77, 'ahead_km': 13.37, 'spacing_km': 26.72}`。
  - `experiments\20261129_132927_hybrid87_lead_pressure\000_SkateGuard_v3_6_0_red\red.jsonl:660`，帧 660.0，`{'t': 660.0, 'event': 'fox3', 'shooter': 'red_1', 'target': 'blue_2', 'out_type': 'skate', 'range_km': 53.89, 'ahead_km': 35.33, 'spacing_km': 18.7}`。
  - 官方命中/脱靶事件：`experiments\20261129_132927_hybrid87_lead_pressure\000_SkateGuard_v3_6_0_red/missile_outcomes.json`；没有终结事件的导弹保留 unknown。
- `('experiments/cr83/offset66proxy/player.py', 'red', 0)`：improved，本地局 ID 为日志父目录。
  - `experiments\20261129_132927_hybrid87_lead_pressure\004_offset66proxy_red\red.jsonl:506`，帧 506.0，`{'t': 506.0, 'event': 'fox3', 'shooter': 'red_1', 'target': 'blue_2', 'out_type': 'skate', 'range_km': 41.88, 'ahead_km': 22.92, 'spacing_km': 6.27}`。
  - `experiments\20261129_132927_hybrid87_lead_pressure\004_offset66proxy_red\red.jsonl:619`，帧 619.0，`{'t': 619.0, 'event': 'fox3', 'shooter': 'red_2', 'target': 'blue_2', 'out_type': 'skate', 'range_km': 45.65, 'ahead_km': 34.94, 'spacing_km': 2.26}`。
  - 官方命中/脱靶事件：`experiments\20261129_132927_hybrid87_lead_pressure\004_offset66proxy_red/missile_outcomes.json`；没有终结事件的导弹保留 unknown。
- `('experiments/cr84/baitproxy84/player.py', 'blue', 0)`：regressed，本地局 ID 为日志父目录。
  - `experiments\20261129_132927_hybrid87_lead_pressure\007_baitproxy84_blue\blue.jsonl:449`，帧 449.0，`{'t': 449.0, 'event': 'fox3', 'shooter': 'blue_2', 'target': 'red_1', 'out_type': 'skate', 'range_km': 47.86, 'ahead_km': -15.5, 'spacing_km': 19.94}`。
  - `experiments\20261129_132927_hybrid87_lead_pressure\007_baitproxy84_blue\blue.jsonl:502`，帧 502.0，`{'t': 502.0, 'event': 'fox3', 'shooter': 'blue_2', 'target': 'red_2', 'out_type': 'skate', 'range_km': 46.5, 'ahead_km': None, 'spacing_km': None}`。
  - 官方命中/脱靶事件：`experiments\20261129_132927_hybrid87_lead_pressure\007_baitproxy84_blue/missile_outcomes.json`；没有终结事件的导弹保留 unknown。
- `('releases/SkateGuard_v3_2_0/player.py', 'red', 0)`：regressed，本地局 ID 为日志父目录。
  - `experiments\20261129_133328_hybrid87_lead_validation\006_SkateGuard_v3_2_0_red\red.jsonl:384`，帧 384.0，`{'t': 384.0, 'event': 'fox3', 'shooter': 'red_2', 'target': 'blue_2', 'out_type': 'skate', 'range_km': 47.86, 'ahead_km': 24.8, 'spacing_km': 22.49}`。
  - `experiments\20261129_133328_hybrid87_lead_validation\006_SkateGuard_v3_2_0_red\red.jsonl:492`，帧 492.0，`{'t': 492.0, 'event': 'fox3', 'shooter': 'red_2', 'target': 'blue_1', 'out_type': 'skate', 'range_km': 45.8, 'ahead_km': None, 'spacing_km': None}`。
  - 官方命中/脱靶事件：`experiments\20261129_133328_hybrid87_lead_validation\006_SkateGuard_v3_2_0_red/missile_outcomes.json`；没有终结事件的导弹保留 unknown。
- `('releases/SkateGuard_v3_9_1/player.py', 'red', 0)`：improved，本地局 ID 为日志父目录。
  - `experiments\20261129_132927_hybrid87_lead_pressure\002_SkateGuard_v3_9_1_red\red.jsonl:588`，帧 588.0，`{'t': 588.0, 'event': 'fox3', 'shooter': 'red_2', 'target': 'blue_2', 'out_type': 'skate', 'range_km': 47.78, 'ahead_km': 39.53, 'spacing_km': 11.27}`。
  - `experiments\20261129_132927_hybrid87_lead_pressure\002_SkateGuard_v3_9_1_red\red.jsonl:701`，帧 701.0，`{'t': 701.0, 'event': 'fox3', 'shooter': 'red_2', 'target': 'blue_2', 'out_type': 'skate', 'range_km': 47.65, 'ahead_km': 79.79, 'spacing_km': 3.66}`。
  - 官方命中/脱靶事件：`experiments\20261129_132927_hybrid87_lead_pressure\002_SkateGuard_v3_9_1_red/missile_outcomes.json`；没有终结事件的导弹保留 unknown。
- `('releases/SkateGuard_v3_9_1/player.py', 'blue', 0)`：improved，本地局 ID 为日志父目录。
  - `experiments\20261129_132927_hybrid87_lead_pressure\003_SkateGuard_v3_9_1_blue\blue.jsonl:491`，帧 491.0，`{'t': 491.0, 'event': 'fox3', 'shooter': 'blue_1', 'target': 'red_2', 'out_type': 'skate', 'range_km': 48.47, 'ahead_km': 25.66, 'spacing_km': 9.96}`。
  - `experiments\20261129_132927_hybrid87_lead_pressure\003_SkateGuard_v3_9_1_blue\blue.jsonl:600`，帧 600.0，`{'t': 600.0, 'event': 'fox3', 'shooter': 'blue_2', 'target': 'red_2', 'out_type': 'skate', 'range_km': 47.91, 'ahead_km': 24.58, 'spacing_km': 13.78}`。
  - 官方命中/脱靶事件：`experiments\20261129_132927_hybrid87_lead_pressure\003_SkateGuard_v3_9_1_blue/missile_outcomes.json`；没有终结事件的导弹保留 unknown。

## 验证与复现

109 次测试执行通过（含继承用例重复执行，不是同数量独立用例）；验证红蓝双方角色包线差异、己方雷达、终端防御、reset、发射确认、覆盖和旧回归。
旧版在新增角色行为断言上按预期失败，这是战术改变的检查，不把旧策略称为工程 bug。原 8.5 的“支援到期必须切到未覆盖远目标”用例针对一号机有意替换为“支援到期可选择当前合法近目标”；支援期目标绑定和雷达限制保留。
发布 ZIP 与两个冻结实测快照归一包名后源码完全一致；CRC、逐字节源码及解包导入通过。1500 步合成 p99 0.824 ms，不代替平台超时评测。
```powershell
$env:PYTHONDONTWRITEBYTECODE="1"
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_roles.py
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_roles_release.py
D:\python312d\python.exe scripts/review_three_versions.py
D:\python312d\python.exe scripts/review_three_trajectories.py
D:\python312d\python.exe scripts/report_hybrid_trials.py
D:\python312d\python.exe scripts/report_roles_release.py
```

包大小 41514 字节；SHA256 `dc0541a737c1ca279507b44460fc2681e5be8d39c2721e285250c821340996db`。
未上传、未创建平台对局、未绕过日志权限。此候选存在局部取舍且新增败局，未通过升级标准；尚无实际平台 ELO 或最新强敌对战验证。
