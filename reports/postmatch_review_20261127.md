# BVR Agent 逐局复盘报告（CR7.6 / SkateGuard 3.2）

- 日期：2026-11-27
- 工作区：`E:\bvrprogram-ds`（仅在此目录工作）
- 分支：`ds/postmatch-review`
- 基线：`releases/SkateGuard_v3_2_0/`（CR7.6，用户指定对应 `SkateGuard_v3_2_0.zip`）
- 候选：`releases/SkateGuard_v3_2_0_trace/`（仅日志字段修复，不改战术）
- 证据：本地 `experiments/` 下的逐局日志与 ACMI（`experiments/` 被 Git 忽略，不随仓库上传）

---

## 1. 结论摘要

1. **按真实执行链路确认**：当前 3.2 的 `build_wall_tree` 返回的是 `Independent[pid]` 分支，`engage`/`tactics` 组合在源码中构建但未接入；共享阶段变量仍每步更新，但**不直接决定每架飞机的动作**。每架飞机独立选择机动，防御覆盖在 `AdaptiveFlight.commit` 中改写，武器分支由 `ShotWindow` + `FireAuto` 决定，最终由 `Blackboard.action()` 组装四个动作字段。
2. **基线 4 局逐局复盘**（Grind/Wall 红蓝各一）：计划 4、实际 4、有效 4、错误 0，4 胜 0 平 0 负，无动作契约、时间、阶段链、发射索引或防御门控缺陷。
3. **已确认的工程问题**：phase 事件缺少相关飞机（4/4 场）；基线日志没有帧号与当帧目标列表（4+4 场）；基线自检缺少 decision/event `frame` 与 `phase.jets`。候选 `trace` 只补这些日志字段后，逐帧动作与基线完全一致（4 步对比 + 4 局评估均一致）。
4. **复盘工具自身发现并修复了一个真实工具链 bug**：第一次运行 trace 候选时，采集器帧号从 1 开始、agent 内部 `step_index` 从 0 开始，产生 **2124 条 `PM-LOG-007` 帧号错位**；修复 `evaluate.py` 后重跑，确认问题消失。
5. **可比对照**：基线与候选使用相同对手（Grind/Wall）、场景、超时、红蓝安排与重复数；均为 4/4 有效、4 胜 0 负，双方剩余飞机与步数逐场一致；本地不产生平台 ELO。
6. **平台结果（用户提供，未核验）**：首轮 22 局（2 场自对局）对外 18 胜 0 负 2 平；对「第二次提交V2测试」10 局中执红 5 胜（1:0）、执蓝 5 负（0:1）。本任务没有平台登录、平台记录或 ELO before/after，**未把这些数字当作已核验事实**。

---

## 2. 工作区、基线与依赖核对

### 2.1 Git

- 克隆：`https://github.com/ssen0829/bvrprogram.git` → `E:\bvrprogram-ds`
- 克隆时 `main`：`e35feb4`（2026-11-27 21:19:49 +0800，`Sync platform analysis reports and replay analysis scripts`）
- 工作分支：`ds/postmatch-review`（未修改 main、未强制推送）
- 代码提交：
  - `b0b0a86` postmatch: add evidence-driven per-match review pipeline
  - `8653225` trace: add frame/jets diagnostic candidate with identical behavior
  - 报告提交见分支后续提交

### 2.2 ZIP 与仓库源码核对（不假设同版）

`SkateGuard_v3_2_0.zip` 不在仓库内（`dist/` 被忽略）。本次通过只读路径核对：

