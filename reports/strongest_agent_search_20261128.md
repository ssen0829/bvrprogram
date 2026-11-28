# 最强版搜索：平台证据 → 相位机缺陷 → 防御门控（2026-11-28）

## 0. 一句话结论

平台数据揭示 Wall 血统的两个结构性问题：**脱离-再投入循环卡死**（CR7.6 蓝方 5 连负的直接原因）和**防御门控被压迫型对手利用**（本地压迫者 2:0 双杀所有旧版本）。修复后候选 `fight2` 在保留 1.0 全部已验证参数的前提下，红方对 CR7.6 打出 2:0 完胜（1.0 只有 2:1 窄胜）且本地零回归。**平台效应未验证。**

### 0.1 ELO 决策框架（2026-11-28 补充）

用户指出平局几乎不加分——平台数据确认并放大了这一点（1.0 的 46 场真实系数）：
**胜 +12.33 / 平 -1.15 / 负 -21.59**。一场负局约等于两场胜局。

各本地战绩按 ELO 期望（每 12 局）重新排名：

| 战绩 | ELO 期望 |
|---|---|
| 7 胜 5 平 0 负 | +80.6 |
| 6 胜 5 平 1 负 | +46.6 |
| 4 胜 8 平 0 负 | +40.1 |
| 7 胜 2 平 3 负 | +19.2 |
| 5 胜 4 平 3 负 | -7.7 |

结论：**负场数优先于胜场数**。1.0 平台净 +276.27 中，5 负吃掉 -107.96；把 5 负变平局即使牺牲 20% 胜场，净 ELO 仍可达 +305 以上。候选裁决改用此框架。

## 1. 证据链

### 1.1 CR7.6（v3.2 同源）135 场平台数据

- 133 场外战：67 胜 37 平 29 负，净 +285.68，ELO 1500 → 1785.68。
- **红蓝严重不对称**：红 63 场 34 胜 27 平 2 负；蓝 70 场 33 胜 10 平 27 负。
- 同对手 10 场（5 红 5 蓝）完全由红蓝身份决定：对 `v` 红 5 胜蓝 5 负；对 airprofly-v3.8 红 5 平蓝 5 胜。
- match_2133（蓝方负）：蓝方幸存者 310 s 后一弹未发，344 s 进入 OUT，威胁距离卡在 DOR(45)/MRR(50) 之间，OUT↔RECOMMIT 循环到 470 s 被击落。

### 1.2 平台场景 = 本地场景

平台回放出生点（红 lon 1.008/1.268，蓝 lon 3.429/3.704）与本地 `2v2_six_dof_bt.txt` 一致。本地评测可以复现平台机制，且本地有逐帧相位日志（平台 pod_logs 为空）。

### 1.3 相位机卡死（本地全日志确认）

每个 12 局实验都有 1-3 场 OUT↔RECOMMIT 循环。代码路径：OUT 满 `out_max_s` 才再投入；再投入若 inside DOR 且 age ≥ `abort_cooldown_s` 立即中止回 OUT。当敌人把距离压在 DOR 内、我方又到不了 MRR 时，循环永不解锁、永不开火。

**修复（escape_fight）**：OUT 满时若威胁仍在 MRR 内（脱离失败），进入“战斗再投入”，RECOMMIT 不再因 inside DOR 中止。单元测试（`scripts/test_escape_fight.py`）用合成状态复现 2133 卡死：基线中止回 OUT、修复转 COMMIT，6/6。

### 1.4 压迫者与防御门控

本地构造压迫者 presser2（DOR 31 km、射后不 crank、62 km 迎头首射）复现平台 `v` 的节奏打法。结果：

| 版本 | 对 presser2 | 我方发射 |
|---|---|---|
| 1.0 (v3.3) | 0:2 双负 | **0 发** |
| deepdor31（仅 DOR 31） | 0:2 双负 | 0 发 |
| pressor（DOR 31 + 无 crank + 战斗再投入） | 0:2 双负 | 0 发 |
| pressor62（+ 62 km 首发） | 0:2 双负 | 0 发 |
| pressor62x（62/54/35 全包线） | 两平 | — |
| **shoot_through（防御不封发射 + 战斗再投入）** | **2:0 双胜** | 5 发，1 杀 |

机制：压迫者 ~175 s 的 59 km 齐射触发我方防御（182 s），旧版防御门控封死发射窗口；我方 194 s 进入 50 km 发射窗时恰被「inside DOR」中止——**全场 0 发射**。shoot_through 在 188 s 防御中照常齐射（47.9 km），第一波导弹飞向压迫者 → 其自身进入防御 → 节奏反转；我方保持 44-49 km 远距离持续输出，压迫者 6 发全失，613 s 我方 49.4 km 弹击杀。

