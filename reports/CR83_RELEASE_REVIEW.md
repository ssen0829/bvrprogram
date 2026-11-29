# CR8.3 / SkateGuard 3.8 候选评测

新包：`dist/UNCONFIRMED_CR8.3_SkateGuard_v3_8_0.zip`。保留 CR8.2 的 58/48 km 发射窗口，加入二号机开局 35 秒侧移、待发请求覆盖计数、防御转弯早期同参考目标还击。
同组 14 场：CR8.2 为 9 胜 4 平 1 负，新候选为 10 胜 3 平 1 负，均无运行错误。收益较小，未测得新版平台 ELO，不能宣称已超过榜首。

## 修改与证据

- 平台观察：对第四次提交v2 的十条记录只有两条独立轨迹；对手有开局侧移和 EXTEND 发射。行号、帧和比分见 `reports/CR82_PLATFORM_LATEST.md`。
- 已复现工程问题：已出现导弹之外的待发请求不计入覆盖，可能导致短时间重复投弹。新增待发预留，确认或 6 秒结算到期后释放；重置清空。
- 战术假设：固定场景高位二号机先侧移可改善首轮几何。只在有己方雷达目标、未防御、未发射且时间小于 35 秒时使用；一号机保持原策略。
- 防御还击只允许同一可见逃逸参考目标、46 km 内且来弹不进入 20 km/20 秒紧急门限；保留机头、弹药、间隔、待发和覆盖门控，实际动作继续 EXTEND。
- 缺失：平台 Player 决策日志、真实对手源码。因此不能把上述假设直接当成平台败因。

## 相同对手与阵营对照

| 对手 | CR8.2 红 / 蓝 | CR8.3 红 / 蓝 |
|---|---|---|
| releases/SkateGuard_v3_2_0/player.py | win (2:0) / win (1:2) | win (2:0) / win (0:2) |
| grind | draw (0:0) / draw (0:0) | win (1:0) / win (0:1) |
| benchmarks/cr77_guardian/player.py | draw (2:2) / win (0:2) | draw (2:2) / draw (2:2) |
| wall | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| benchmarks/cr77_entry54/player.py | win (2:0) / win (0:2) | win (2:0) / win (0:2) |
| experiments/cr79/late48/player.py | win (2:0) / win (0:1) | win (2:0) / win (0:2) |
| experiments/cr83/offset66proxy/player.py | draw (2:2) / loss (2:1) | loss (1:2) / draw (2:2) |

比分均按红:蓝显示。最明显收益：Grind 两平变两胜。回退：Guardian 蓝方胜变平。合成压力对手 offset66proxy 总成绩均为一负一平，只是胜负阵营变化。它是依据观察构造的压力样例，不是榜首源码或经验证的行为克隆。
额外直面对 CR8.2 两场均平。最终发布源码再跑四场：对 3.6 两平，对 Grind 两胜。
所有对局使用官方本地场景、新容器、红蓝双侧；仅一轮，种子不能保证可复现。独立任务和自适应选参不等于独立统计验证。

## 实际检查与复现

46 项检查通过；三个新增行为用例在 3.7 上确实断言失败、在新版通过。检查覆盖 reset、合法动作、延迟发射、参考目标、防御优先级、终局规则，同时验证 ZIP CRC、包内源码、提取导入和冻结评测源码一致。
合成 1500 步 p99 0.526 ms；不视作平台时限保证。

```powershell
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_cr83.py
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_cr83.py
.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/report_cr83.py
D:\python312d\python.exe scripts/test_sync_redaction.py
```

包字节数：39793；SHA256：`371bc260e819d04393ab576788316f6ec13b35e505d4fb6a23499a315f7a01ed`。
完整逐局结果、错误数、路径和候选筛选结果见 `validation/cr83_comparison.json`。平台下载工具的网络异常输出已去除请求头，新增失败注入用例已通过。
