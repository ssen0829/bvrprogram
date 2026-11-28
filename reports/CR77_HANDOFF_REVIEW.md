# CR7.7 新回放复盘

已核验 24 个清单文件，8 场对局、8 条不同轨迹。这是一组按对手和阵营挑选的条件样本，不能作为总胜率。平台比分和 ELO 优先，不根据回放最后出现时间判存活、不按导弹接近距离归属击杀。

## 已确认的对局结果

| 对局 ID | 对手 | CR7.7 阵营 | 我方:对手剩余飞机 | 结果 | 平台 ELO 增量 | 我方出弹 |
|---|---|---|---|---|---:|---|
| 3990 | 第四次提交 | blue | 0:1 | loss | -16.89 | blue_1=4、blue_2=2 |
| 4022 | 第四次提交 | red | 1:1 | draw | +0.91 | red_1=4、red_2=0 |
| 4245 | 第四次提交v2 | blue | 2:0 | win | +20.90 | blue_1=4、blue_2=4 |
| 4272 | 第四次提交v2 | red | 1:1 | draw | -0.03 | red_1=4、red_2=0 |
| 5119 | v7.1-Player | red | 2:0 | win | +12.63 | red_1=4、red_2=3 |
| 5142 | v7.1-Player | blue | 1:2 | loss | -23.88 | blue_1=4、blue_2=2 |
| 5196 | v7-Player | red | 2:2 | draw | -3.66 | red_1=4、red_2=4 |
| 5211 | v7-Player | blue | 1:1 | draw | -3.63 | blue_1=4、blue_2=4 |

8 场合计 2 胜、4 平、2 负，选中记录的 ELO 增量之和 -13.65。它不是连续区间的积分变化，也不是 CR7.7 的完整平台成绩。无自对局；重复结果逐场保留。每场比分、阵营和积分来自对应的 `metadata_evidence.json`。

## 读取证据 → 提出假设 → 运行检查 → 记录结果

### 发现 A：两场红方二号机零出弹、损失前携带四弹（已确认）

- match 4022：`red_2` 发射 0 枚，最后采样仍有 4 枚；`incoming/cr77_review/match_4022/replay.acmi:2643` （帧 452，t=453s）。平台比分另行确认本方一机损失。
  - `EXTEND`：`incoming/cr77_review/match_4022/replay.acmi:838` （帧 165，t=166s）。
  - `ZONE_RESET`：`incoming/cr77_review/match_4022/replay.acmi:1407` （帧 250，t=251s）。
  - `EXTEND`：`incoming/cr77_review/match_4022/replay.acmi:1515` （帧 269，t=270s）。
  - `ZONE_RESET`：`incoming/cr77_review/match_4022/replay.acmi:2032` （帧 344，t=345s）。
  - `EXTEND`：`incoming/cr77_review/match_4022/replay.acmi:2117` （帧 358，t=359s）。
- match 4272：`red_2` 发射 0 枚，最后采样仍有 4 枚；`incoming/cr77_review/match_4272/replay.acmi:2862` （帧 488，t=489s）。平台比分另行确认本方一机损失。
  - `EXTEND`：`incoming/cr77_review/match_4272/replay.acmi:838` （帧 165，t=166s）。
  - `ZONE_RESET`：`incoming/cr77_review/match_4272/replay.acmi:1407` （帧 250，t=251s）。
  - `FAST_APPROACH`：`incoming/cr77_review/match_4272/replay.acmi:1521` （帧 271，t=272s）。
  - `EXTEND`：`incoming/cr77_review/match_4272/replay.acmi:1527` （帧 272，t=273s）。
  - `ZONE_RESET`：`incoming/cr77_review/match_4272/replay.acmi:1967` （帧 338，t=339s）。
  - `EXTEND`：`incoming/cr77_review/match_4272/replay.acmi:1992` （帧 342，t=343s）。
  - `ZONE_RESET`：`incoming/cr77_review/match_4272/replay.acmi:2487` （帧 416，t=417s）。
  - `EXTEND`：`incoming/cr77_review/match_4272/replay.acmi:2612` （帧 438，t=439s）。

**假设 A1（待验证）**：远距离来袭触发立即 `EXTEND` 与完全禁射，导致防御后重新投入太晚，被连续攻击压住。源码确实有该组合规则；两场 ACMI 没有本机雷达列表、拒射原因或内部阶段，因此尚不能确认它就是线上零出弹的唯一原因。

**检查 A1**：新增 `test_staged_defense.py`，用可控合法雷达观测与远距离来袭复现门控。原版在“保留合法反击窗口”断言失败；候选改为先 `CRANK_SUPPORT`，近威胁触发后锁定 `EXTEND`，验证近威胁禁射、失去本机雷达禁射、脱离锁定、清理与同帧更新幂等。这是合成机制检查，不是平台闭环回放。真实对照结果另见本轮实验报告。

本轮全部候选与未采用原因见 [CR77_EXPERIMENT_RESULTS.md](CR77_EXPERIMENT_RESULTS.md)。