| 项 | 值 |
|---|---|
| ZIP SHA256 | `4a027399e2e40d96f94f666fdcac6dee97dec19dc2e6374fe6384b7eb6712161` |
| ZIP 条目 / 仓库文件 | 10 / 10 |
| 缺失 / 多余 | 无 / 无 |
| 字节不同的文件 | `selective62_core/{config,flight,geo,picture,tree}.py` |
| 差异性质 | **仅换行符**：ZIP 内为 LF，仓库为 CRLF；按 CRLF→LF 归一化后逐字节相同 |
| ZIP 源码指纹（LF） | `b6cb43e21ed3a46a31609b2ae7838c39112a923766497636edb1471bf50161e2` |
| 仓库源码指纹（CRLF） | `60a79cbfebb92ba900f94ee5c148366e00b7970d81c7ba0e96d859e765cbf0cc` |

结论：两者**语义同版、字节不同版**。报告不使用“同一指纹”表述；凡比较均按同一源码语义处理，但保留上述差异。ZIP 路径通过 `--baseline-zip` 显式传入，源码中不硬编码 D 盘路径。

基线 `RELEASE_v3_2.md` 说明：3.2 是 `selective62` 试验候选，**尚未通过新的平台对局验证**，线上基线仍为 3.1；用户提供的 CR7.6↔3.2 映射按“用户提供”记录，未在平台侧核验。

### 2.3 依赖

- Python 3.12.9；独立虚拟环境 `bvr-mission-20261126/.venv`（Git 忽略）
- `bvr_env-2.0.0-py3-none-any.whl`（仓库内，`bvr_env` 导入通过）
- Docker 29.9.3；镜像 `registry.baiyangtimes.com/cloud/afsim_mission:v1.1.12`（`ab8601987ab6`）
- 场景：`bvr-mission-20261126/scenarios/air_to_air/2v2_six_dof.20250214-rl-decision.txt` 存在

---

## 3. 真实执行链路（源码证据）

| 环节 | 位置 | 事实 |
|---|---|---|
| 每局 reset | `releases/SkateGuard_v3_2_0/player.py:40-49` | 新建 `AdaptiveFlight`、每机 `Blackboard` 与行为树；清空 `previous_actions`、`last_events/decisions`、`step_index` |
| 每步入口 | `player.py:54-96` | 逐平台写 `bb.raw/agent_done/step_index/target_order`，清空动作后 `tree.tick()`；无 raw 且未 done 时发 `_FALLBACK`；保留上次动作时重新解析 `target_select`；最后统一 drain 事件/决策 |
| 行为树返回 | `selective62_core/tree.py:255-288` | `build_wall_tree` 内构建了 `engage`/`tactics`（257-280），但返回的是 `Sequence("Independent[pid]", [UpdateFlightPicture, Selector(Live, ...)])`（286-288），即**各机独立战术**；`engage` 未接入 |
| 独立机动 | `adaptive.py:134-148` | `plan_independent`：无航迹→`plan_lost`；本机近期导弹在飞→`CRANK_SUPPORT`；无弹→`EXTEND`；否则 `FAST_APPROACH` |
| 共享态势 | `flight.py:132-157` | `update` 在 `(step_index,time)` 相同时直接返回；两架飞机共用同一个 `WallFlight`，先 tick 的树更新，后 tick 的树复用 |
| 共享阶段 | `flight.py:736-792` | `_advance_phase` 仍按 PUSH/COMMIT/SUPPORT/NOTCH/OUT/RECOMMIT 推进，并写 phase 事件；但当前版本的动作来自 `Independent` 分支，阶段不是“整队动作优先级” |
| 防御覆盖 | `adaptive.py:107-132, 220-257` | 每步计算 `incoming` 威胁；进入防御后 `commit` 改写为 `EXTEND/BEAM_DEFEND`（有雷达参考）或 `DESCENT/ZONE_RESET`（无雷达）；`shot_window` 在防御中直接拒绝发射 |
| 武器分支 | `tree.py:236-249`、`adaptive.py:196-218` | `FireAuto` 设置 `target_select`/`launch_select=AUTO` 并记录 `note_launch`；`shot_window` 依次检查防御、重试退避、雷达目标、余弹、距离/朝向、同目标间隔、同目标在空上限、发射确认窗口 |
| 最终动作 | `tree.py:104-108` | `Blackboard.action()` 仅下发非 None 分量，整数化；`player.py:74-89` 补齐缺省字段并做目标索引重解析 |
| 日志 | `flight.py:468-521`、`708-715` | 决策含 `t/pid/node/phase/maneuver/direction/target/launch/reason`；phase 事件含 `frm/to/reason/out_type`；**基线均无 frame，phase 无 jets** |

