# 三个实际平台版本对比

北京时间 2026-11-30，快照 `incoming\recent_platform_20261130_003923`；查询时间UTC `2026-11-29T16:39:27.448131+00:00`。
新增对局可能继续改变数字，本文仅对应此快照。胜/平/负均为我方视角。

| Player / ID | 外战 | 胜/平/负 | 红方胜/平/负 | 蓝方胜/平/负 | 2:0 | 平台 ELO |
|---|---:|---|---|---|---:|---:|
| CR8.1_REVENGE / 245 | 52 | 30/18/4 | 15/11/0 | 15/7/4 | 13 | 1689.57 |
| CR8.4_REVENGE / 240 | 58 | 31/20/7 | 16/10/3 | 15/10/4 | 15 | 1666.37 |
| 我已出舱感觉良好v2 / 237 | 62 | 38/14/10 | 16/11/4 | 22/3/6 | 18 | 1726.63 |

## 同条件比较

三者共有 50 个对手ID＋阵营条件，每个条件取该版本最新一场，保留原场次ID。
同名不同ID不合并；不同评测时间、随机种子和对手可变配置仍是混杂因素。

| 版本 | 胜/平/负 | 2:0 |
|---|---|---:|
| CR8.1_REVENGE | 30/16/4 | 13 |
| CR8.4_REVENGE | 26/18/6 | 13 |
| 我已出舱感觉良好v2 | 29/12/9 | 11 |

- CR8.1_REVENGE vs CR8.4_REVENGE：共有50条件，分别30/16/4与26/18/6；{'equal': 43, 'a_better': 6, 'b_better': 1}。

- CR8.1_REVENGE vs 我已出舱感觉良好v2：共有50条件，分别30/16/4与29/12/9；{'a_better': 14, 'equal': 24, 'b_better': 12}。

- CR8.4_REVENGE vs 我已出舱感觉良好v2：共有52条件，分别27/18/7与31/12/9；{'equal': 24, 'b_better': 15, 'a_better': 13}。

## 关键交锋（最新版本败局、以及v2独有胜局）

| 对手 / ID | 我方阵营 | CR8.1_REVENGE | CR8.4_REVENGE | 我已出舱感觉良好v2 |
|---|---|---|---|---|
| v9.48-Player / 224 | red | draw 1:1 / #11986 | draw 1:1 / #11584 | win 2:0 / #11462 |
| 第四次提交v5 / 231 | blue | draw 0:0 / #11971 | draw 0:0 / #11607 | win 2:1 / #11434 |
| u2.3 / 232 | red | draw 0:0 / #11747 | win 1:0 / #11604 | win 2:1 / #11404 |
| v9.97-Player / 234 | red | draw 1:1 / #11996 | draw 1:1 / #11581 | win 2:0 / #11457 |
| airprofly-v3.35 / 236 | blue | draw 1:1 / #11888 | draw 1:1 / #11591 | win 2:1 / #11436 |
| airprofly-v3.35 / 236 | red | draw 1:1 / #11757 | draw 1:1 / #11579 | win 2:1 / #11446 |
| aggressive-it12 / 241 | blue | draw 0:0 / #11928 | draw 0:0 / #11649 | win 1:0 / #11650 |
| v7c-hitv4-veto04 / 243 | blue | loss 0:1 / #11731 | loss 0:1 / #11703 | win 2:1 / #11795 |
| v7c-hitv4-veto04 / 243 | red | draw 1:1 / #11790 | loss 0:1 / #11727 | win 2:1 / #11892 |
| 第一组-ver6.1.6 / 246 | blue | loss 1:2 / #12027 | loss 1:2 / #12011 | win 2:1 / #11991 |
| 第一组-ver5.0.23 / 250 | blue | loss 1:2 / #12031 | loss 1:2 / #12003 | loss 1:2 / #12012 |
| v7d-hitv4-veto04-drop3 / 251 | blue | loss 0:1 / #12061 | loss 1:2 / #12074 | win 2:1 / #12066 |
| v7d-hitv4-veto04-drop3 / 251 | red | draw 1:1 / #12075 | draw 2:2 / #12047 | win 2:1 / #12067 |

