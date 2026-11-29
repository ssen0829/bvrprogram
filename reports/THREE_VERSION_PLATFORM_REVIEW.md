# CR8.1、CR8.4、CR8.5 平台对照

快照：2026-11-29T13:21:09+08:00。合并只读缓存，保留原始记录。
按相同对手 Player ID + 我方阵营各取最近记录；保留平台 seed 但未按种子配对，对手池不同，不能用总胜率或 ELO 直接断言策略进步。

| 版本 | 胜 / 负 / 平 / 自战 | 已下载 / 记录 | 已下载独立轨迹 |
|---|---|---|---|
| CR8.1 | 63 / 25 / 46 / 2 | 57 / 136 | 50 |
| CR8.4 | 63 / 17 / 42 / 2 | 124 / 124 | 56 |
| CR8.5 | 28 / 4 / 8 / 2 | 42 / 42 | 32 |

## 可比对手与阵营

- CR8.1 vs CR8.4：56 格，{'CR8.1': {'draw': 13, 'win': 36, 'loss': 7}, 'CR8.4': {'draw': 14, 'win': 37, 'loss': 5}}。
- CR8.1 vs CR8.5：8 格，{'CR8.1': {'win': 8}, 'CR8.5': {'win': 6, 'draw': 1, 'loss': 1}}。
- CR8.4 vs CR8.5：10 格，{'CR8.4': {'win': 8, 'draw': 2}, 'CR8.5': {'win': 8, 'draw': 1, 'loss': 1}}。
- 三版共同格：8。

## CR8.5 全部外战

| match ID | 对手 | 阵营 | 我方:对手 | 结果 |
|---|---|---|---|---|
| 9418 | airprofly-v3.31 (ID 184) | red | 2:1 | win |
| 9417 | u1.0 (ID 179) | red | 1:0 | win |
| 9416 | 第四次提交v4 (ID 186) | red | 1:0 | win |
| 9415 | u1.3 (ID 189) | blue | 0:0 | draw |
| 9414 | u1.1 (ID 181) | red | 1:0 | win |
| 9413 | 第四次提交v3 (ID 174) | blue | 1:0 | win |
| 9412 | v15-Player (ID 169) | blue | 2:0 | win |
| 9411 | airprofly-v3.29 (ID 171) | blue | 2:0 | win |
| 9410 | airprofly-v3.30 (ID 183) | blue | 2:0 | win |
| 9409 | 第一组-ver5.9.1 (ID 178) | red | 1:1 | draw |
| 9408 | airprofly-v3.31 (ID 184) | blue | 2:2 | draw |
| 9407 | 第四次提交v3复测 (ID 175) | blue | 1:0 | win |
| 9406 | v52 (ID 180) | red | 2:0 | win |
| 9405 | 第一组-ver5.9 (ID 177) | blue | 0:2 | loss |
| 9404 | 第四次提交v3.1 (ID 176) | red | 2:1 | win |
| 9403 | 第四次提交v3复测 (ID 175) | red | 2:1 | win |
| 9402 | 第四次提交v4 (ID 186) | blue | 2:1 | win |
| 9401 | airprofly-v3.32 (ID 185) | red | 2:1 | win |
| 9400 | v52 (ID 180) | blue | 2:0 | win |
| 9399 | airprofly-v3.28 (ID 170) | red | 1:2 | loss |
| 9398 | 第一组-ver6.1.5 (ID 187) | red | 2:1 | win |
| 9397 | 第一组-ver5.9 (ID 177) | red | 1:1 | draw |
| 9396 | 第一组-ver5.9.1 (ID 178) | blue | 0:2 | loss |
| 9395 | u1.0 (ID 179) | blue | 1:0 | win |
| 9394 | 第一组-ver5.2.1 (ID 182) | red | 1:0 | win |
| 9393 | v14.2 (ID 168) | red | 2:0 | win |
| 9392 | 第一组-ver5.0.13 (ID 188) | red | 1:1 | draw |
| 9391 | 第四次提交v3 (ID 174) | red | 2:1 | win |
| 9390 | airprofly-v3.30 (ID 183) | red | 2:1 | win |
| 9389 | airprofly-v3.32 (ID 185) | blue | 2:0 | win |
| 9387 | airprofly-v3.29 (ID 171) | red | 2:1 | win |
| 9386 | v14.2 (ID 168) | blue | 2:0 | win |
| 9385 | 第一组-ver5.0.13 (ID 188) | blue | 2:0 | win |
| 9382 | u1.3 (ID 189) | red | 0:0 | draw |
| 9380 | u1.1 (ID 181) | blue | 1:0 | win |
| 9379 | 第四次提交v3.1 (ID 176) | blue | 1:0 | win |
| 9376 | v15-Player (ID 169) | red | 2:0 | win |
| 9375 | 第一组-ver6.1.5 (ID 187) | blue | 1:2 | loss |
| 9374 | airprofly-v3.28 (ID 170) | blue | 2:2 | draw |
| 9369 | 第一组-ver5.2.1 (ID 182) | blue | 0:0 | draw |

## 调度观察

玩家快照中 CR8.5 的 evaluation_completed=42、evaluation_total=42、evaluation_status=completed；排行榜只计外战 40 场，与 42 条原始记录中的两场自对局相符。
后端日志 `incoming/cr85_live_review/shared_logs/eval_2956/backend.log:1`：北京时间 13:08:55 开始，42 局，请求/实际并发均 3；第 2 行：13:15:01 收尾，总 42、成功 42、失败 0、缺失 0、状态 completed。
这说明当前首批评测任务已完成，不是 Agent 运行卡住。其他玩家随后评测时可能再与该 Player 配对；仅凭这些数据不能确定下一轮的触发机制或等待时长。日志只有后端启动/收尾，不含 Player 决策。

## 下一版选择原则

8.1、8.4、8.5 都作为真实历史源码基线。拆开目标选择、火力时序、支援与开局几何分别做消融，不因版本号更大而优先选用。
8.1/8.4 的旧对手与 8.5 首批新对手缺少完全共同样本时，明确标记，不能把新对手名称当旧对手混补。平台 ACMI 用于提出假设，本地测试用于验证工程和战术变化，最后仍需新版平台实测。
