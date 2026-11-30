# BVR 2v2 策略开发

**比赛已结束，最终选定版本：CR8.4 / Player172 / 内部3.9.1。** 源码入口为 `releases/SkateGuard_v3_9_1/player.py`。最终线上主榜第4，Elo1889.12；统一模拟榜第63，两个口径不能混用。后续候选不替代最终选定版本。

结题请先读 **[项目总结](reports/FINAL_PROJECT_SUMMARY.md)**、[比赛网站离线归档](archive/final_20261130/README.md)，或下载仓库后打开 `archive/final_20261130/index.html`。归档包含完整主榜289条、模拟/对比榜153个版本、交互模拟看板和平台指南。最终提交ZIP及新增原始证据收录于 `archive/final_evidence` 分卷；历史证据仍在 `handoff/presentation_materials/evidence`。

以下为开发期间历史记录，其中“最新”“未上传”等描述仅适用于当时快照，以结题总结和版本对应表为准。

最新 8.4 分支试评包：**[CR8.4_recovery_candidate.zip](dist/CR8.4_recovery_candidate.zip) /3.18.0**。仅取消二号机开局35秒侧向偏置；24个同组本地条件从12胜10平2负→12胜12平0负，包含Grind两场胜转平。63项检查通过，平台效果未测，不能承诺击败实际v6；[完整对照](reports/CR84_RECOVERY_REVIEW.md)。

最新原版 8.1 小改候选：**[CR8.1_refined_candidate.zip](dist/CR8.1_refined_candidate.zip) / 3.17.0**。只将本机导弹支援预算由 35 秒缩短至 25 秒。与原版 8.1 同组 24 局：9 胜 14 平 1 负 → 10 胜 14 平 0 负；两场平转胜、一场负转平、一场胜转平。29 项检查通过。平台效果未验证，建议名称 CR8.1-refined；见 [完整对照](reports/CR81_REFINED_REVIEW.md)。

最新待平台试评包：**[CR8.8_candidate.zip](dist/CR8.8_candidate.zip) / 3.16.0**。保持 CR8.7 的防御与支持，只放宽迎头目标跟进窗口。相同 28 条本地条件：11 胜 17 平 0 负 → 12 胜 16 平 0 负；4 场平转胜、3 场胜转平，69 项测试执行通过。收益小，平台强度尚未验证；见 [完整复盘](reports/CR88_RELEASE_REVIEW.md)。

队友制作结题汇报，请先读 **[汇报资料与三人分工入口](handoff/presentation_materials/README.md)**。仓库附原始对局与本地实验的压缩资料，按说明校验并解压，无需平台登录即可分析。

另有直接基于榜首原版 8.1 的独立支线：[CR8.1_plus_candidate.zip](dist/CR8.1_plus_candidate.zip)，内部版本 3.14.0。保留 8.1 的 62/54 km 节奏与 35 秒支持，增加待确认覆盖计数和目标反应识别。未上传平台，结论与局限见 [8.1 支线复盘](reports/CR81_BRANCH_REVIEW.md)。

平台已出现 **CR8.7（Player 225）**：本轮外战 **17 胜 6 负 17 平，ELO 1583.86**，未体现此前本地测试的收益。与 CR8.6 共有 40 个相同对手 ID 加阵营条件，CR8.6 为 18 胜 16 平 6 负，CR8.7 为 17 胜 17 平 6 负；种子未受控。两场对手进程退出获胜单列。详见 [CR8.7 实战复盘](reports/CR87_PLATFORM_REVIEW.md)。

此前交付的 **[CR8.7_candidate.zip](dist/CR8.7_candidate.zip) / SkateGuard 3.15.0** 源码为 `releases/SkateGuard_v3_15_0/`。其本地 24 局 11 胜 13 平 0 负仅代表该测试集；完整基线缺失与验证限制见 [合并候选复盘](reports/MERGE8184_RELEASE_REVIEW.md)。平台 API 没有提供上传 ZIP 哈希，当前无法从 API 验证上传包的字节身份。请勿将该候选继续描述成已证实线上升级。

用户已确认线上 CR8.6 上传的是 **[CR8.6_candidate.zip](dist/CR8.6_candidate.zip) / 3.13.0**。其本地收益未转化为已验证的线上提升，线上问题见 [平台复盘](reports/MERGE8184_PLATFORM_REVIEW.md)。

当前版本为 **CR8.5 / [dist/CR8.5.zip](dist/CR8.5.zip)**，源码在 `releases/SkateGuard_v3_11_0/`，详见 [当前评测报告](reports/CR86_RELEASE_REVIEW.md)。同组本地 22 场从未发布的 3.10.0 的 11 胜 10 平 1 负，变为 14 胜 8 平 0 负；新版平台表现仍待验证。

提交包已按排行榜名称整理，见 [版本对应表](VERSION_MAP.md)。ZIP 字节与内部目录保持原样；源码目录沿用原名，打包和审计脚本通过 `release_versions.json` 查找当前包名。此前 3.10.0 未发布；`CR7.2_inferred.zip`、`CR7.3_inferred.zip` 为按时间推定，未确认版本带 `UNCONFIRMED` 标记。

历史 CR7.7 基线为 `releases/SkateGuard_v3_3_0/player.py`，详见 [RELEASE_v3_3.md](RELEASE_v3_3.md)。早期实验见 [复盘](reports/CR77_HANDOFF_REVIEW.md) 与 [对照](reports/CR77_EXPERIMENT_RESULTS.md)。本地对手快照位于 `benchmarks/`。
历史 CR7.6 基线为 `releases/SkateGuard_v3_2_0/`，各版本均保留用于对照。
新机器先读 [TEAM_SETUP.md](TEAM_SETUP.md)。`my_agent` 是早期开发版本，不能代表最新候选。

当前项目已在 Windows Docker Desktop（Linux/WSL2）和 Python 3.12 上跑通。
Docker 数据目录为 D 盘；策略、虚拟环境、实验和回放也放在本项目内。

## 文件

- `releases/SkateGuard_v3_11_0/player.py`：当前 CR8.5 提交入口，标准库实现，支持红蓝两侧。
- `my_agent/player.py`：早期开发入口，保留用于历史对照。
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
- 每局 `red.jsonl`、`blue.jsonl`：动作、阶段、事件、来弹和己方导弹。
- 每局 `console.log`、`mission.log` 与 `replays/*.acmi`。
- 新评估另存 `frames.jsonl`（含最后一步）、`missile_outcomes.json`，及带真实命中/近失事件文字的 `_diagnostic.acmi`。诊断回放保留原始采样轨迹，不代表提高了采样频率。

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

评估和参数扫描不会自动打包。现有提交包名称见 [版本对应表](VERSION_MAP.md)。
确定提交版本后，再手动运行 `scripts/package.py --agent releases/SkateGuard_v3_11_0` 生成 `dist/CR8.5.zip`，入口仍为包内的 `SkateGuard_v3_11_0/player.py`。文件名映射不改变内部入口。
名称本队唯一，每次上传记录源码 SHA256 和对应实验目录。
本地测试不替代平台校验；脚本不会自动上传、使用账号或消耗提交额度。