结论：不能把“共享阶段”当作全部动作的直接原因。排错时必须同时看：共享阶段（日志字段）、单机机动（decision.maneuver）、防御覆盖（defense 事件/commit 改写）、武器分支（launch/launch_reason）、最终动作（actions）。

---

## 4. 逐局复盘链路（工具）

### 4.1 结构

```text
scripts/postmatch_review.py      # 读取证据 → 检查 → findings.json + report.md
scripts/test_postmatch_review.py # 合成故障样例回归测试（7 项）
scripts/compare_postmatch.py     # 修复前后逐场/汇总/发现代码对照
scripts/testdata/postmatch_synthetic/  # 明确标注的合成数据，非真实对局
```

每条发现字段：`finding_id`、代码、分类（已确认问题/待验证假设/缺失证据）、严重度、对局、阵营、飞机、帧（无则写“缺失”）、仿真时间、阶段、机动、最终动作、证据文件相对路径+行号、事实、假设、可证伪条件、检查命令、实际结果、结论。

### 4.2 运行

```powershell
$python = '.\bvr-mission-20261126\.venv\Scripts\python.exe'
& $python scripts/postmatch_review.py --experiment experiments/<实验目录> --self-check --agent releases/SkateGuard_v3_2_0/player.py
& $python scripts/test_postmatch_review.py
```

输出：`<实验目录>/postmatch/findings.json`、`report.md`。

### 4.3 检查项

- 动作：字段集合、整数类型、取值范围（maneuver 0-9、direction 0-2、target_select 0-10、launch_select 0-1）；发射必须绑定有效目标索引；决策/动作一致性；目标索引→名称映射（日志有 targets 时）。
- 时间：time 有效性、单调性、重复 time 块；帧号存在性与 decision/event/record 三者对齐。
- 阶段：frm/to 合法、链连续性、记录 phase 与事件链一致、phase 是否记录 jets 且与当帧动作飞机一致。
- 防御：defense_enter/exit 配对（只检查终局仍在行动的飞机）、防御中发射。
- 运行：result.json 缺失/错误、console traceback、console error/failed 文本、日志缺失。
- 样本：相同轨迹指纹合并（重复运行不算独立样本）。
- 合约自检：reset 清理、同帧重复 step、缺失/部分观测回退、两机共享更新、首帧动作契约、trace 字段。

---

## 5. 基线真实对局与证据规模

实验：`experiments/20261127_212737_ds_postmatch_baseline`（端口 19940）。

| 对局 | 对手 | 阵营 | 结果 | 红余 | 蓝余 | 仿真时长 | 步数 |
|---|---|---|---|---|---|---|---|
| 000_grind_red | grind | red | win | 1 | 0 | 246 s | 245 |
| 001_grind_blue | grind | blue | win | 0 | 1 | 245 s | 244 |
| 002_wall_bt_red | wall | red | win | 2 | 0 | 284 s | 283 |
| 003_wall_bt_blue | wall | blue | win | 0 | 2 | 284 s | 283 |

证据计数（本机日志）：

- 000：245 条记录、488 条决策、3 个 fox3 事件、3 个 `launch_select=1` 动作、0 个动作字段非法、0 个重复决策；阶段链 `push→commit→out→recommit→push`。
- 001：244 / 486；其余同上。
- 002、003：283 / 566；阶段链 `push→commit→support→out→recommit→push`；其余同上。

---

## 6. 发现清单

### 6.1 已确认问题（confirmed_problem）

