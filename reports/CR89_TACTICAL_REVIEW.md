# CR8.9 战术实验记录

所有分支保留，无平台强度承诺。胜平负按被测方视角。

| 分支 | 有效局数 | 8.8 胜/平/负 | 分支胜/平/负 | 改善/退步 |
|---|---:|---|---|---|
| boundary | 24 | 12/12/0 | 12/12/0 | {'unchanged': 24} |
| terminal | 24 | 12/12/0 | 9/15/0 | {'unchanged': 19, 'regressed': 4, 'improved': 1} |
| split | 8 | 2/6/0 | 2/6/0 | {'unchanged': 8} |
| notch | 8 | 2/6/0 | 1/7/0 | {'unchanged': 7, 'regressed': 1} |
| contact | 8 | 2/6/0 | 0/7/1 | {'regressed': 2, 'unchanged': 6} |
| press_boundary | 24 | 12/12/0 | 11/10/3 | {'unchanged': 18, 'regressed': 5, 'improved': 1} |
| energy | 24 | 12/12/0 | 10/13/1 | {'regressed': 4, 'unchanged': 19, 'improved': 1} |

## 解释与限制

boundary 将独立决策中的 EXTEND 接到侧向边界避让；25 km/25 s 内的逼近威胁仍优先直接逃逸。
terminal 按己方导弹位置与已见目标距离控制支援；split 协调两机目标；notch 远距侧切、近距后撤；contact 延长首接敌侧向接近；press_boundary 将边界修复与 48 km/48 s 防御触发组合。
导弹配置 uplink_required=false 只能说明不强制上行链路；配置仍有上行接收器，不能据此断言持续更新无用。
同场景、同对手源码哈希和阵营可比，但种子未受控。合成对手只覆盖部分行为。没有平台 ELO 变化记录。

## 实际边界决策引用

- boundary，局 `experiments\20261129_204121_cr89_boundary_screen\001_hold48proxy87_blue`：`experiments\20261129_204121_cr89_boundary_screen\001_hold48proxy87_blue\blue.jsonl:467`，帧秒 467.0，共 28 帧。
- boundary，局 `experiments\20261129_204121_cr89_boundary_screen\002_SkateGuard_v3_6_0_red`：`experiments\20261129_204121_cr89_boundary_screen\002_SkateGuard_v3_6_0_red\red.jsonl:664`，帧秒 664.0，共 28 帧。
- boundary，局 `experiments\20261129_204121_cr89_boundary_screen\003_SkateGuard_v3_6_0_blue`：`experiments\20261129_204121_cr89_boundary_screen\003_SkateGuard_v3_6_0_blue\blue.jsonl:610`，帧秒 610.0，共 14 帧。
- boundary，局 `experiments\20261129_204121_cr89_boundary_screen\004_SkateGuard_v3_9_1_red`：`experiments\20261129_204121_cr89_boundary_screen\004_SkateGuard_v3_9_1_red\red.jsonl:519`，帧秒 519.0，共 6 帧。
- boundary，局 `experiments\20261129_204121_cr89_boundary_screen\005_SkateGuard_v3_9_1_blue`：`experiments\20261129_204121_cr89_boundary_screen\005_SkateGuard_v3_9_1_blue\blue.jsonl:389`，帧秒 389.0，共 15 帧。
- boundary，局 `experiments\20261129_204121_cr89_boundary_screen\006_cr77_guardian_red`：`experiments\20261129_204121_cr89_boundary_screen\006_cr77_guardian_red\red.jsonl:706`，帧秒 706.0，共 15 帧。
- boundary，局 `experiments\20261129_204121_cr89_boundary_screen\007_cr77_guardian_blue`：`experiments\20261129_204121_cr89_boundary_screen\007_cr77_guardian_blue\blue.jsonl:595`，帧秒 595.0，共 65 帧。
- boundary，局 `experiments\20261129_204526_cr89_boundary_holdout\003_cr77_entry54_blue`：`experiments\20261129_204526_cr89_boundary_holdout\003_cr77_entry54_blue\blue.jsonl:601`，帧秒 601.0，共 56 帧。
- boundary，局 `experiments\20261129_204526_cr89_boundary_holdout\004_offset66proxy_red`：`experiments\20261129_204526_cr89_boundary_holdout\004_offset66proxy_red\red.jsonl:505`，帧秒 505.0，共 4 帧。
- boundary，局 `experiments\20261129_204526_cr89_boundary_holdout\005_offset66proxy_blue`：`experiments\20261129_204526_cr89_boundary_holdout\005_offset66proxy_blue\blue.jsonl:499`，帧秒 499.0，共 4 帧。
- boundary，局 `experiments\20261129_204526_cr89_boundary_holdout\006_long67support55_red`：`experiments\20261129_204526_cr89_boundary_holdout\006_long67support55_red\red.jsonl:616`，帧秒 616.0，共 33 帧。
- boundary，局 `experiments\20261129_204526_cr89_boundary_holdout\007_long67support55_blue`：`experiments\20261129_204526_cr89_boundary_holdout\007_long67support55_blue\blue.jsonl:617`，帧秒 617.0，共 55 帧。
- boundary，局 `experiments\20261129_204526_cr89_boundary_holdout\009_SkateGuard_v3_2_0_blue`：`experiments\20261129_204526_cr89_boundary_holdout\009_SkateGuard_v3_2_0_blue\blue.jsonl:692`，帧秒 692.0，共 16 帧。
- press_boundary，局 `experiments\20261129_205313_cr89_press_boundary_screen\001_hold48proxy87_blue`：`experiments\20261129_205313_cr89_press_boundary_screen\001_hold48proxy87_blue\blue.jsonl:467`，帧秒 467.0，共 28 帧。
- press_boundary，局 `experiments\20261129_205313_cr89_press_boundary_screen\002_SkateGuard_v3_6_0_red`：`experiments\20261129_205313_cr89_press_boundary_screen\002_SkateGuard_v3_6_0_red\red.jsonl:487`，帧秒 487.0，共 18 帧。
- press_boundary，局 `experiments\20261129_205313_cr89_press_boundary_screen\003_SkateGuard_v3_6_0_blue`：`experiments\20261129_205313_cr89_press_boundary_screen\003_SkateGuard_v3_6_0_blue\blue.jsonl:490`，帧秒 490.0，共 5 帧。
- press_boundary，局 `experiments\20261129_205313_cr89_press_boundary_screen\004_SkateGuard_v3_9_1_red`：`experiments\20261129_205313_cr89_press_boundary_screen\004_SkateGuard_v3_9_1_red\red.jsonl:372`，帧秒 372.0，共 43 帧。
- press_boundary，局 `experiments\20261129_205313_cr89_press_boundary_screen\005_SkateGuard_v3_9_1_blue`：`experiments\20261129_205313_cr89_press_boundary_screen\005_SkateGuard_v3_9_1_blue\blue.jsonl:377`，帧秒 377.0，共 8 帧。
- press_boundary，局 `experiments\20261129_205313_cr89_press_boundary_screen\006_cr77_guardian_red`：`experiments\20261129_205313_cr89_press_boundary_screen\006_cr77_guardian_red\red.jsonl:467`，帧秒 467.0，共 46 帧。
- press_boundary，局 `experiments\20261129_205313_cr89_press_boundary_screen\007_cr77_guardian_blue`：`experiments\20261129_205313_cr89_press_boundary_screen\007_cr77_guardian_blue\blue.jsonl:555`，帧秒 555.0，共 28 帧。
- press_boundary，局 `experiments\20261129_205323_cr89_press_boundary_holdout\004_offset66proxy_red`：`experiments\20261129_205323_cr89_press_boundary_holdout\004_offset66proxy_red\red.jsonl:591`，帧秒 591.0，共 41 帧。
- press_boundary，局 `experiments\20261129_205323_cr89_press_boundary_holdout\005_offset66proxy_blue`：`experiments\20261129_205323_cr89_press_boundary_holdout\005_offset66proxy_blue\blue.jsonl:611`，帧秒 611.0，共 38 帧。
- press_boundary，局 `experiments\20261129_205323_cr89_press_boundary_holdout\006_long67support55_red`：`experiments\20261129_205323_cr89_press_boundary_holdout\006_long67support55_red\red.jsonl:637`，帧秒 637.0，共 47 帧。
- press_boundary，局 `experiments\20261129_205323_cr89_press_boundary_holdout\007_long67support55_blue`：`experiments\20261129_205323_cr89_press_boundary_holdout\007_long67support55_blue\blue.jsonl:625`，帧秒 625.0，共 50 帧。
- press_boundary，局 `experiments\20261129_205323_cr89_press_boundary_holdout\008_SkateGuard_v3_2_0_red`：`experiments\20261129_205323_cr89_press_boundary_holdout\008_SkateGuard_v3_2_0_red\red.jsonl:696`，帧秒 696.0，共 3 帧。