## 回放证据与边界

- CR8.1_REVENGE / #11986 / red / v9.48-Player：[1, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11986\metadata.json:1`。
  - red_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11986\replay.acmi:3503`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧373.0s，弹药1.0：`incoming\recent_platform_20261130_003923\match_11986\replay.acmi:2310`。不将轨迹消失直接当作击毁因果。
- CR8.4_REVENGE / #11584 / red / v9.48-Player：[1, 1]，平台记录 `incoming\recent_platform_20261129_233538\match_11584\metadata.json:1`。
  - red_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261129_233538\match_11584\replay.acmi:3503`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧373.0s，弹药1.0：`incoming\recent_platform_20261129_233538\match_11584\replay.acmi:2310`。不将轨迹消失直接当作击毁因果。
- 我已出舱感觉良好v2 / #11462 / red / v9.48-Player：[2, 0]，平台记录 `incoming\recent_platform_20261130_003923\match_11462\metadata.json:1`。
  - red_1最后轨迹帧438.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11462\replay.acmi:2582`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧438.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11462\replay.acmi:2583`。不将轨迹消失直接当作击毁因果。
- CR8.1_REVENGE / #11971 / blue / 第四次提交v5：[0, 0]，平台记录 `incoming\recent_platform_20261130_003923\match_11971\metadata.json:1`。
  - blue_1最后轨迹帧323.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11971\replay.acmi:1921`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧536.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11971\replay.acmi:2967`。不将轨迹消失直接当作击毁因果。
- CR8.4_REVENGE / #11607 / blue / 第四次提交v5：[0, 0]，平台记录 `incoming\recent_platform_20261129_233538\match_11607\metadata.json:1`。
  - blue_1最后轨迹帧323.0s，弹药2.0：`incoming\recent_platform_20261129_233538\match_11607\replay.acmi:1921`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧522.0s，弹药0.0：`incoming\recent_platform_20261129_233538\match_11607\replay.acmi:2893`。不将轨迹消失直接当作击毁因果。
- 我已出舱感觉良好v2 / #11434 / blue / 第四次提交v5：[2, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11434\metadata.json:1`。
  - blue_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11434\replay.acmi:4199`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11434\replay.acmi:4200`。不将轨迹消失直接当作击毁因果。
- CR8.1_REVENGE / #11747 / red / u2.3：[0, 0]，平台记录 `incoming\recent_platform_20261130_003923\match_11747\metadata.json:1`。
  - red_1最后轨迹帧423.0s，弹药1.0：`incoming\recent_platform_20261130_003923\match_11747\replay.acmi:2532`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧386.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11747\replay.acmi:2345`。不将轨迹消失直接当作击毁因果。
- CR8.4_REVENGE / #11604 / red / u2.3：[1, 0]，平台记录 `incoming\recent_platform_20261129_233538\match_11604\metadata.json:1`。
  - red_1最后轨迹帧431.0s，弹药1.0：`incoming\recent_platform_20261129_233538\match_11604\replay.acmi:2594`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧392.0s，弹药2.0：`incoming\recent_platform_20261129_233538\match_11604\replay.acmi:2398`。不将轨迹消失直接当作击毁因果。
- 我已出舱感觉良好v2 / #11404 / red / u2.3：[2, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11404\metadata.json:1`。
  - red_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11404\replay.acmi:3911`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11404\replay.acmi:3912`。不将轨迹消失直接当作击毁因果。
- CR8.1_REVENGE / #11996 / red / v9.97-Player：[1, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11996\metadata.json:1`。
  - red_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11996\replay.acmi:3503`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧373.0s，弹药1.0：`incoming\recent_platform_20261130_003923\match_11996\replay.acmi:2310`。不将轨迹消失直接当作击毁因果。
- CR8.4_REVENGE / #11581 / red / v9.97-Player：[1, 1]，平台记录 `incoming\recent_platform_20261129_233538\match_11581\metadata.json:1`。
  - red_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261129_233538\match_11581\replay.acmi:3503`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧373.0s，弹药1.0：`incoming\recent_platform_20261129_233538\match_11581\replay.acmi:2310`。不将轨迹消失直接当作击毁因果。