| ID/代码 | 数量 | 位置与证据 | 事实 | 结论/处理 |
|---|---|---|---|---|
| PM-LOG-004 | 4 | `000_grind_red/red.jsonl:4`、`001_grind_blue/blue.jsonl:4`、`002_wall_bt_red/red.jsonl:4`、`003_wall_bt_blue/blue.jsonl:4`（t=4s） | phase 事件字段为 `frm/to/reason/out_type`，没有 `jets`/`aircraft` | 共享阶段无法对应具体飞机；trace 候选已补 `jets`，4 场复检该代码消失 |
| PM-LOG-007（工具链，已修复） | 2124→0 | 第一次 trace 候选实验 `experiments/20261127_213202_ds_postmatch_trace` | record.frame 从 1 开始，agent decision/event.frame 从 0 开始，逐帧错位 1 | 根因在 `scripts/evaluate.py` 采集计数器；改为 0 基后重跑 `20261127_213324_ds_postmatch_trace2`，该代码 0 条 |
| PM-MISS-006（基线自检） | 1 | `releases/SkateGuard_v3_2_0/player.py` | 首帧 decision/event 无 `frame`，phase 无 `jets` | 基线可追溯性缺失；trace 候选自检通过，基线仍失败（回归测试能检出修复前状态） |

### 6.2 待验证假设（hypothesis）

| 代码 | 数量 | 证据 | 事实 | 假设与可证伪条件 |
|---|---|---|---|---|
| PM-ERR-004 | 4 | 各场 `console.log:13`（如 `000_grind_red/console.log:13`） | `reset 调用发生异常(可能是AfSim引擎在重启中)：failed to connect ... End of TCP stream`，随后对局正常推进并有有效结果 | 假设是 mission gRPC 端口刚就绪时的启动竞态重试；若之后对局有效且无 traceback 则为良性；若首帧缺失/结果错误则不是 |
| PM-DEF-002 | 2 | `002_wall_bt_red/red.jsonl:212`（red_2）、`003_wall_bt_blue/blue.jsonl:212`（blue_2） | defense_enter 在 t=212s，终局无配对 defense_exit，终局仍有该机动作 | 若终局前仍有针对该机的在飞来弹并持续续期，属正常保持；若来弹已消失且超过 hold 窗口，则是漏记/状态未清理。当前证据不足以判定缺陷 |
| PM-CON-002 | 1 | `scripts/postmatch_review.py --self-check` | 同一观测 t=100 重复 step：第 2 次产生 2 条决策、1 个事件 | 接口文档要求每帧调用一次；重复调用会重复 tick。若调用方可能重试则应幂等；当前契约下不作为缺陷修复 |

### 6.3 缺失证据（missing_evidence）

| 代码 | 数量 | 事实 | 影响 |
|---|---|---|---|
| PM-MISS-004 | 4 | 基线 `red/blue.jsonl` 只有 `time`，没有 frame/step_index | 报告只能引用仿真时间；不能按帧号定位 |
| PM-MISS-005 | 4 | 基线记录没有当帧 `targets` 列表 | 只能校验 target_select 取值域，不能验证索引→目标名映射 |
| PM-MISS-006 | 1 | 基线自检缺 decision/event.frame 与 phase.jets | 事件/决策/阶段无法按帧或飞机对齐 |

### 6.4 阴性检查结果（实际执行，未发现问题）

- 4 场 × 244–283 帧动作全部满足四字段/类型/范围；无 `PM-ACT-001/002/004/005/006`。
- 无时间倒退、重复 time 块、决策时间错位（`PM-TIME-001/002`、`PM-LOG-005`）。
- 阶段链连续，无未知阶段/缺字段（`PM-LOG-001/002/003`）。
- 无防御中发射、无“决策发射但动作未发射”（`PM-DEF-001`、`PM-ACT-004`）。
- 合约自检：reset 隔离 pass、缺失/空观测回退 pass、两机共享更新 pass、首帧动作契约 pass。
- 轨迹指纹：4 场互不相同，无重复轨迹。

---

