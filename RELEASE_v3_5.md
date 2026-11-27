# 天穹战机1.1（稳版，SkateGuard_v3_5_0）

- 日期：2026-11-27
- 基线：`releases/SkateGuard_v3_2_0_trace/`（3.2 selective62 + frame/jets）
- 平台 1.0：`releases/SkateGuard_v3_3_0/`（平台外战 32 胜 9 平 5 负，行为与上传时间推断）
- 激进实验版：`releases/SkateGuard_v3_4_0/`（首发 62/≤60° + 防御 55；**本次不建议上传**）
- **本版（稳版）**：`releases/SkateGuard_v3_5_0/`，内部包名 `engage_safe62_core`
- 提交包：`dist/SkateGuard_v3_5_0.zip`
  - 37,417 字节
  - SHA256：`6ed265445eba3208ebdd0cc2fea60f464525a4a6fbdd379d1423058ff472d552`
  - Python 源码指纹（仅 `.py`）：`bbad35855336dcae21314c167dfa2fa0f94805c22139e007458b1b28e17f74ad`

## 1. 改动

相对 1.0（v3.3）：

| 项 | 1.0 | 稳版 |
|---|---|---|
| 每个 (本机, 目标) 的首发 | 50 km 迎头 | **62 km，仅 aspect ≤45°** |
| 后续弹 | 50 / 46 / 32 km | 50 / 46 / 32 km（不变） |
| 威胁距离 / TTC / 保持 | 45 km / 45 s / 8 s | **55 km / 55 s / 8 s** |
| urgent（EXTEND） | 32 km | **40 km** |

「稳」体现在触发条件收敛：只有目标几乎正迎头（≤45°）才允许首发 62 km；斜向或规避目标仍走 1.0 的 50/46/32 km 包线。首发判定只使用本机 `last_shot` / `cycle_shots`，不读对手动作标签或真值。保留 trace 日志字段。

## 2. 本地结果（固定场景，红蓝各一场）

12 局：Grind、Wall、3.1、3.0、2.1、2.0，每个对手红蓝各一。

| 项 | 数值 |
|---|---|
| 胜 / 平 / 负 | **7 / 5 / 0** |
| 同分 ELO 比较值（不是平台预测） | **+144** |
| 逐对手 | Grind 2 胜；Wall 2 胜；3.1 一胜一平；3.0 两胜；2.1 两平；2.0 两平 |

直接对照：

| 对局 | 结果 |
|---|---|
| 稳版 vs 1.0（v3.3） | **1 胜 1 平 0 负**（红 2:1，蓝 2:2） |
| 稳版 vs 1.1 激进版（v3.4） | **两平 0 负** |

同对手集对比：

| 版本 | 12 局 | 同分 ELO 比较值 |
|---|---|---|
| 1.0（v3.3） | 6 胜 5 平 1 负 | +80 |
| 1.1 激进版（v3.4） | 7 胜 5 平 0 负 | +144 |
| **稳版（v3.5）** | **7 胜 5 平 0 负** | **+144** |

稳版与激进版在测试集上结果相同，但稳版的首发触发更严格（≤45°），理论上更少浪费远弹，因此选稳版提交。

## 3. 平台依据

天穹1.0（v3.3）已下载 46 场外战：32 胜 9 平 5 负（69.6%）。

- 胜局：我方平均发射 42.7 km、1.12 命中/场；敌方 59.4 km、0.47/场。
- 败局：敌方首发 152–174 s、7.8 发/场；我方 235–284 s、0.4 命中/场。

稳版的早手修复就是针对这 80–100 秒的首射差；但它**尚未上平台验证**。

### 平台结果（2026-11-27，上传名「天穹战机2.0」）

24 场（外战 22，自战 2）：**13 胜 4 平 5 负，净 +70.84 ELO**；同期 1.0 为 46 场 32 胜 9 平 5 负、净 +276.27。2.0 最新 ELO 1570.84，1.0 为 1776.27。

