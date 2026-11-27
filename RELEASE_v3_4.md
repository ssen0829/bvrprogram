# 天穹战机1.1（SkateGuard_v3_4_0）：首发长射 + 近距收口

- 日期：2026-11-27
- 基线：`releases/SkateGuard_v3_2_0_trace/`（3.2 selective62 + frame/jets 日志）
- 上一版：`releases/SkateGuard_v3_3_0/` = 平台「天穹战机1.0」（按上传时间与首射行为推断，平台未提供包指纹）
- 本版：`releases/SkateGuard_v3_4_0/`，内部包名 `engage_hybrid_core`
- 提交包：`dist/SkateGuard_v3_4_0.zip`
  - 37,927 字节
  - SHA256：`318c7bdf601dde555285402348f7b2a202ff09396fc6ec20ad9d39039312d297`
  - Python 源码指纹（仅 `.py`）：`2b9d86aff4446cc8030a64e67797f61461f9d4e8e931d489365eba5e01a18b19`

## 1. 改动

| 项 | 天穹1.0 / v3.3 | 天穹1.1 / v3.4 |
|---|---|---|
| 每个 (本机, 目标) 的首发 | 50 km 迎头 | **62 km 迎头（aspect ≤60°，仅首发）** |
| 后续弹 | 50 / 46 / 32 km | 50 / 46 / 32 km（不变） |
| 威胁距离 / TTC / 保持 | 45 km / 45 s / 8 s | **55 km / 55 s / 8 s** |
| urgent（EXTEND） | 32 km | **40 km** |
| 同目标间隔 / 在空上限 | 45 s / 2 | 45 s / 2（项目要求 ≥45 s，未改） |

保留 3.2 的各机独立决策、射后支援、无弹撤离、防御缓存，以及 trace 日志字段（`frame`、`phase.jets`）。不修改官方场景、物理、命中规则；不使用对手动作标签或真值。

## 2. 平台证据（天穹1.0，只读下载）

只读下载并解析 46 场外战（下载时平台仍在继续产生对局）：

- **32 胜 9 平 5 负（69.6% 胜率）**；红 16-4-2，蓝 16-5-3；另有 2 场自战未计入。
- 败局全部对第一组/第五组/第三组强队：`第一组-第二版-2`（2）、`第一组-ver3.1`、`第一组-ver4.2`、`第三次提交V3`。

按结果分组（ACMI 逐帧解析，命中为近似归属）：

| 结果 | 场次 | 我方首射 | 敌方首射 | 我方发射/命中 | 敌方发射/命中 | 我方发射距离 | 敌方发射距离 |
|---|---|---|---|---|---|---|---|
| 胜 | 32 | 255.2 s | 154.9 s | 3.78 / 1.12 | 5.66 / 0.47 | 42.7 km | 59.4 km |
| 平 | 9 | 250.4 s | 173.1 s | 3.44 / 0.78 | 6.89 / 0.78 | 44.7 km | 47.3 km |
| 负 | 5 | 247.0 s | **164.8 s** | 4.2 / **0.4** | **7.8 / 1.0** | 45.7 km | 44.9 km |

**诊断**：1.0 的胜局靠 42.7 km 近射（命中 1.12/场）压制对手远射（59.4 km、0.47/场）；但败局中对手在 152–174 s 先射、7.8 发/场，我方到 235–284 s 才首射、仅 0.4 命中/场。**先手丢失是败局主因**。

1.1 因此只改两处：首发回到 62 km 抢节奏；防御略回收到 55 km，避免 1.0 对 Grind 的互毁平。后续弹仍等 50 km 内的高命中窗口。

## 3. 本地对照（固定场景，红蓝各一场）

| 版本 | 10 局：Grind/Wall/3.1/3.0/2.2 | 同分 ELO 比较值 | 4 局：2.1/2.0 | 同分 ELO 比较值 |
|---|---|---|---|---|
| 3.2 基线 | 4 胜 6 平 0 负 | +80 | 未测 | — |
| 天穹1.0 / v3.3 | 6 胜 3 平 1 负 | +80 | 2 胜 2 平 | +32 |
| **天穹1.1 / v3.4** | **7 胜 3 平 0 负** | **+144** | **0 胜 4 平** | **0** |

- 10 局主集：Grind 2 胜、Wall 2 胜、3.1 一胜一平、3.0 两胜、2.2 两平。
- 同分 ELO 是固定基准比较值，**不是平台积分预测**；不同实验对手集合相同才可直接比较。
- 1.1 对 2.1/2.0 由 1.0 的 2 胜 2 平退为 4 平，是对更老规避型对手的已知权衡。
- 固定场景存在确定性；重复对局不构成独立泛化样本。

## 4. 验证

- `scripts/package.py --validate-only`：通过（依赖、动作契约、解压后新进程导入）。
- `test_agent.py`：6/6；`test_independent.py`：13/13（1 项跳过）。
- `test_maneuver_contract.py`：官方防御缓存与计分规则两项通过（未改官方假设）。
- `postmatch_review.py` 对 10 局实验：**0 已确认问题、0 缺失证据**；13 条为环境 reset 重试、终局防御保持、重复 step 等假设。同帧 defense_exit 后合法发射曾被工具误报，已修正检查顺序并补合成回归用例。
- 未上传平台、未创建平台对局；提交额度与命名由使用者决定。

## 5. 使用建议

1. 平台提交名建议 **天穹战机1.1**；**保留天穹战机1.0** 作为对照，不覆盖。
2. 上传后先观察 20–40 场：重点看败局的首射时间是否从 235–284 s 提前到 160–190 s，以及对第一组/第五组的命中率。
3. 若平台出现明显回退（例如对规避型对手大量平局），回退到 1.0 的 50/45 参数即可；源码在 `releases/SkateGuard_v3_3_0/`，ZIP 指纹见其 `CANDIDATE.md`。
4. 平台 ELO before/after 需从平台记录读取；本报告没有平台积分结论。

## 6. 复现

```powershell
cd E:\bvrprogram-ds
$python = '.\bvr-mission-20261126\.venv\Scripts\python.exe'

& $python scripts/package.py --agent releases/SkateGuard_v3_4_0
& $python scripts/test_agent.py
& $python scripts/test_independent.py
& $python scripts/evaluate.py --agent releases/SkateGuard_v3_4_0/player.py `
    --opponents grind wall releases/SkateGuard_v3_1_0/player.py releases/SkateGuard_v3_0_0/player.py releases/SkateGuard_v2_2_0/player.py `
    --repeats 1 --port 19942 --label v34_check
& $python scripts/postmatch_review.py --experiment experiments/<实验目录> --self-check --agent releases/SkateGuard_v3_4_0/player.py
```

紧凑证据：

- `validation/v3_4_local_results.json`：本地逐场结果、源码指纹与同分 ELO 比较值。
- `validation/tianqiong_platform_summary_20261127.json`：平台 1.0 的逐场结果、首射/距离/命中分组与败局列表（不含原始回放）。