## 7. 修复与回归验证

### 7.1 候选（`releases/SkateGuard_v3_2_0_trace/`，包名 `selective62trace_core`）

| 改动 | 位置 | 是否影响策略 |
|---|---|---|
| `_event` 增加 `frame` | `selective62trace_core/flight.py` | 否 |
| `_decision` 增加 `frame` | 同上 | 否 |
| phase 事件增加 `jets` | `_set_phase` | 否 |
| 采集器记录 `frame`、各机 `targets`，逐行 flush | `scripts/evaluate.py` | 否（仅日志/工具） |

### 7.2 回归测试

| 测试 | 结果 |
|---|---|
| `scripts/test_postmatch_review.py` | 7 项通过；合成故障全部检出，正常样例无动作/时间误报 |
| `scripts/test_trace_fields.py` | 5 项通过；候选与基线 4 步动作完全相同；候选 frame 为 0 基连续；旧基线缺少字段被检出 |
| `scripts/test_agent.py`（基线 / trace） | 6/6、6/6 通过 |
| `scripts/test_independent.py`（trace） | 13 通过、1 跳过 |
| `scripts/package.py --validate-only`（trace） | 退出码 0 |

### 7.3 行为影响

- 同一观测序列 4 步：基线/候选动作逐字段相同。
- 4 局评估：胜负、双方剩余飞机、步数与仿真时长逐场相同（见第 8 节）。
- 结论：日志修复不影响正常策略行为；候选只增加可追溯字段。

---

## 8. 可比评测对照

| 项 | 基线 3.2 | trace 候选 |
|---|---|---|
| 实验目录 | `experiments/20261127_212737_ds_postmatch_baseline` | `experiments/20261127_213324_ds_postmatch_trace2` |
| 对手/场景 | Grind、Wall；`2v2_six_dof.20250214-rl-decision.txt` | 同 |
| 时限/重复 | 180s/局；repeats=1 | 同 |
| 红蓝 | 每个对手红、蓝各一场 | 同 |
| 端口 | 19940 | 19941（隔离端口，场景与参数相同） |
| 计划/实际/有效/错误 | 4 / 4 / 4 / 0 | 4 / 4 / 4 / 0 |
| 胜/平/负 | 4 / 0 / 0 | 4 / 0 / 0 |
| 逐场剩余 | grind red 1:0、grind blue 0:1、wall red 2:0、wall blue 0:2 | 完全相同 |
| 自对局 | 0 | 0 |
| 重复轨迹 | 无（4 条指纹不同） | 无 |
| ELO | 不可得（本地无平台积分） | 不可得 |

说明：固定场景存在确定性，本次只跑必要的红蓝对照，没有用重复确定性对局制造虚假置信度。本地不产生平台 ELO；任何“同分 ELO 对照”都不在本报告中出现。

---

## 9. 合成故障注入验证（非真实对局）

样例：`scripts/testdata/postmatch_synthetic/`（`SYNTHETIC.md` 明确标注）。

- 000/002 为相同轨迹，用于重复轨迹检测；001 注入：动作 maneuver=12、时间倒退、同一帧重复决策、launch target_select=10、目标索引与决策目标错位、防御中发射、phase 缺 reason、缺 result.json、console Traceback。
- 工具检出：`PM-ACT-001/002/004/006`、`PM-TIME-001/002`、`PM-DUP-001`、`PM-DEF-001`、`PM-LOG-001`、`PM-ERR-001/003`、`PM-DUP-002`；000/002 无动作/时间误报。
- `scripts/test_postmatch_review.py` 7/7 通过；CLI 输出 `findings.json`/`report.md` 均验证。
- 样例数据只用于工具验证，禁止用于胜率或泛化统计。

---

## 10. 平台结果（用户提供，未核验）