## 测试命令

```powershell
$env:PYTHONDONTWRITEBYTECODE="1"
D:\python312d\python.exe scripts/test_cr89_tactical.py
D:\python312d\python.exe scripts/report_cr89_trials.py
```

完整逐局原版/候选结果和文件引用见 validation/cr89_comparison.json。所有实验目录保留源码快照、metadata、决策、原始帧和回放。

## 本轮结论

本轮没有达到用户要求的明显增强；不生成新的 CR8.9 发布包，不覆盖 CR8.8。
boundary 的完整 24 局胜平负逐条件均与 CR8.8 相同，不能把已有胜局算作新收益。
terminal 虽改变了部分交战轨迹，却净减少三胜；notch/contact 也出现退步。
press_boundary 需按完整结果判定，已经观察到对原版 CR8.1 的红蓝新败局，因此不推荐提交。
energy 用发射高度/速度收紧远射门槛，在本轮对原版 CR8.4 红方出现新败局；未作为发布策略。
边界实验 commit 会先记录基类选择再记录覆盖后的选择；日志可能同帧同机出现两条，最后一条才是最终选择。未将该实验作为生产版本。

## 下一步应解决的证据缺口

对原版 8.1 红方基线中八枚己方导弹全部为 missed：
`experiments/20261129_202442_cr88_follow62_screen/002_SkateGuard_v3_6_0_red/missile_outcomes.json:2` 起逐弹保留官方 missed 事件，最近脱靶距离仍约 4.7 km。
这支持检查射击几何/目标回避后再入时机；无法单凭脱靶距离确定制导丢失或能量不足。下一轮应结合每弹速度、目标转向、支援状态逐帧诊断，再提出新机制。

逐弹结构化证据：`validation/cr89_launch_evidence.json`。重建命令：

```powershell
D:\python312d\python.exe scripts/diagnose_launch_energy.py experiments/20261129_202442_cr88_follow62_screen/002_SkateGuard_v3_6_0_red --side red --output validation/cr89_launch_evidence.json
```

测试：scripts/test_cr89_tactical.py 共 10 项通过；边界分支另跑 test_agent.py 的 6 项接口/状态用例通过。
实验源码生成器：scripts/build_cr89_trials.py、build_cr89_notch.py、build_cr89_contact.py、build_cr89_pressure.py、build_cr89_energy.py。