- 首射从 253.3 s 提前到 212.1 s，但首射命中率从 37.0%（17/46）降到 18.2%（4/22）。
- 败局 5 场：我方 26 发 1 中（3.8%），敌方 45.8 km 发射、6.4 发/场、1.2 命中/场。
- 对 `EXTEND` 目标发射 28 发，0 命中；对 `FAST_APPROACH` 22.2%，`DIRECT_APPROACH` 26.1%。
- 2.0 对第一组-第二版-2 从 1.0 的两负变为两胜，但两胜都来自 314 s 的 59 km 长射命中，不是 217–218 s 的第一发。

结论：本版平台表现低于 1.0，**不应继续作为主力**；主力回退 1.0。完整逐场数据见 `reports/tianqiong2_platform_20261127.md`。

## 4. 验证与限制

- `package.py --validate-only`：通过（依赖、动作契约、解压后新进程导入）。
- `test_agent` 6/6；`test_independent` 13/13（1 跳过）。
- `postmatch_review.py` 对 12 局实验：0 已确认问题、0 缺失证据。
- 12 局无错误、无自战；重复确定性对局不作为独立泛化样本。
- 对 2.1/2.0 仍是 4 平，说明对老规避型对手转化不足；这是已知权衡。
- 1.0 的平台 69.6% 是已发生事实；稳版是定向修复假设，不能保证平台排名提升。

### 追加消融（2026-11-27，同一 12 局对手集）

| 变体 | 12 局 | 结果与处理 |
|---|---|---|
| `max3`（同目标在空 3 发） | 7 胜 5 平 0 负 | 与稳版同分，无增益，淘汰 |
| `support20`（射后支援 35→20 s） | 6 胜 5 平 1 负 | 新增 3.1 红负，淘汰 |
| `latepress`（420 s 后收紧发射/防御） | 6 胜 5 平 1 负 | 新增 3.1 负场，未转化平局，淘汰 |
| `focus_pair`（两机集火同一目标） | 3 胜 5 平 4 负 | 对 3.1/3.0 全负，淘汰 |

这些变体都没有超过稳版的本地 7/5/0；它们使用同一组确定性场景，不构成新的独立泛化样本。`focus_pair` 的失败说明方位分配（左机对左、右机对右）是必要的：强行集火会让另一架敌机获得自由射击窗口。稳版随后以「天穹战机2.0」上传，平台 22 场外战 13 胜 4 平 5 负、净 +70.84，低于 1.0，因此本地 7/5/0 不能作为平台优势证据。

## 5. 提交建议

1. **主力回退 1.0**（`releases/SkateGuard_v3_3_0/`）；2.0 已上传并低于 1.0，不要继续用它打排名。
2. **不要上传 v3.4 激进版**；它只作实验记录。
3. 若要试 2.1 修正版，用 `dist/hold55hot.zip`（36,233 字节，SHA256 `73bad16f9c3add6c4935ffd37c82bab776e80356b6cb86cf6b9ba8822713f929`）：撤掉 62 km 早手、非迎头压到 32 km、保留 55 km 防御。先打 10–20 场，和 2.0 对比首射命中率、败局发射数和第一组 ver5.x 的命中；低于 2.0 就回退。
4. 回退包：1.0 的 ZIP SHA256 为 `ab6ec5b9d1c0698818ec8b54c3d11edbfd5579ce15fc2e243afd24a3e5c37b34`。
5. 平台 ELO before/after 从平台记录读取；本报告没有平台排名结论。

## 6. 复现

```powershell
cd E:\bvrprogram-ds
$python = '.\bvr-mission-20261126\.venv\Scripts\python.exe'

& $python scripts/package.py --agent releases/SkateGuard_v3_5_0
& $python scripts/test_agent.py
& $python scripts/test_independent.py
& $python scripts/evaluate.py --agent releases/SkateGuard_v3_5_0/player.py `
    --opponents grind wall releases/SkateGuard_v3_1_0/player.py releases/SkateGuard_v3_0_0/player.py releases/SkateGuard_v2_1_0/player.py releases/SkateGuard_v2_0_0/player.py `
    --repeats 1 --port 19942 --label v35_check
& $python scripts/postmatch_review.py --experiment experiments/<实验目录> --self-check --agent releases/SkateGuard_v3_5_0/player.py
```

紧凑结果：`validation/v3_5_local_results.json`；平台回放摘要：`validation/tianqiong_platform_summary_20261127.json`。