| 项 | 用户提供内容 | 状态 |
|---|---|---|
| 首轮 | 22 局，2 场自对局；对外 18 胜 0 负 2 平 | 未核验：本任务未登录平台、无平台记录/回放 |
| 对「第二次提交V2测试」 | 10 局：CR7.6 执红 5 局均 1:0 胜；执蓝 5 局均 0:1 负 | 未核验：同上 |
| CR7.6 ↔ 3.2 | 用户指定对应 `SkateGuard_v3_2_0.zip` | 仓库 `RELEASE_v3_2.md` 说明 3.2 尚未通过平台验证、线上基线为 3.1；两者关系未在平台侧核验 |

不能仅凭红蓝差异断定存在阵营 Bug：上述 10 局的对手、种子、重复轨迹与平台 ELO 均未取得，未做配对统计或阵营归因。

---

## 11. 缺失证据与限制

1. 本任务未连接平台、未上传、未创建平台对局；平台 ELO before/after、平台对局结果与日志不可得。
2. 基线实验在采集器升级前生成，缺少 frame/targets；候选实验已补齐，但基线未重跑（避免把“重跑”误当“同一证据”）。
3. `experiments/`、`dist/`、ACMI 与虚拟环境均被 Git 忽略；报告中的行号引用指向本地证据，仓库只保留工具、候选与报告。
4. 命中/击杀归因、平台对手强度、ELO 变化不在本报告结论内。
5. 固定场景确定性：相同 seed 不保证传入 mission，重复对局不能作为独立泛化样本。
6. `PM-ERR-004` 的 reset 连接重试目前只记录为假设；未修改 mission/runner，避免掩盖启动竞态。

---

## 12. 复现命令

```powershell
cd E:\bvrprogram-ds
$python = '.\bvr-mission-20261126\.venv\Scripts\python.exe'

# 1) 单元与回归测试
& $python scripts/test_postmatch_review.py
& $python scripts/test_trace_fields.py
& $python scripts/test_agent.py

# 2) 基线复盘（含合约自检）
& $python scripts/postmatch_review.py --experiment experiments/20261127_212737_ds_postmatch_baseline `
    --self-check --agent releases/SkateGuard_v3_2_0/player.py

# 3) 候选复盘
& $python scripts/postmatch_review.py --experiment experiments/20261127_213324_ds_postmatch_trace2 `
    --self-check --agent releases/SkateGuard_v3_2_0_trace/player.py

# 4) 修复前后对照
& $python scripts/compare_postmatch.py `
    --baseline experiments/20261127_212737_ds_postmatch_baseline/postmatch/findings.json `
    --candidate experiments/20261127_213324_ds_postmatch_trace2/postmatch/findings.json `
    --out reports/postmatch_compare_20261127.md

# 5) 重跑 4 局对照（会创建并清理自己的容器）
& $python scripts/evaluate.py --agent releases/SkateGuard_v3_2_0/player.py --opponents grind wall --repeats 1 --port 19940 --label ds_postmatch_baseline
& $python scripts/evaluate.py --agent releases/SkateGuard_v3_2_0_trace/player.py --opponents grind wall --repeats 1 --port 19941 --label ds_postmatch_trace2
```

---

## 13. 交付物与提交

| 交付物 | 路径 |
|---|---|
| 逐局复盘工具 | `scripts/postmatch_review.py` |
| 修复前后对照脚本 | `scripts/compare_postmatch.py` |
| 复盘回归测试 | `scripts/test_postmatch_review.py`、`scripts/test_trace_fields.py` |
| 合成故障样例（明确标注） | `scripts/testdata/postmatch_synthetic/` |
| 日志诊断候选 | `releases/SkateGuard_v3_2_0_trace/`（`CANDIDATE.md`） |
| 采集器 trace 字段 | `scripts/evaluate.py` |
| 本报告 | `reports/postmatch_review_20261127.md` |
| 对照表 | `reports/postmatch_compare_20261127.md` |

代码提交：`b0b0a86`、`8653225`（报告与对照表为后续提交）。仅提交到 `ds/postmatch-review`，未修改 main，未强制推送。
