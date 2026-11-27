# 天穹战机1.0 / SkateGuard_v3_3_0

- 基线：`releases/SkateGuard_v3_2_0_trace/`（3.2 selective62 + frame/jets 日志字段）
- 内部包名：`v33_core`（独立于 3.2 的 `selective62_core`）
- 平台对应：按上传时间（21:59 本地开始对局）与首射行为推断为平台上的「天穹战机1.0」；平台不提供源码指纹，**此为行为推断，不是平台侧核验**。

## 战术参数（相对 3.2）

| 项 | 3.2 | 本版 |
|---|---|---|
| 迎头（aspect ≤60°）发射距离 | 62 km | **50 km** |
| 横向/航向未知 | 54 km | **46 km** |
| 背离（冷目标） | 35 km | **32 km** |
| 威胁距离 / TTC / 保持 | 60 km / 60 s / 10 s | **45 km / 45 s / 8 s** |
| urgent（EXTEND 阈值） | 60 km | **32 km** |
| 同目标间隔 / 在空上限 | 45 s / 2 | 45 s / 2（项目要求 ≥45 s，未改） |

保留 3.2 的各机独立决策、射后支援、无弹撤离、防御缓存与 trace 日志字段（`frame` / `phase.jets`）。

## 平台战绩（用户上传的 1.0，只读下载 48 场）

截至下载时：46 场外战 **32 胜 9 平 5 负（69.6%）**；红 16-4-2，蓝 16-5-3；2 场自战。败局均对第一组/第五组/第三组强队。

- 胜局：我方首射均值 255 s、平均发射 42.7 km、1.12 命中/场；敌方首射 155 s、59.4 km、0.47 命中/场。
- 败局：敌方首射 152–174 s、7.8 发/场；我方首射 235–284 s、4.2 发/场、0.4 命中/场。
- 结论：近距收口能提高命中，但**首射晚于对手 80–100 s**，败局被先手压制。

## 本地验证（固定场景，红蓝各一场）

| 对手集 | 结果 | 同分 ELO 比较值（非平台预测） |
|---|---|---|
| Grind/Wall/3.1/3.0/2.2（10 局） | 6 胜 3 平 1 负 | +80 |
| 2.1/2.0（4 局） | 2 胜 2 平 | +32 |

- 对 Grind 出现 0:0 互毁平（3.2 为 1:0 双胜），是已知代价。
- 行为测试：`test_agent` 6/6、`test_independent` 13/13（1 跳过）、`package.py --validate-only` 通过。

## 指纹与包

- Python 源码指纹（仅 `.py`）：`6141d9341dd0033a7c297edbbf6ee07196f38b83d6ca8cf30e8ece4159d9d7c4`
- 本地构建 ZIP：`dist/SkateGuard_v3_3_0.zip`（36,325 字节）
  SHA256：`ab6ec5b9d1c0698818ec8b54c3d11edbfd5579ce15fc2e243afd24a3e5c37b34`
- 说明：该 ZIP 构建于 2026-11-27 21:47（本地），与平台 21:59 开始的对局时间吻合；平台未回传包指纹，映射仍属推断。

## 验证命令

```powershell
$python = '.\bvr-mission-20261126\.venv\Scripts\python.exe'
& $python scripts/package.py --agent releases/SkateGuard_v3_3_0 --validate-only
& $python scripts/test_agent.py
& $python scripts/test_independent.py
& $python scripts/evaluate.py --agent releases/SkateGuard_v3_3_0/player.py --opponents grind wall releases/SkateGuard_v3_1_0/player.py releases/SkateGuard_v3_0_0/player.py releases/SkateGuard_v2_2_0/player.py --repeats 1 --port 19942 --label v33_check
```

平台回放与逐场指标见 `validation/tianqiong_platform_summary_20261127.json`；本地紧凑结果见 `validation/v3_4_local_results.json`。
