# 天穹战机1.1 / SkateGuard_v3_4_0

- 基线：`releases/SkateGuard_v3_2_0_trace/`（3.2 selective62 + frame/jets）
- 内部包名：`engage_hybrid_core`
- 定位：在 1.0（v3.3 近距收口）基础上，**恢复“首发长射”抢回先手**，后续弹仍按近距包线收口。

## 战术改动（相对 1.0 / v3.3）

| 项 | 1.0（v3.3） | 1.1（v3.4） |
|---|---|---|
| 每个 (本机, 目标) 的首发 | 50 km 迎头 | **62 km 迎头（仅限 aspect ≤60°）** |
| 后续弹 | 50 / 46 / 32 km | 50 / 46 / 32 km（不变） |
| 威胁距离 / TTC / 保持 | 45 km / 45 s / 8 s | **55 km / 55 s / 8 s** |
| urgent（EXTEND） | 32 km | **40 km** |
| 跟踪/防御/支援/无弹撤离 | 3.2 逻辑 | 3.2 逻辑（不变） |

首发射击的判定使用本机自己的 `last_shot` / `cycle_shots`（已申请或已出现导弹即不再享受长射例外），不读取对手动作标签或真值。保留 trace 日志字段（`frame`、`phase.jets`）。

## 为什么这样改（平台证据）

只读下载并解析平台上「天穹战机1.0」的 46 场外战：

- 败局（5 场）共性：对手首发 **152–174 s**，我方首发 **235–284 s**；对手 7.8 发/场、1.0 命中/场，我方 4.2 发/场、0.4 命中/场。
- 胜局（32 场）：我方平均发射 42.7 km、1.12 命中/场；对手 59.4 km、0.47 命中/场——近射有效，但先手太晚。
- 因此 1.1 让**首发回到 62 km 抢节奏**，后续仍等 50 km 内的高命中窗口；防御略回收到 55 km，避免 1.0 对 Grind 的互毁平。

## 本地对照（固定场景，红蓝各一场）

| 版本 | 10 局（Grind/Wall/3.1/3.0/2.2） | 同分 ELO 比较值 | 4 局（2.1/2.0） | 同分 ELO 比较值 |
|---|---|---|---|---|
| 3.2 基线 | 4 胜 6 平 0 负（另 4 局弱对手 4 胜） | +80 | 未测 | — |
| 1.0（v3.3） | 6 胜 3 平 1 负 | +80 | 2 胜 2 平 | +32 |
| **1.1（v3.4）** | **7 胜 3 平 0 负** | **+144** | **0 胜 4 平** | **0** |

同分 ELO 是固定比较值，不是平台积分预测。11 与 1.0 的对手集合相同；1.1 在 10 局主集上多 1 胜、零负，但在 2.1/2.0 上改为 4 平（对更老的规避型对手转化不足），属于已知权衡。

## 验证

- `package.py --validate-only`：通过（压缩包依赖、动作契约、解压后新进程导入）。
- `test_agent` 6/6；`test_independent` 13/13（1 跳过）；`test_maneuver_contract` 未改动官方假设。
- `postmatch_review.py`：对 10 局实验 **0 已确认问题、0 缺失证据**（13 条为环境重试/防御保持等假设；其中同帧防御退出误报已修复）。
- Python 源码指纹（仅 `.py`）：`2b9d86aff4446cc8030a64e67797f61461f9d4e8e931d489365eba5e01a18b19`

## 提交包

- 路径：`dist/SkateGuard_v3_4_0.zip`（构建后由 `RELEASE_v3_4.md` 记录最终 SHA256）
- 平台提交名建议：**天穹战机1.1**（保留 1.0 作为对照，不覆盖）
- 未上传平台、未创建对局；提交额度与命名由使用者决定。

## 限制

- 1.0 与平台名称的对应是“上传时间 + 首射行为”推断，平台未提供包指纹。
- 本地对手均为本队旧版本，不等于平台对手分布；固定场景重复对局不构成独立泛化样本。
- 1.1 尚未经过平台对局验证；平台排名与 ELO 变化未知。

## 复现

```powershell
$python = '.\bvr-mission-20261126\.venv\Scripts\python.exe'
& $python scripts/package.py --agent releases/SkateGuard_v3_4_0
& $python scripts/test_agent.py
& $python scripts/test_independent.py
& $python scripts/evaluate.py --agent releases/SkateGuard_v3_4_0/player.py --opponents grind wall releases/SkateGuard_v3_1_0/player.py releases/SkateGuard_v3_0_0/player.py releases/SkateGuard_v2_2_0/player.py --repeats 1 --port 19942 --label v34_check
```