- 我已出舱感觉良好v2 / #11457 / red / v9.97-Player：[2, 0]，平台记录 `incoming\recent_platform_20261130_003923\match_11457\metadata.json:1`。
  - red_1最后轨迹帧438.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11457\replay.acmi:2582`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧438.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11457\replay.acmi:2583`。不将轨迹消失直接当作击毁因果。
- CR8.1_REVENGE / #11888 / blue / airprofly-v3.35：[1, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11888\metadata.json:1`。
  - blue_1最后轨迹帧424.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11888\replay.acmi:2730`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧721.0s，弹药1.0：`incoming\recent_platform_20261130_003923\match_11888\replay.acmi:3859`。不将轨迹消失直接当作击毁因果。
- CR8.4_REVENGE / #11591 / blue / airprofly-v3.35：[1, 1]，平台记录 `incoming\recent_platform_20261129_233538\match_11591\metadata.json:1`。
  - blue_1最后轨迹帧424.0s，弹药2.0：`incoming\recent_platform_20261129_233538\match_11591\replay.acmi:2730`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧721.0s，弹药1.0：`incoming\recent_platform_20261129_233538\match_11591\replay.acmi:3859`。不将轨迹消失直接当作击毁因果。
- 我已出舱感觉良好v2 / #11436 / blue / airprofly-v3.35：[2, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11436\metadata.json:1`。
  - blue_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11436\replay.acmi:4277`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11436\replay.acmi:4279`。不将轨迹消失直接当作击毁因果。
- CR8.1_REVENGE / #11757 / red / airprofly-v3.35：[1, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11757\metadata.json:1`。
  - red_1最后轨迹帧418.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11757\replay.acmi:2723`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧721.0s，弹药1.0：`incoming\recent_platform_20261130_003923\match_11757\replay.acmi:3792`。不将轨迹消失直接当作击毁因果。
- CR8.4_REVENGE / #11579 / red / airprofly-v3.35：[1, 1]，平台记录 `incoming\recent_platform_20261129_233538\match_11579\metadata.json:1`。
  - red_1最后轨迹帧418.0s，弹药2.0：`incoming\recent_platform_20261129_233538\match_11579\replay.acmi:2723`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧721.0s，弹药1.0：`incoming\recent_platform_20261129_233538\match_11579\replay.acmi:3792`。不将轨迹消失直接当作击毁因果。
- 我已出舱感觉良好v2 / #11446 / red / airprofly-v3.35：[2, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11446\metadata.json:1`。
  - red_1最后轨迹帧721.0s，弹药1.0：`incoming\recent_platform_20261130_003923\match_11446\replay.acmi:4277`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11446\replay.acmi:4278`。不将轨迹消失直接当作击毁因果。
- CR8.1_REVENGE / #11928 / blue / aggressive-it12：[0, 0]，平台记录 `incoming\recent_platform_20261130_003923\match_11928\metadata.json:1`。
  - blue_1最后轨迹帧417.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11928\replay.acmi:2472`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧366.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11928\replay.acmi:2225`。不将轨迹消失直接当作击毁因果。
- CR8.4_REVENGE / #11649 / blue / aggressive-it12：[0, 0]，平台记录 `incoming\recent_platform_20261130_003923\match_11649\metadata.json:1`。
  - blue_1最后轨迹帧417.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11649\replay.acmi:2472`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧366.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11649\replay.acmi:2225`。不将轨迹消失直接当作击毁因果。
- 我已出舱感觉良好v2 / #11650 / blue / aggressive-it12：[1, 0]，平台记录 `incoming\recent_platform_20261130_003923\match_11650\metadata.json:1`。
  - blue_1最后轨迹帧445.0s，弹药1.0：`incoming\recent_platform_20261130_003923\match_11650\replay.acmi:2616`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧366.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11650\replay.acmi:2265`。不将轨迹消失直接当作击毁因果。