**发现 A2（源码与合成样例已确认；线上因果待验证）**：首射前仅因队友有弹且未防御，就排除队友分配目标，没有检查队友是否具备合法发射窗口。`test_reachable_coverage.py` 中原版 2 项失败、2 项通过，修正候选 4 项通过。修正保留队友待确认请求和已经在空的导弹覆盖。

- match 4022，t=160s：`red_2→blue_2` 62.1 km，`red_1→blue_2` 75.0 km。位置证据：`incoming/cr77_review/match_4022/replay.acmi:806` （帧 159，t=160s）；`incoming/cr77_review/match_4022/replay.acmi:807` （帧 159，t=160s）；`incoming/cr77_review/match_4022/replay.acmi:809` （帧 159，t=160s）。这说明两机接战条件不同；该帧雷达可见性与真实目标分配仍缺少内部日志验证。
- match 4272，t=160s：`red_2→blue_2` 62.1 km，`red_1→blue_2` 75.0 km。位置证据：`incoming/cr77_review/match_4272/replay.acmi:806` （帧 159，t=160s）；`incoming/cr77_review/match_4272/replay.acmi:807` （帧 159，t=160s）；`incoming/cr77_review/match_4272/replay.acmi:809` （帧 159，t=160s）。这说明两机接战条件不同；该帧雷达可见性与真实目标分配仍缺少内部日志验证。

### 发现 B：提前首射及打光导弹仍不能保证取胜（已确认）

- match 5142：我方 6 枚，首射 `incoming/cr77_review/match_5142/replay.acmi:952` （帧 184，t=185s）；对手首射 t=168s。
- match 5196：我方 8 枚，首射 `incoming/cr77_review/match_5196/replay.acmi:902` （帧 178，t=179s）；对手首射 t=297s。
- match 5211：我方 8 枚，首射 `incoming/cr77_review/match_5211/replay.acmi:904` （帧 178，t=179s）；对手首射 t=297s。

**假设 B1（待验证）**：后续发射时机、目标转向和导弹支援质量不足。不能把 1 Hz 最小采样距离称为连续脱靶量，也不能据此声称取消支援就会变强。当前没有修改官方物理或命中判定。

## 首射和最近采样证据

表中的最近值优先采用 ACMI `MissileToTargetDistance`，仅在存在同秒目标采样时统计。该值不是命中判定。

| 对局 | 我方首射证据 | 我方全部导弹的最小采样距离及证据 |
|---|---|---|
| 3990 | `incoming/cr77_review/match_3990/replay.acmi:936` （帧 183，t=184s） | 179.5 m，`incoming/cr77_review/match_3990/replay.acmi:2657` （帧 416，t=417s） |
| 4022 | `incoming/cr77_review/match_4022/replay.acmi:946` （帧 183，t=184s） | 386.7 m，`incoming/cr77_review/match_4022/replay.acmi:2281` （帧 381，t=382s） |
| 4245 | `incoming/cr77_review/match_4245/replay.acmi:936` （帧 183，t=184s） | 345.3 m，`incoming/cr77_review/match_4245/replay.acmi:2746` （帧 433，t=434s） |
| 4272 | `incoming/cr77_review/match_4272/replay.acmi:946` （帧 183，t=184s） | 280.6 m，`incoming/cr77_review/match_4272/replay.acmi:2555` （帧 426，t=427s） |
| 5119 | `incoming/cr77_review/match_5119/replay.acmi:1069` （帧 204，t=205s） | 31.0 m，`incoming/cr77_review/match_5119/replay.acmi:2583` （帧 409，t=410s） |
| 5142 | `incoming/cr77_review/match_5142/replay.acmi:952` （帧 184，t=185s） | 5309.1 m，`incoming/cr77_review/match_5142/replay.acmi:2707` （帧 427，t=428s） |
| 5196 | `incoming/cr77_review/match_5196/replay.acmi:902` （帧 178，t=179s） | 2443.6 m，`incoming/cr77_review/match_5196/replay.acmi:2177` （帧 355，t=356s） |
| 5211 | `incoming/cr77_review/match_5211/replay.acmi:904` （帧 178，t=179s） | 15.7 m，`incoming/cr77_review/match_5211/replay.acmi:4274` （帧 684，t=685s） |

## 缺失证据和比较限制

- 8 场运行日志均因接口 HTTP 403 不可用；没有绕过权限。缺少逐帧本机雷达、动作请求与内部拒射原因。
- ACMI 的 `ManeuverType` 是实际机动，不能冒充行为树共享阶段。候选本地日志仍保留源码阶段名、节点与原因。
- CR7.6 交接包与本包没有“同一对手 ID/版本 + 同阵营”的匹配组。不能用这两包证明版本胜率改善。
- 未持有这四个对手的源码；本地 guardian、entry54 是已有策略代理，不是平台对手的重建。
- 新候选尚无平台对局与平台 ELO。线上是否改善必须等可比配对记录验证。

## 复现

```powershell
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/review_cr76_handoff.py --input incoming/cr77_review --player CR7.7 --output validation/cr77_handoff_review.json
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/report_cr77_review.py
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_review_handoff.py
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_platform_comparison.py
```
