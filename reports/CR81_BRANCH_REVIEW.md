# CR8.1 独立支线 / SkateGuard 3.14.0

用户要求直接以榜首 CR8.1 为基础。基线为 releases/SkateGuard_v3_6_0，已与 dist/CR8.1.zip 的 Python 源码逐字节核对；原包、原源码及线上 Player 未修改。

## 同组 24 个本地条件

| 分支 | 胜 | 平 | 负 | 错误 |
|---|---:|---:|---:|---:|
| 原版 CR8.1 | 9 | 10 | 5 | 0 |
| 仅全局节弹 | 8 | 11 | 5 | 0 |
| 节弹加反应识别 | 9 | 14 | 1 | 0 |
| 仅目标反应识别 | 10 | 13 | 1 | 0 |

最终选择：`selective`；逐条件变化 `{'unchanged': 19, 'improved': 5}`。胜平负之外的飞机数和时长也保留，不能把总数改善解释为所有条件改善。
12 个固定对手红蓝各一场，官方仿真容器按局隔离。对手源码指纹、场景、阵营相同，随机种子未受控；本轮筛选存在过拟合风险。
对手包括真实 8.1、8.4、8.5、3.13.0 历史源码，以及 Guardian、Entry54、Grind、Wall、Demo 和三种手写压力策略。手写样例不能等同平台对手。

| 对手 | 原版红 / 蓝 | 选中候选红 / 蓝 |
|---|---|---|
| releases/SkateGuard_v3_9_1/player.py | draw (2:2) / draw (2:2) | draw (2:2) / draw (2:2) |
| releases/SkateGuard_v3_11_0/player.py | loss (1:2) / loss (2:1) | draw (2:2) / draw (2:2) |
| releases/SkateGuard_v3_13_0/player.py | loss (1:2) / loss (2:1) | draw (2:2) / draw (2:2) |
| experiments/cr83/offset66proxy/player.py | draw (2:2) / draw (2:2) | draw (2:2) / draw (2:2) |
| releases/SkateGuard_v3_6_0/player.py | draw (2:2) / draw (2:2) | draw (2:2) / draw (2:2) |
| experiments/cr84/baitproxy84/player.py | draw (2:2) / loss (2:0) | win (1:0) / loss (2:1) |
| benchmarks/cr77_guardian/player.py | win (2:1) / draw (2:2) | win (2:1) / draw (2:2) |
| grind | win (1:0) / win (0:1) | win (1:0) / win (0:1) |
| benchmarks/cr77_entry54/player.py | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| wall | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| demo | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| experiments/reply88/long67support55/player.py | draw (2:2) / draw (2:2) | draw (2:2) / draw (2:2) |

比分为红:蓝，胜平负为我方视角。原版当前平台 ELO 快照 2031.21，候选尚未评测，ELO 变化缺失。不能根据这些本地结果宣称已超过榜首或已解决某个线上对手。

## 平台完整证据

本次增量补下 82 份回放，8.1 共 136 份回放及 metadata，全体结果 {'self': 2, 'win': 63, 'draw': 46, 'loss': 25}，只有 60 条不同轨迹（含两场自战）。
红蓝分布：{'red': {'win': 23, 'loss': 8, 'draw': 36}, 'blue': {'win': 40, 'draw': 10, 'loss': 17}}。25 负中，20 条来自四组轨迹、每组重复五次，其余五场各为不同轨迹。
重复败局组：第一组-ver5.2 蓝方、第四次提交v2 蓝方、第二次提交V2测试复测红方、第一组-5.0.11 蓝方。不能把这 20 条记录视为 20 次独立失败。
完整逐行证据见 CR81_BASE_PLATFORM_REVIEW.md。代表性事实：
- match 8529：蓝方两个飞机最后记录均余弹 0；最后一次 blue_1 发射帧 605、约 51.2 km。
- match 8519：红方两个飞机最后记录均余弹 0。
- match 8475：blue_1 最后记录帧 574 尚余 2 发，另一机用完；说明不能把所有败局都归结为过早用完弹。
以上只能支持需要验证的假设；缺少平台逐帧门槛/雷达/决策日志，未断言平台败因已确认。

## 改动与消融

