# CR8.4 候选 / SkateGuard 3.9.1

提交包：`dist/CR8.4.zip`。当前平台 CR8.2 对应 3.7；3.8 和本候选尚无平台成绩。
本次新增下载 16 场，CR8.2 累计 134 条：68 胜、39 负、25 平，另 2 场自对局。只有 58 条独立规范化轨迹。对第一组-5.0.11 的九条记录只有两条独立轨迹。平台证据、阵营、比分、逐帧行号见 `reports/CR84_PLATFORM_EVIDENCE.md`。

## 实现的局内适应

Agent 为本局每个目标保存可观测反应：我方已确认发射，发射时目标距离大于 40 km、正对本机（姿态角不超过 15 度）；4–35 秒内，己方新鲜雷达观察到其转至至少 110 度，且尚未观察到该目标向我方发射，才标记为早期避弹目标。
对被标记目标，后续发射要求进入 44 km；目标转冷且距离大于 45 km 时停止持续支援追压；新的近距发射后执行 35 秒撤离。其他目标沿用 3.8。导弹威胁防御优先级不变，每局 reset 清空记录。代码：`releases/SkateGuard_v3_9_1/learner391_core/learned.py`。
只读己方雷达、己方导弹和允许的来弹观测；不用对手名称、平台身份、敌机真值或未来帧。这是有边界的在线反应识别，并非已训练的神经网络。

## 实测对照

| 比较 | 旧版 | 新版 |
|---|---|---|
| 当前线上 3.7，同组 6 场 | {'win': 3, 'loss': 1, 'draw': 2} | {'win': 5, 'draw': 1} |
| 本地父版 3.8，同组 16 场 | {'win': 9, 'draw': 6, 'loss': 1} | {'win': 9, 'draw': 6, 'loss': 1} |
| 最终源码重跑 2 场 | — | {'win': 1, 'draw': 1} |

六场包含合成诱导压力样例、旧版 3.2、Grind，均跑红蓝两侧。对当前 3.7 的额外直接交战两场均平。更完整十六场包含 Wall、Guardian、Entry54、早射合成压力样例；相对父版 3.8 的总体胜平负没有提升，不能据此宣称全面更强。
合成诱导样例来自观察到的“避弹后反击”特征，并非任何平台对手源码或经验证的行为克隆。对第一组-5.0.11 或最新榜首的实际新版平台表现仍待评测。

| 对手 | 3.8 红 / 蓝 | 3.9.1 红 / 蓝 |
|---|---|---|
| experiments/cr84/baitproxy84/player.py | win (2:0) / draw (0:0) | win (1:0) / draw (0:0) |
| releases/SkateGuard_v3_7_0/player.py | draw (0:0) / draw (0:0) | draw (0:0) / draw (0:0) |
| releases/SkateGuard_v3_2_0/player.py | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| grind | win (1:0) / win (0:1) | win (1:0) / win (0:1) |
| wall | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| benchmarks/cr77_guardian/player.py | draw (2:2) / draw (2:2) | draw (2:2) / draw (2:2) |
| benchmarks/cr77_entry54/player.py | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| experiments/cr83/offset66proxy/player.py | loss (1:2) / draw (2:2) | loss (1:2) / draw (2:2) |

所有括号比分按红:蓝。有效局数和错误局数均保留在 JSON 中；新版平台 ELO 缺失，不以本地代理 ELO 冒充。

## 已淘汰策略与修正

- 无条件射后撤离能赢 3.7，却会退步于 3.2，已淘汰。
- 泛化到所有避弹目标的策略对 3.7 两败，已淘汰。
- 允许发射时姿态角最高 60 度的分类器在 Entry54 蓝方误判；该目标原本斜向本机，不足以认定新的正面避弹反应。最终限定初始姿态不超过 15 度，并恢复该场胜局。
- 3.9.0 是未提交的内部草稿；请使用最终 3.9.1。

## 局内学习的实际日志证据

- `experiments\20261129_010005_cr84_precise_counter\000_baitproxy84_red\red.jsonl:187`，帧 187.0：`{'t': 187.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_2', 'elapsed': 20.0, 'from_aspect': 0.3791242676782076, 'to_aspect': 119.191886228675}`。
- `experiments\20261129_010005_cr84_precise_counter\000_baitproxy84_red\red.jsonl:302`，帧 302.0：`{'t': 302.0, 'event': 'adaptive_withdrawal', 'jet': 'red_1', 'target': 'blue_2', 'until': 337.0}`。
- `experiments\20261129_010005_cr84_precise_counter\001_baitproxy84_blue\blue.jsonl:218`，帧 218.0：`{'t': 218.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_1', 'elapsed': 19.0, 'from_aspect': 1.505660200935381, 'to_aspect': 112.84854423070941}`。
- `experiments\20261129_010005_cr84_precise_counter\001_baitproxy84_blue\blue.jsonl:306`，帧 306.0：`{'t': 306.0, 'event': 'adaptive_withdrawal', 'jet': 'blue_2', 'target': 'red_1', 'until': 341.0}`。
- `experiments\20261129_010005_cr84_precise_counter\001_baitproxy84_blue\blue.jsonl:430`，帧 430.0：`{'t': 430.0, 'event': 'adaptive_withdrawal', 'jet': 'blue_1', 'target': 'red_1', 'until': 465.0}`。
- `experiments\20261129_010005_cr84_precise_counter\002_cr77_entry54_red\red.jsonl:348`，帧 348.0：`{'t': 348.0, 'event': 'response_learned', 'jet': 'red_1', 'target': 'blue_2', 'elapsed': 31.0, 'from_aspect': 5.100394699416029, 'to_aspect': 110.70782937784463}`。
- `experiments\20261129_010005_cr84_precise_counter\003_cr77_entry54_blue\blue.jsonl:349`，帧 349.0：`{'t': 349.0, 'event': 'response_learned', 'jet': 'blue_1', 'target': 'red_2', 'elapsed': 32.0, 'from_aspect': 6.357435150133142, 'to_aspect': 110.26943636866625}`。

## 验证与运行

71 项检查通过，覆盖确认/未确认发射、共享或陈旧航迹隔离、已开火目标隔离、斜向目标隔离、跨局状态、发射合法性、终局条件和包完整性。新版限制能被旧版行为回归用例检出；拒绝草稿在误判用例上确实失败。
合成 1500 步 p99 0.694 ms；不作为平台超时保证。

```powershell
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_learning84.py
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_cr84.py
D:\python312d\python.exe scripts/review_cr84_evidence.py
D:\python312d\python.exe scripts/report_cr84.py
```

包大小 41218 字节；SHA256 `fdbc131a4bff6ba81f31fb98899648b8e11290ce6ff94d94c97de4d8b9350caa`。
原始平台运行时日志仍缺失；HTTP 403 均记录 unavailable，未绕过权限、未上传或创建对局。