### 1.5 阈值校准：为什么 shoot45

shoot_through 对 1.0：两场同归于尽平局（343 s，双方 0:0）——势均力敌。
shoot_through 12 局套件：**5 胜 4 平 3 负**，对 3.0 两场全负（1.0 是两胜）。

逐发射威胁距离分析：
- 对压迫者（胜）：防御中发射时威胁 54.3-56.0 km（TTC 触发的远段防御）。
- 对 3.0（负）：423/646 s 的防御中发射时威胁 43.9/44.9 km（距离触发的近段防御），随后被击杀。

**shoot45**：防御分两段——威胁仍在 `threat_range_m`（45 km）之外时不封锁发射（对手的周期远射不能再把本机永久压在防御态）；威胁进入 45 km 内恢复封锁，优先完成防御机动。

## 2. shoot45 候选

- 基线：`releases/SkateGuard_v3_3_0/`（1.0，平台最强证据版）。
- 改动：① 防御门控按 45 km 分两段（上节）；② 战斗再投入（1.3 节）。
- 参数与 1.0 完全相同：发射 50/46/32 km、防御 45 km/45 s/urgent 32 km、DOR 45 km、crank 35 s。
- 被否定的路线：62 km 早手（平台 2.0 已验证降级）、深 DOR（ultrapress 0:2）、无 crank（pressor 套件 7W2D3L 更不稳）、两机集火（focus_pair 3W5D4L）。

## 3. 本地验证

| 项目 | 结果 |
|---|---|
| `test_escape_fight.py`（相位机，含 2133 卡死复现与无弹中止保留） | 7/7 |
| `test_postmatch_review.py`（PM-DEF-001 按威胁距离分级后） | 7/7 |
| escape_fight 12 局固定对手套件 | 6 胜 5 平 1 负（与 1.0 逐场一致） |
| escape_fight 对 presser2 | 0:2 双负（与 1.0 相同） |
| shoot_through 对 presser2 | 2:0 双胜 |
| shoot_through 对 1.0 | 两场同归于尽平局 |
| shoot_through 12 局套件 | 5 胜 4 平 3 负（对 3.0 两负） |
| shoot45 对 presser2 | 0:2 双负（阈值把发射也封了） |
| shoot45 对 3.0 / 3.1 | 3.0 一胜一平；3.1 一胜一负 |
| shoot45 12 局套件 | 4 胜 8 平 0 负 |
| fight2 12 局套件 | 6 胜 5 平 1 负（与 1.0 逐场一致） |
| fight2 对 3.0 / 3.1 | 3.0 一胜一平；3.1 一胜一负 |
| shield（shoot45 + fight2 再投入）12 局套件 | 4 胜 7 平 1 负（ELO 期望 +19.6，低于 fight2） |
| shield 对 presser2 | 0:2 双负（阈值闸门仍封死发射） |
| shield 对 v3.2 | 红 2:0 完胜 / 蓝 1:2 负（同 fight2） |
| counter（fight2 + 防御不封发射）对 v3.2 | **0 胜 4 负，全输，淘汰** |
| counter 对 3.0 | 0 胜 2 负 |
| counter 12 局套件 | 5 胜 4 平 3 负 |
| 1.0 12 局参考 | 6 胜 5 平 1 负 |

### 3.1 对 CR7.6（v3.2）的直接对照（共 24 场）

| 版本 | 执红 | 执蓝 | 合计 |
|---|---|---|---|
| 1.0 | 2 胜（2:1，720 s） | 2 负（1:2） | 2 胜 2 负 |
| escape_fight | **3 胜（2:0，677 s）** | 3 负（1:2） | 3 胜 3 负 |
| fight2 | **2 胜（2:0，677 s）** | 2 负（1:2） | 2 胜 2 负 |
| counter | 2 负（1:2） | 2 负（1:2） | **0 胜 4 负** |

- 红方在该配对 7 战全胜（除 counter），蓝方 0 胜：**胜负由红蓝身份决定**。
- 版本差异只在红方胜的质量：escape_fight/fight2 的 2:0 完胜（677 s 结束战斗）对比 1.0 的 2:1 拖满 720 s——战斗再投入在追着打完。
- 蓝方诅咒（对 v3.2 红方 1:2）所有版本都未破解：链条是 62 km 先手齐射 -> 我方防御 -> 防御门控封发射 -> 转身期反压中止循环。counter 拆掉防御门控后连红方都输了（防御机动被己方发射连累），证明该门控对 3.2 类对手是必要的。

