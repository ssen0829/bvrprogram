# 修复前后对照

## 汇总

| 指标 | 基线 | 候选 |
|---|---|---|
| 计划局数 | 4 | 4 |
| 实际运行 | 4 | 4 |
| 有效局 | 4 | 4 |
| 错误局 | 0 | 0 |
| 胜 | 4 | 4 |
| 平 | 0 | 0 |
| 负 | 0 | 0 |
| 自对局 | 0 | 0 |

## 逐场

| 对局 | 基线阵营/结果 | 候选阵营/结果 | 红余/蓝余（基线→候选） |
|---|---|---|---|
| grind/blue | blue/win | blue/win | 0/1 → 0/1 |
| grind/red | red/win | red/win | 1/0 → 1/0 |
| wall/blue | blue/win | blue/win | 0/2 → 0/2 |
| wall/red | red/win | red/win | 2/0 → 2/0 |

## 发现代码变化

| 代码 | 基线 | 候选 | 变化 |
|---|---|---|---|
| PM-CON-002 | 1 | 1 | 持平 |
| PM-DEF-002 | 2 | 2 | 持平 |
| PM-ERR-004 | 4 | 4 | 持平 |
| PM-LOG-004 | 4 | 0 | 消除 |
| PM-MISS-004 | 4 | 0 | 消除 |
| PM-MISS-005 | 4 | 0 | 消除 |
| PM-MISS-006 | 1 | 0 | 消除 |

## 分类计数

| 分类 | 基线 | 候选 |
|---|---|---|
| confirmed_problem | 4 | 0 |
| hypothesis | 7 | 7 |
| missing_evidence | 9 | 0 |

## 合约自检

| 检查 | 基线 | 候选 |
|---|---|---|
| action-contract | pass | pass |
| duplicate-step | observed | observed |
| missing-observation | pass | pass |
| reset-isolation | pass | pass |
| shared-update | pass | pass |
| trace-fields | missing | pass |

> 说明：本地评估不产生平台 ELO；候选与基线使用相同对手、场景、端口区间和红蓝安排。
