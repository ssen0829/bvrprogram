# CR8.5 候选 / SkateGuard 3.10.0

提交包：`dist/UNPUBLISHED_SkateGuard_v3_10_0.zip`。本轮修复局内判断失效问题；没有测得总体胜平负提升，尚无新版平台 ELO。

## 最新平台证据

已下载 CR8.4 全部 124 条记录：63 胜、17 负、42 平，另 2 场自对局。规范化后只有 56 条独立轨迹（含自对局），重复记录不能作为独立样本。
按相同对手 ID、我方阵营各取最近一场，共 56 格：CR8.1 为 36 胜 13 平 7 负；CR8.4 为 37 胜 14 平 5 负。非随机配对，种子未知，不能推导代码导致的 ELO 变化。
CR8.4 对第一组-5.0.11 红方五平、蓝方五胜；对第一组-ver5.2 红方五负、蓝方五平；对第四次提交v2 红方五胜、蓝方五负；对第四次提交红方五平、蓝方五负。保留重复场次和阵营，不将重复结果当五个独立证据。
逐局 ID、原始 ACMI 行号、发射帧和距离见 `reports/CR85_PLATFORM_REVIEW.md`；原始 metadata 和回放在 `incoming/cr84_review/match_<id>/`，完整下载清单在该目录 manifest.json。
例如 match 8708：ACMI 行 843 / 167 秒我方发射，行 900 / 176 秒对手发射，最终红蓝 1:2。match 8688、8687 是我方蓝方对第四次提交v2、第四次提交的 0:1 败局。
82 场运行日志不可用（HTTP 403）；其余 42 场只有启动等后端内容，均缺少 Player 阶段和门限决策日志。因此平台败局是否由下述问题引起，仍待验证。

## 已确认问题与修复

旧版先将目标判定为早期避弹目标，后来即使观测到该目标发射导弹，也不会撤销已有分类及对应战术撤离。新版在收到矛盾证据后清除该目标分类、证据和关联撤离，并记录 response_revised / adaptive_withdrawal_revised；其他目标和来弹防御保持原逻辑。
修改位于 `releases/SkateGuard_v3_10_0/revision310_core/revision.py`；不使用对手名称、未来帧或敌机真值。每局 reset 清空记录，同帧重复更新有保护。
回归用例 `scripts/test_revision85.py::RevisionChecks.test_new_enemy_launch_revokes_passive_response_memory` 在旧版 3.9.1 断言失败，新版通过；另测不同目标开火时不误删分类。旧版失败结果保存于 `validation/cr85_release_audit.json`。

本地完整对局实际触发的修正事件（路径即局 ID，帧为仿真秒）：
- `experiments\20261129_120928_cr85_revision\002_baitproxy84_red\red.jsonl:306`，帧 306.0，`response_revised`。
- `experiments\20261129_120928_cr85_revision\002_baitproxy84_red\red.jsonl:306`，帧 306.0，`adaptive_withdrawal_revised`。
- `experiments\20261129_120928_cr85_revision\003_baitproxy84_blue\blue.jsonl:434`，帧 434.0，`response_revised`。
- `experiments\20261129_120928_cr85_revision\003_baitproxy84_blue\blue.jsonl:434`，帧 434.0，`adaptive_withdrawal_revised`。

## 改动前后对照

| 指标 | 3.9.1 | 3.10.0 |
|---|---|---|
| 有效局数 / 错误局数 | 14 / 0 | 14 / 0 |
| 胜 / 平 / 负 | 7 / 6 / 1 | 7 / 6 / 1 |
| 新版本平台 ELO 变化 | — | 未评测 |

同组条件涵盖 3.6、3.2、Grind、Guardian、Entry54 以及两种合成压力对手，均含红蓝两侧。合成对手并非平台对手的源码或已验证克隆。最终发布源码额外重跑两场压力用例，1 胜 1 平，与候选一致。完整逐场结果见 `validation/cr85_comparison.json`。

| 对手 | 旧版红 / 蓝 | 新版红 / 蓝 |
|---|---|---|
| releases/SkateGuard_v3_6_0/player.py | draw (2:2) / draw (2:2) | draw (2:2) / draw (2:2) |
| experiments/cr84/baitproxy84/player.py | win (1:0) / draw (0:0) | win (1:0) / draw (0:0) |
| benchmarks/cr77_entry54/player.py | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| releases/SkateGuard_v3_2_0/player.py | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| grind | win (1:0) / win (0:1) | win (1:0) / win (0:1) |
| benchmarks/cr77_guardian/player.py | draw (2:2) / draw (2:2) | draw (2:2) / draw (2:2) |
| experiments/cr83/offset66proxy/player.py | loss (1:2) / draw (2:2) | loss (1:2) / draw (2:2) |

比分均按红:蓝。新版本修正了可复现的状态错误，但这组对照没有显示更高胜率。

## 淘汰的策略

- 提前至 62 km 首射、54 km 补射：压力样例原胜局变平，淘汰。
- 无合法目标时优先最近目标：压力样例原胜变平、原平变负，淘汰。
- 将硬覆盖分配改为距离软惩罚：初筛相同，留出检查对 3.2 两胜变两平，淘汰。
- 首射 54 km、补射 50 km：原压力胜局变平，淘汰。

## 验证与复现

发布审计通过 107 次测试执行（含继承用例的重复执行，并非同数量独立用例）。覆盖跨局清理、同帧保护、观测隔离、合法发射、终局条件及本次回归。
1500 步合成性能检查 p99 0.612 ms；不能代替平台超时评测。ZIP 已做 CRC、逐字节源码一致性、解包导入和标准库依赖检查。

```powershell
$env:PYTHONDONTWRITEBYTECODE="1"
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_revision85.py
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_cr85.py
D:\python312d\python.exe scripts/review_cr85_platform.py
D:\python312d\python.exe scripts/report_cr85.py
```

包大小：41622 字节。SHA256：`b3d8388503c00b81badbd1052c2a6a42146ba3161decc2e6264b6f6fcc559a48`。
下载仅使用只读接口；未创建平台对局或上传 Player，未绕过日志权限。提交包不含下载会话、账号凭据或私有配置。