以原版 8.1 的 nearest-first、62/54 km、35 秒支持预算和防御为主体；未加入后续版本的开局偏置、角色分工或防御还击。
工程修复：把尚未由观测确认的发射请求计入每目标在空覆盖数，确认后解除预留，失败超时后释放；reset 清空。可构造“1 枚在空 + 1 枚待确认”的场景，原版可能再申请第三枚；回归用例检出旧问题。尚未证明该问题在平台败局中实际发生。
目标反应识别：只有实际确认本机发射、当前新鲜本机雷达看到目标从迎头转为冷向，才记录回避反应；对已观察发射的目标不做被动回避分类，出现反证时撤销标签/撤退。继承的战术是对已识别目标收近到 44 km，再短时撤退，按局清理。
全局最后两发门槛是否保留：False。所有消融结果都在 JSON 中保留；没有按结果删除退步局。

## 变化条件的本地日志

- `('releases/SkateGuard_v3_11_0/player.py', 'red', 0)`：loss → draw（improved）。
  - `experiments\20261129_180313_cr81branch_selective\002_SkateGuard_v3_11_0_red\red.jsonl:156`，帧秒 156.0：`{'t': 156.0, 'event': 'fox3', 'shooter': 'red_2', 'target': 'blue_2', 'out_type': 'skate', 'range_km': 61.98, 'ahead_km': 16.08, 'spacing_km': 17.02}`。
  - `experiments\20261129_180313_cr81branch_selective\002_SkateGuard_v3_11_0_red\red.jsonl:176`，帧秒 176.0：`{'t': 176.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_2', 'elapsed': 20.0, 'from_aspect': 0.4069267489437607, 'to_aspect': 119.32223422183137}`。
  - `experiments\20261129_180313_cr81branch_selective\002_SkateGuard_v3_11_0_red\red.jsonl:214`，帧秒 214.0：`{'t': 214.0, 'event': 'fox3', 'shooter': 'red_1', 'target': 'blue_1', 'out_type': 'skate', 'range_km': 61.57, 'ahead_km': -14.62, 'spacing_km': 10.9}`。
  - 官方命中/脱靶事件：`experiments\20261129_180313_cr81branch_selective\002_SkateGuard_v3_11_0_red/missile_outcomes.json`。
- `('releases/SkateGuard_v3_11_0/player.py', 'blue', 0)`：loss → draw（improved）。
  - `experiments\20261129_180313_cr81branch_selective\003_SkateGuard_v3_11_0_blue\blue.jsonl:156`，帧秒 156.0：`{'t': 156.0, 'event': 'fox3', 'shooter': 'blue_2', 'target': 'red_2', 'out_type': 'skate', 'range_km': 61.79, 'ahead_km': 15.9, 'spacing_km': 17.18}`。
  - `experiments\20261129_180313_cr81branch_selective\003_SkateGuard_v3_11_0_blue\blue.jsonl:176`，帧秒 176.0：`{'t': 176.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 20.0, 'from_aspect': 0.40142089036720563, 'to_aspect': 118.37738915825764}`。
  - `experiments\20261129_180313_cr81branch_selective\003_SkateGuard_v3_11_0_blue\blue.jsonl:214`，帧秒 214.0：`{'t': 214.0, 'event': 'fox3', 'shooter': 'blue_1', 'target': 'red_1', 'out_type': 'skate', 'range_km': 61.57, 'ahead_km': -14.37, 'spacing_km': 11.02}`。
  - 官方命中/脱靶事件：`experiments\20261129_180313_cr81branch_selective\003_SkateGuard_v3_11_0_blue/missile_outcomes.json`。
- `('releases/SkateGuard_v3_13_0/player.py', 'red', 0)`：loss → draw（improved）。
  - `experiments\20261129_180313_cr81branch_selective\004_SkateGuard_v3_13_0_red\red.jsonl:156`，帧秒 156.0：`{'t': 156.0, 'event': 'fox3', 'shooter': 'red_2', 'target': 'blue_2', 'out_type': 'skate', 'range_km': 61.98, 'ahead_km': 16.08, 'spacing_km': 17.02}`。
  - `experiments\20261129_180313_cr81branch_selective\004_SkateGuard_v3_13_0_red\red.jsonl:176`，帧秒 176.0：`{'t': 176.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_2', 'elapsed': 20.0, 'from_aspect': 0.4069267489437607, 'to_aspect': 119.32223422183137}`。
  - `experiments\20261129_180313_cr81branch_selective\004_SkateGuard_v3_13_0_red\red.jsonl:214`，帧秒 214.0：`{'t': 214.0, 'event': 'fox3', 'shooter': 'red_1', 'target': 'blue_1', 'out_type': 'skate', 'range_km': 61.57, 'ahead_km': -14.62, 'spacing_km': 10.9}`。
  - 官方命中/脱靶事件：`experiments\20261129_180313_cr81branch_selective\004_SkateGuard_v3_13_0_red/missile_outcomes.json`。