- CR8.1_REVENGE / #11731 / blue / v7c-hitv4-veto04：[0, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11731\metadata.json:1`。
  - blue_1最后轨迹帧321.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11731\replay.acmi:1912`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧543.0s，弹药1.0：`incoming\recent_platform_20261130_003923\match_11731\replay.acmi:2858`。不将轨迹消失直接当作击毁因果。
- CR8.4_REVENGE / #11703 / blue / v7c-hitv4-veto04：[0, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11703\metadata.json:1`。
  - blue_1最后轨迹帧321.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11703\replay.acmi:1912`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧544.0s，弹药1.0：`incoming\recent_platform_20261130_003923\match_11703\replay.acmi:2868`。不将轨迹消失直接当作击毁因果。
- 我已出舱感觉良好v2 / #11795 / blue / v7c-hitv4-veto04：[2, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11795\metadata.json:1`。
  - blue_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11795\replay.acmi:4244`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11795\replay.acmi:4245`。不将轨迹消失直接当作击毁因果。
- CR8.1_REVENGE / #11790 / red / v7c-hitv4-veto04：[1, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11790\metadata.json:1`。
  - red_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11790\replay.acmi:3697`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧385.0s，弹药1.0：`incoming\recent_platform_20261130_003923\match_11790\replay.acmi:2444`。不将轨迹消失直接当作击毁因果。
- CR8.4_REVENGE / #11727 / red / v7c-hitv4-veto04：[0, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11727\metadata.json:1`。
  - red_1最后轨迹帧481.0s，弹药1.0：`incoming\recent_platform_20261130_003923\match_11727\replay.acmi:3125`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧546.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11727\replay.acmi:3385`。不将轨迹消失直接当作击毁因果。
- 我已出舱感觉良好v2 / #11892 / red / v7c-hitv4-veto04：[2, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11892\metadata.json:1`。
  - red_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11892\replay.acmi:4206`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11892\replay.acmi:4207`。不将轨迹消失直接当作击毁因果。
- CR8.1_REVENGE / #12027 / blue / 第一组-ver6.1.6：[1, 2]，平台记录 `incoming\recent_platform_20261130_003923\match_12027\metadata.json:1`。
  - blue_1最后轨迹帧721.0s，弹药3.0：`incoming\recent_platform_20261130_003923\match_12027\replay.acmi:4164`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧504.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_12027\replay.acmi:3279`。不将轨迹消失直接当作击毁因果。
- CR8.4_REVENGE / #12011 / blue / 第一组-ver6.1.6：[1, 2]，平台记录 `incoming\recent_platform_20261130_003923\match_12011\metadata.json:1`。
  - blue_1最后轨迹帧721.0s，弹药3.0：`incoming\recent_platform_20261130_003923\match_12011\replay.acmi:4168`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧504.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_12011\replay.acmi:3285`。不将轨迹消失直接当作击毁因果。
- 我已出舱感觉良好v2 / #11991 / blue / 第一组-ver6.1.6：[2, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_11991\metadata.json:1`。
  - blue_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_11991\replay.acmi:4381`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧721.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_11991\replay.acmi:4382`。不将轨迹消失直接当作击毁因果。
- CR8.1_REVENGE / #12031 / blue / 第一组-ver5.0.23：[1, 2]，平台记录 `incoming\recent_platform_20261130_003923\match_12031\metadata.json:1`。
  - blue_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_12031\replay.acmi:3828`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧274.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_12031\replay.acmi:1563`。不将轨迹消失直接当作击毁因果。
- CR8.4_REVENGE / #12003 / blue / 第一组-ver5.0.23：[1, 2]，平台记录 `incoming\recent_platform_20261130_003923\match_12003\metadata.json:1`。
  - blue_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_12003\replay.acmi:3828`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧274.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_12003\replay.acmi:1563`。不将轨迹消失直接当作击毁因果。
- 我已出舱感觉良好v2 / #12012 / blue / 第一组-ver5.0.23：[1, 2]，平台记录 `incoming\recent_platform_20261130_003923\match_12012\metadata.json:1`。
  - blue_1最后轨迹帧574.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_12012\replay.acmi:3540`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_12012\replay.acmi:4131`。不将轨迹消失直接当作击毁因果。
