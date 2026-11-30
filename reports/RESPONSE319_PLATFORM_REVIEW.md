# CR8.4_REVENGE 最新复盘

来源：`incoming\recent_platform_20261129_233538`。Player ID 240，源码包关联未经过平台哈希核验。

外战 40 局，自对局 2 局。红蓝分别：`{'red': {'win': 12, 'draw': 6, 'loss': 2}, 'blue': {'draw': 9, 'win': 11}}`。
外战有效独立轨迹 33 条；全部原记录保留。

| 对局 ID | 对手 / ID | 我方 | 比分 | 结果 |
|---|---|---|---|---|
| 11577 | v8.18 / 158 | blue | 1:1 | draw |
| 11578 | ue1.0 / 233 | red | 2:0 | win |
| 11579 | airprofly-v3.35 / 236 | red | 1:1 | draw |
| 11581 | v9.97-Player / 234 | red | 1:1 | draw |
| 11582 | 第四次提交v5 / 231 | red | 2:0 | win |
| 11583 | v9.84 / 228 | blue | 2:0 | win |
| 11584 | v9.48-Player / 224 | red | 1:1 | draw |
| 11585 | v7b-hitv4 / 226 | blue | 1:1 | draw |
| 11587 | v9.96 / 230 | blue | 2:0 | win |
| 11588 | airprofly-v4.3 / 223 | blue | 2:2 | draw |
| 11589 | u1.0.1-zone / 229 | blue | 1:0 | win |
| 11590 | v9.96 / 230 | red | 2:1 | win |
| 11591 | airprofly-v3.35 / 236 | blue | 1:1 | draw |
| 11592 | u2.2 / 220 | red | 1:0 | win |
| 11593 | a13a / 217 | blue | 1:0 | win |
| 11594 | 第一组-ver5.13.1 / 239 | blue | 2:0 | win |
| 11595 | u1.0.1-zone / 229 | red | 1:0 | win |
| 11596 | 第四次提交v4 / 186 | blue | 0:0 | draw |
| 11597 | airprofly-v3.36 / 238 | red | 2:2 | draw |
| 11598 | u2.3 / 232 | blue | 2:0 | win |
| 11599 | v9.48-Player / 224 | blue | 2:1 | win |
| 11600 | airprofly-v3.13 / 83 | red | 2:1 | win |
| 11601 | a13a / 217 | red | 1:2 | loss |
| 11602 | a43 / 227 | blue | 2:0 | win |
| 11603 | airprofly-v3.36 / 238 | blue | 2:2 | draw |
| 11604 | u2.3 / 232 | red | 1:0 | win |
| 11605 | airprofly-v4.3 / 223 | red | 2:2 | draw |
| 11606 | a43 / 227 | red | 2:0 | win |
| 11607 | 第四次提交v5 / 231 | blue | 0:0 | draw |
| 11608 | v9.97-Player / 234 | blue | 2:1 | win |
| 11609 | airprofly-v4.2 / 222 | blue | 2:2 | draw |
| 11610 | airprofly-v4.2 / 222 | red | 2:2 | draw |
| 11611 | v9.84 / 228 | red | 2:1 | win |
| 11612 | u2.2 / 220 | blue | 1:1 | draw |
| 11613 | 第四次提交v4 / 186 | red | 2:0 | win |
| 11614 | v8.18 / 158 | red | 2:1 | win |
| 11615 | ue1.0 / 233 | blue | 1:0 | win |
| 11616 | 第一组-ver5.13.1 / 239 | red | 2:0 | win |
| 11617 | airprofly-v3.13 / 83 | blue | 2:0 | win |
| 11618 | v7b-hitv4 / 226 | red | 0:1 | loss |

## 败局证据

