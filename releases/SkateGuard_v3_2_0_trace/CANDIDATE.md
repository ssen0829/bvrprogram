# SkateGuard_v3_2_0_trace（工程诊断候选，不改战术）

- 基线：`releases/SkateGuard_v3_2_0/`（CR7.6，`SkateGuard_v3_2_0.zip` 的源码版本）
- 本目录：仅增加日志字段，**不改变任何战术、阈值、发射/防御逻辑**
- 内部包名：`selective62trace_core`（与基线 `selective62_core` 隔离，避免导入缓存串版本）

## 改动

| 位置 | 改动 | 目的 |
|---|---|---|
| `flight.py::_event` | 每条事件增加 `frame`（Player.step 的步序号） | 让报告能引用帧号，不再只有仿真时间 |
| `flight.py::_decision` | 每条决策增加 `frame` | 决策、事件、动作可按同一帧对齐 |
| `flight.py::_set_phase` | phase 事件增加 `jets`（当帧存活我机列表） | 共享阶段可追溯到具体飞机 |
| `scripts/evaluate.py`（工具） | 每帧记录增加 `frame`、`targets`（各机当帧目标名列表），并逐行 flush | 复盘可验证 target_select 映射；崩溃时保留已写证据 |

动作序列与基线逐帧一致：`scripts/test_trace_fields.py` 用同一观测序列对比 3.2 基线与本候选，4 步动作完全相同。

## 验证命令

```powershell
$python = '.\bvr-mission-20261126\.venv\Scripts\python.exe'
& $python scripts/test_trace_fields.py
& $python scripts/package.py --agent releases/SkateGuard_v3_2_0_trace --validate-only
& $python scripts/evaluate.py --agent releases/SkateGuard_v3_2_0_trace/player.py --opponents grind wall --repeats 1 --port 19941 --label ds_postmatch_trace
```

对照实验与发现见 `reports/postmatch_review_20261127.md`。