- CR8.1_REVENGE / #12061 / blue / v7d-hitv4-veto04-drop3：[0, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_12061\metadata.json:1`。
  - blue_1最后轨迹帧342.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_12061\replay.acmi:2025`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧410.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_12061\replay.acmi:2459`。不将轨迹消失直接当作击毁因果。
- CR8.4_REVENGE / #12074 / blue / v7d-hitv4-veto04-drop3：[1, 2]，平台记录 `incoming\recent_platform_20261130_003923\match_12074\metadata.json:1`。
  - blue_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_12074\replay.acmi:4071`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧405.0s，弹药2.0：`incoming\recent_platform_20261130_003923\match_12074\replay.acmi:2506`。不将轨迹消失直接当作击毁因果。
- 我已出舱感觉良好v2 / #12066 / blue / v7d-hitv4-veto04-drop3：[2, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_12066\metadata.json:1`。
  - blue_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_12066\replay.acmi:4244`。不将轨迹消失直接当作击毁因果。
  - blue_2最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_12066\replay.acmi:4245`。不将轨迹消失直接当作击毁因果。
- CR8.1_REVENGE / #12075 / red / v7d-hitv4-veto04-drop3：[1, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_12075\metadata.json:1`。
  - red_1最后轨迹帧721.0s，弹药1.0：`incoming\recent_platform_20261130_003923\match_12075\replay.acmi:3792`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧383.0s，弹药1.0：`incoming\recent_platform_20261130_003923\match_12075\replay.acmi:2432`。不将轨迹消失直接当作击毁因果。
- CR8.4_REVENGE / #12047 / red / v7d-hitv4-veto04-drop3：[2, 2]，平台记录 `incoming\recent_platform_20261130_003923\match_12047\metadata.json:1`。
  - red_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_12047\replay.acmi:4392`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_12047\replay.acmi:4393`。不将轨迹消失直接当作击毁因果。
- 我已出舱感觉良好v2 / #12067 / red / v7d-hitv4-veto04-drop3：[2, 1]，平台记录 `incoming\recent_platform_20261130_003923\match_12067\metadata.json:1`。
  - red_1最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_12067\replay.acmi:4206`。不将轨迹消失直接当作击毁因果。
  - red_2最后轨迹帧721.0s，弹药0.0：`incoming\recent_platform_20261130_003923\match_12067\replay.acmi:4207`。不将轨迹消失直接当作击毁因果。
- CR8.1_REVENGE：外战52记录，46条独立轨迹，自对局2；日志状态{'ok': 42, 'unavailable': 12}；缺失回放[]。
- CR8.4_REVENGE：外战58记录，51条独立轨迹，自对局2；日志状态{'ok': 42, 'unavailable': 18}；缺失回放[]。
- 我已出舱感觉良好v2：外战62记录，52条独立轨迹，自对局2；日志状态{'ok': 42, 'unavailable': 22}；缺失回放[]。

## 结论

- CR8.1_REVENGE相对CR8.4_REVENGE在匹配条件中改善，但最新版本仍有蓝方集中败局，不能称为红蓝无差别必胜。
- v2整体胜率较高，同时败局较多；它在部分对手上独有优势，也在多类对手上明显退步，不能简单整体替换。
- 优先分析蓝方对v7c、v7d和第一组ver6.1.6的失败；v2对其中一些同条件能胜，具备对照价值。
- 下一轮需要从观测中的交火距离、规避响应与导弹消耗寻找可验证的局内切换条件，不按不可观测对手名字硬编码。
- 平台ELO受对手分数和时间顺序影响；本文不把累计ELO差直接当策略增益，不编造候选平台ELO。
- 日志403记为unavailable，不绕过。可下载backend日志不等于逐帧决策日志。
- 包对应以截图与历史记录为证，尚无平台上传包哈希核验；CR8.1_REVENGE名字不代表源码基于原CR8.1。

复现：`D:\python312d\python.exe scripts/compare_three_revenge.py incoming\recent_platform_20261130_003923`。