- 对局 11601，red，对手 a13a，[1, 2]。
  - red_1 最后轨迹帧 721.0s，剩余弹药 0.0；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:4253`。轨迹结束不单独证明击毁原因。
  - red_2 最后轨迹帧 574.0s，剩余弹药 1.0；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:3542`。轨迹结束不单独证明击毁原因。
  - blue_1 最后轨迹帧 721.0s，剩余弹药 1.0；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:4254`。轨迹结束不单独证明击毁原因。
  - blue_2 最后轨迹帧 721.0s，剩余弹药 1.0；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:4255`。轨迹结束不单独证明击毁原因。
  - 帧 162.0s，red_2→blue_2，55.32km；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:818`。
  - 帧 163.0s，blue_2→red_2，54.66km；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:827`。
  - 帧 221.0s，red_1→blue_1，55.48km；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:1229`。
  - 帧 232.0s，blue_1→red_1，49.22km；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:1314`。
  - 帧 321.0s，blue_2→red_2，49.27km；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:1867`。
  - 帧 330.0s，red_2→blue_2，43.98km；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:1919`。
  - 帧 384.0s，blue_1→red_1，48.51km；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:2294`。
  - 帧 393.0s，red_1→blue_1，43.44km；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:2354`。
  - 帧 506.0s，red_2→blue_2，44.96km；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:3022`。
  - 帧 511.0s，blue_2→red_2，41.67km；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:3055`。
  - 帧 516.0s，red_1→blue_2，45.43km；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:3086`。
  - 帧 579.0s，blue_1→red_1，45.95km；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:3572`。
  - 帧 580.0s，red_1→blue_1，45.35km；`incoming\recent_platform_20261129_233538\match_11601\replay.acmi:3577`。
- 对局 11618，red，对手 v7b-hitv4，[0, 1]。
  - red_1 最后轨迹帧 495.0s，剩余弹药 0.0；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:2972`。轨迹结束不单独证明击毁原因。
  - red_2 最后轨迹帧 384.0s，剩余弹药 1.0；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:2369`。轨迹结束不单独证明击毁原因。
  - blue_1 最后轨迹帧 496.0s，剩余弹药 0.0；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:2976`。轨迹结束不单独证明击毁原因。
  - blue_2 最后轨迹帧 449.0s，剩余弹药 4.0；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:2748`。轨迹结束不单独证明击毁原因。
  - 帧 167.0s，red_2→blue_2，55.40km；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:843`。
  - 帧 206.0s，blue_1→red_2，48.85km；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:1079`。
  - 帧 215.0s，red_2→blue_1，43.61km；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:1141`。
  - 帧 270.0s，red_1→blue_2，55.91km；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:1549`。
  - 帧 310.0s，red_1→blue_2，41.65km；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:1793`。
  - 帧 324.0s，red_2→blue_1，44.95km；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:1893`。
  - 帧 324.0s，blue_1→red_2，44.95km；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:1895`。
  - 帧 395.0s，red_1→blue_2，44.15km；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:2417`。
  - 帧 413.0s，red_1→blue_2，40.67km；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:2508`。
  - 帧 430.0s，blue_1→red_1，41.09km；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:2612`。
  - 帧 448.0s，blue_1→red_1，33.82km；`incoming\recent_platform_20261129_233538\match_11618\replay.acmi:2739`。

## 已确认、假设与证据缺失

- 已确认：learned.py 的 PASSIVE_ONLY=True 会跳过已观测到发射导弹的敌机；这是当前策略限制，不直接证明败因。
- 待验证：对同时开火与早期规避的目标启用响应学习，可以减少远距无效追射。需本地消融和新版本平台验证。
- 新下载的 evaluation 3104 backend.log 只有评测开始/完成两行；成功42、失败0。它不是逐帧决策日志。
- 对手真实源码、平台种子是否影响轨迹、当前源码包哈希关联及逐帧运行日志仍缺失。
- 不用 ACMI 轨迹消失或最近距离推断导弹命中归属；实际比分采用平台字段。

重复组：

- [11574, 11575]
- [11581, 11584]
- [11582, 11613]
- [11583, 11587]
- [11588, 11609]
- [11590, 11611]
- [11599, 11608]
- [11605, 11610]
