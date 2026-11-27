# BVR 2v2 策略开发

最新平台提交为 `releases/SkateGuard_v3_3_0/`（平台名「天穹战机1.0」，外战 32 胜 9 平 5 负；版本对应按上传时间与首射行为推断），详见 [RELEASE_v3_4.md](RELEASE_v3_4.md) 的对照与限制。
下一提交候选为 `releases/SkateGuard_v3_5_0/`（「天穹战机1.1（稳版）」：首发 62 km 仅限 ≤45°，后续 50/46/32 km；12 局本地 7 胜 5 平 0 负），详见 [RELEASE_v3_5.md](RELEASE_v3_5.md)；尚未经平台验证。
`releases/SkateGuard_v3_4_0/` 是更激进的早手实验版（首发 62/≤60°），不建议上传，仅保留对照。
3.2 试验候选与 3.1 基线分别见 [RELEASE_v3_2.md](RELEASE_v3_2.md)、[RELEASE_v3_1.md](RELEASE_v3_1.md)；平台回放发现见 [PLATFORM_FINDINGS_20261127.md](PLATFORM_FINDINGS_20261127.md)。
新机器先读 [TEAM_SETUP.md](TEAM_SETUP.md)。`my_agent` 是早期开发版本，不能代表最新候选。

当前项目已在 Windows Docker Desktop（Linux/WSL2）和 Python 3.12 上跑通。
Docker 数据目录为 D 盘；策略、虚拟环境、实验和回放也放在本项目内。

## 文件

- `my_agent/player.py`：提交入口，标准库实现，支持红蓝两侧。
- `my_agent/settings.json`：战术配置，无需修改核心代码即可调参数。
- `my_agent/skateguard_core/`：Wall 参考实现及扩展。来源见 `my_agent/PROVENANCE.md`。
- `scripts/evaluate.py`：固定对手、红蓝轮换、独立容器评估。
- `scripts/report.py`：从已完成实验生成 Markdown 报告。
- `scripts/sweep.py`：每次扫描一个参数。
- `scripts/package.py`：导入、依赖、动作契约与压缩包解压检查。
- `scripts/test_agent.py`：针对导弹接近率、目标排序、失踪平台、重置、规避和发射确认的检查。
- `experiments/`：每组实验的配置、源码快照、结果、日志和 ACMI。
- `dist/`：需要提交时手动生成 ZIP；优化阶段不生成提交包。

## 运行

从项目根目录打开 PowerShell，先启动 Docker Desktop，等 Engine running。

```powershell
$python = '.\bvr-mission-20261126\.venv\Scripts\python.exe'

# 对 Grind、Wall，红蓝各三局，共十二局
& $python scripts/evaluate.py --repeats 3 --label candidate

# 快速检查：每个对手红蓝各一局，共四局
& $python scripts/evaluate.py --repeats 1 --label quick

# 对上一版或队友的入口评估
& $python scripts/evaluate.py --opponents ./previous_agent/player.py --repeats 3 --label previous

# 参数搜索：只改变导弹威胁的 TTC 阈值，其余参数不变
& $python scripts/sweep.py --section agent --parameter threat_ttc_s --values 35 45 55 --repeats 1

# 优化阶段只运行行为检查
& $python scripts/test_agent.py
```

`run_match.ps1` 是红蓝交换的两局快捷入口，例：

```powershell
.\scripts\run_match.ps1 -Opponent grind
```

评估使用 `19921`，不会占用手动启动的 `bvr-mission` 的 `19920`。
每局创建唯一容器，结束后只删除自己创建的容器。
同时评估时传入不同的 `--port`，例如 `19922`。
强制终止进程可能留下评估容器，按容器名检查后再清理，勿批量删除其他容器。

## 策略

沿用 Wall 的横队、目标分配、Skate/Banzai、射后支援和重投阶段。
当前优化版设置 `out_policy: "skate"`，数量占优后也不自动切换到 Banzai，避免收近发射和脱离距离。
上一版源码保存在 `experiments/candidates/v1_frozen/`，本轮分析见 `OPTIMIZATION.md`。
扩展从 raw 读取敌方在飞导弹，按目标身份、三维距离、相对速度和径向 TTC 判断威胁。
最新 3.1 候选提前规避来袭导弹，雷达丢失后利用官方防御机动保留的历史目标继续 EXTEND；无弹后优先撤离。具体有效参数及结果见最新发布说明。
raw 导弹不是可直接填入 `target_select` 的目标。