**最终交付：fight2**（`dist/fight2.zip`，36,219 字节，
SHA256 `6b7c8fcc0548246a6fcc7eb1de263e0a260467411da18a3c4c4325f4e1246abd`）。
= escape_fight + 有弹转身交战；本地证据全面不劣于 escape_fight，且多修一种卡死变体。

按 ELO 决策框架（胜 +12.33 / 平 -1.15 / 负 -21.59，取自 1.0 平台真实系数）复核：
fight2 的 6W5D1L（期望 +46.6/12 局）高于所有"少输版"（shoot45 +40.1、shield +19.6）
与所有"多胜多负版"（pressor +19.2）。shield/shoot45 的阈值闸门减少的胜场比避免的
负场多——本地证伪了"纯少输"路线。理论上限 7W5D0L（+80.6）本地存在（v3.5），
但 v3.5 上平台后是 13W4D5L——本地战绩向平台的迁移不可靠，最终裁决仍以平台小样本为准。

## 3.2 主办方规则澄清与终局模式（2026-11-28 晚）

主办方澄清终局条件：① 一方飞机+弹总数为 0；② 时间到上限。

- 零弹飞机仍是有效比分资产（无弹撤离行为保持）。
- 击杀最后一架敌机后敌方在我空导弹仍可杀伤：防御读 raw 导弹、与击杀无关，
  结构上继续工作；本地 12 场无"杀后仍有敌弹"实证场景，标记为结构验证。
- 落后方时间到前唯一翻盘路径是终局强杀扳平（平局 ≈ 0 分 vs 负局 -21 分）。

新增候选 `endgame`（fight2 + 终局压迫）：剩余 < 180 s、机数落后、有弹时跳过
COMMIT/SUPPORT 的 inside-DOR 脱离中止，持续压迫。本地验证：12 局套件 6W5D1L
与 fight2 逐场一致（零回归）；对 3.1 蓝方 720 s 落后负局中终局模式确实触发
（最后 180 s 相位稳定 COMMIT、0 次中止、持续 FAST_APPROACH），但风筝型对手
把距离保持在 ~50 km、卡在全部发射限制之外，未转化为击杀。后续消融
endgame_v2/v3（终局冷态限制放宽 46/55 km）本地同样无效，未纳入。

**交付更新：`dist/endgame.zip`（36,584 字节，SHA256
`ae899912d60522c999064da9f95507daedbc2ac53132f67feda1a950f46cdbb3`）**
= fight2 + 终局压迫。终局模式是规则澄清下的正确教义、零回归；
平台异构对手下是否有收益未验证，上传建议名「天穹战机2.3（终局压迫）」。

## 4. 限制与风险

- 所有本地结论来自确定性场景；平台对手（v、3.0 风格）由本地合成压迫者近似，不是同一代码。
- shoot_through 对 1.0 是互灭平局；shoot45 的阈值改动能否在对 3.0 时不重演 shoot_through 的败局，仅由本地 2 场对局支撑。
- 平台 1.0 仍是唯一有平台战绩证据的版本（32 胜 9 平 5 负，净 +276.27，ELO 1776.27）。
- **上传前先打小样本（10-20 场）**，与 1.0 同窗口对比；低于 1.0 即回退。

## 5. 复现

```powershell
cd E:\bvrprogram-ds
$python = '.\bvr-mission-20261126\.venv\Scripts\python.exe'
& $python scripts/test_escape_fight.py
& $python scripts/test_postmatch_review.py
& $python scripts/package.py --agent releases/candidates/shoot45 --validate-only
& $python scripts/evaluate.py --agent releases/candidates/shoot45/player.py `
    --opponents grind wall releases/SkateGuard_v3_1_0/player.py releases/SkateGuard_v3_0_0/player.py releases/SkateGuard_v2_1_0/player.py releases/SkateGuard_v2_0_0/player.py `
    --repeats 1 --port 19943 --label shoot45_check
& $python scripts/postmatch_review.py --experiment experiments/<实验目录> --self-check --agent releases/candidates/shoot45/player.py
```

## 6. 文件

- `releases/candidates/escape_fight/`：战斗再投入修复（已 12 局验证无回归）。
- `releases/candidates/shoot_through/`：防御不封发射 + 战斗再投入（对压迫者 2:0）。
- `releases/candidates/shoot45/`：阈值化 shoot-through + 战斗再投入（当前推荐）。
- `releases/candidates/presser2/`：合成压迫者（验证用对手）。
- `scripts/test_escape_fight.py`、`scripts/postmatch_review.py`（PM-DEF-001 分级）。
- 平台数据：`handoff/cr76_review/`、`handoff/cr76_rows.json`、`platform_replays/`。