- `('releases/SkateGuard_v3_13_0/player.py', 'blue', 0)`：loss → draw（improved）。
  - `experiments\20261129_180313_cr81branch_selective\005_SkateGuard_v3_13_0_blue\blue.jsonl:156`，帧秒 156.0：`{'t': 156.0, 'event': 'fox3', 'shooter': 'blue_2', 'target': 'red_2', 'out_type': 'skate', 'range_km': 61.79, 'ahead_km': 15.9, 'spacing_km': 17.18}`。
  - `experiments\20261129_180313_cr81branch_selective\005_SkateGuard_v3_13_0_blue\blue.jsonl:176`，帧秒 176.0：`{'t': 176.0, 'event': 'response_learned', 'jet': 'blue_2', 'target': 'red_2', 'elapsed': 20.0, 'from_aspect': 0.40142089036720563, 'to_aspect': 118.37738915825764}`。
  - `experiments\20261129_180313_cr81branch_selective\005_SkateGuard_v3_13_0_blue\blue.jsonl:214`，帧秒 214.0：`{'t': 214.0, 'event': 'fox3', 'shooter': 'blue_1', 'target': 'red_1', 'out_type': 'skate', 'range_km': 61.57, 'ahead_km': -14.37, 'spacing_km': 11.02}`。
  - 官方命中/脱靶事件：`experiments\20261129_180313_cr81branch_selective\005_SkateGuard_v3_13_0_blue/missile_outcomes.json`。
- `('experiments/cr84/baitproxy84/player.py', 'red', 0)`：draw → win（improved）。
  - `experiments\20261129_180313_cr81branch_selective_holdout\000_baitproxy84_red\red.jsonl:157`，帧秒 157.0：`{'t': 157.0, 'event': 'fox3', 'shooter': 'red_2', 'target': 'blue_2', 'out_type': 'skate', 'range_km': 61.61, 'ahead_km': 15.98, 'spacing_km': 13.84}`。
  - `experiments\20261129_180313_cr81branch_selective_holdout\000_baitproxy84_red\red.jsonl:177`，帧秒 177.0：`{'t': 177.0, 'event': 'response_learned', 'jet': 'red_2', 'target': 'blue_2', 'elapsed': 20.0, 'from_aspect': 0.40486887060899335, 'to_aspect': 119.32323548511283}`。
  - `experiments\20261129_180313_cr81branch_selective_holdout\000_baitproxy84_red\red.jsonl:230`，帧秒 230.0：`{'t': 230.0, 'event': 'fox3', 'shooter': 'red_2', 'target': 'blue_1', 'out_type': 'skate', 'range_km': 53.94, 'ahead_km': 11.47, 'spacing_km': 10.48}`。
  - 官方命中/脱靶事件：`experiments\20261129_180313_cr81branch_selective_holdout\000_baitproxy84_red/missile_outcomes.json`。

## 交付与校验

70 次测试执行通过（含继承用例重复）；原版覆盖数回归按预期失败；发布源码与冻结实测源码一致，ZIP CRC 与源码字节校验通过。
候选：`dist\CR8.1_plus_candidate.zip`；41040 字节；SHA256 `672e0b37ffbd3093e290e86e36be675abe75d5c7b996cae77a597b349b5fb50e`。
建议单独评测名 CR8.1-plus，不能替换或覆盖原有 CR8.1 的名字/记录。未上传、未创建平台对局。
```powershell
$env:PYTHONDONTWRITEBYTECODE="1"
$env:PYTHONIOENCODING="utf-8"
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_cr81_branch.py
D:\python312d\python.exe scripts/review_cr81_full.py
D:\python312d\python.exe scripts/report_cr81_branch.py
```