每步把目标名称映射到本机当帧的排序列表。发射请求经过等待窗口后确认，未确认则退避后允许重试。
沿用每目标空中导弹上限及同机同目标发射间隔，避免每步重复排队。

`dynamic_launch` 是默认关闭的实验开关：根据目标朝向、高差、速度和接近趋势收缩发射窗口。
它是启发式门槛，不是导弹运动学模型；已有小样本未显示额外收益。
当前没有进行神经网络训练，也不需要 GPU。

## 读结果

实验目录包含：

- `manifest.json`：源码 SHA256、对手及运行参数。
- `agent_source/`：冻结的策略源码，后续修改不会改变新工具启动的实验。
- `matches.json` / `matches.csv`、`summary.json`、`REPORT.md`：逐局结果与汇总。
- 每局 `red.jsonl`、`blue.jsonl`：动作、阶段、事件、来弹和己方导弹（新实验另含 `frame` 与各机 `targets`）。
- 每局 `console.log`、`mission.log` 与 `replays/*.acmi`。
- 新评估另存 `frames.jsonl`（含最后一步）、`missile_outcomes.json`，及带真实命中/近失事件文字的 `_diagnostic.acmi`。诊断回放保留原始采样轨迹，不代表提高了采样频率。

## 逐局复盘（postmatch）

只读复盘工具：读取实验目录的逐帧日志，按「证据 → 检查 → 记录」输出结构化发现。

```powershell
$python = '.\bvr-mission-20261126\.venv\Scripts\python.exe'
& $python scripts/postmatch_review.py --experiment experiments/<实验目录> --self-check --agent releases/SkateGuard_v3_2_0/player.py
& $python scripts/test_postmatch_review.py
& $python scripts/test_trace_fields.py
```

输出 `<实验目录>/postmatch/findings.json` 与 `report.md`。每条发现包含分类（已确认问题 / 待验证假设 / 缺失证据）、严重度、对局、阵营、飞机、帧（缺失时明确写缺失）、仿真时间、证据文件行号、阶段/机动/最终动作、检查命令与结果。

`releases/SkateGuard_v3_2_0_trace/` 是仅增加 `frame`/`jets` 日志字段的诊断候选，战术与 3.2 基线逐帧一致；详细说明见其 `CANDIDATE.md`。本轮基线与候选的逐局/行号证据、发现清单和对照见 `reports/postmatch_review_20261127.md` 与 `reports/postmatch_compare_20261127.md`。

用 Tacview 打开 ACMI。未实际打开 Tacview 检查的回放，仅保证文件已生成。
不要仅以 `active_track_count` 判断命中；TTC 是径向估计，也不保证拦截时间。
场景存在确定性，多次相同结果不代表测试覆盖了不同初始态势。seed 不保证传入 mission。
线上对手和规则可能变化，以平台评估为准。

## 队友协作

建议将源码加入团队私有 Git 仓库，`experiments/`、虚拟环境和镜像不进仓库。
不自动连接或创建远程仓库，避免误传主办方提供的镜像和资料。

每人一个分支。一个人负责 `adaptive.py` 的规避，一个人负责攻击窗口和配置，另一个人负责评估与复盘。
合并前记录“问题、改动、预期”，通过行为检查并至少完成红蓝交换对局。
同一轮评估期间不要覆盖队友的源码；当前工具会复制候选源码，但对手文件仍应使用固定版本。
主办方更新 wheel、镜像、场景时，重新建立基线，避免跨版本比较。

## 新机器准备

需要 Docker、本项目配套 mission 镜像和场景，以及 Python 3.10–3.12。
按 `bvr-mission-20261126/README.md` 创建虚拟环境并安装 wheel。
先解压配套场景到 `bvr-mission-20261126/scenarios`，再导入镜像；评估脚本会自动启动 mission。
Linux 上 Python 路径改为 `.venv/bin/python`，其余 Python 工具可直接使用。
服务器 Docker 权限未解决前，继续在本机评估即可。

## 提交

目前处于优化阶段，已有提交 ZIP 已清理，评估和参数扫描不会自动打包。
确定提交版本后，再手动运行 `scripts/package.py` 生成 `dist/my_agent.zip`，入口为包内的 `my_agent/player.py`。
名称本队唯一，每次上传记录源码 SHA256 和对应实验目录。
本地测试不替代平台校验；脚本不会自动上传、使用账号或消耗提交额度。
