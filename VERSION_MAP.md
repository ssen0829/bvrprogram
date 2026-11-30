# 提交包与排行榜名称对照

???????`dist/CR8.1_REVENGE_delayed_candidate.zip`???3.22.0???`releases/SkateGuard_v3_22_0`?????????ID??3.19?????????????????????35???????????42?????15?23?4??16?22?4??2:0?6????????????????????62?????????????????????????[??](reports/COMMIT322_REVIEW.md)?3.21????????

用户已确认：`CR8.8`（Player255，北京时间2026-11-30 01:12:35）上传的是`CR8.1_REVENGE_initiative_candidate.zip`，内部3.20.0。不是旧3.16的`CR8.8_candidate.zip`。平台未提供上传包哈希；32个开发组同条件表现落后3.19，停止推荐为升级，保留组未开启。见`evaluation/reports/3.20.json`。

最新候选：`dist/CR8.1_REVENGE_initiative_candidate.zip`，内部3.20.0，源码`releases/SkateGuard_v3_20_0`，尚未上传、未分配平台ID。以3.19为父版，增加已确认首次迎头交火的编队首发配合。30个本地条件13胜16平1负→16胜14平0负；2:0均为6场，62项检查通过。[报告](reports/INITIATIVE320_REVIEW.md)。

截图关联：平台`CR8.1_REVENGE`（ID245）上传包为`CR8.4_REVENGE_adaptive_candidate.zip`，内部3.19.0；名称中的8.1不表示其直接父版本是原CR8.1。平台`CR8.4_REVENGE`（ID240）关联`CR8.4_recovery_candidate.zip`，内部3.18.0。`我已出舱感觉良好v2`（ID237）截图关联`CR8.1.zip`。这些对应尚无平台上传包哈希核验。[实战对比](reports/THREE_REVENGE_COMPARISON.md)。

`dist/CR8.4_recovery_candidate.zip` 对应 `releases/SkateGuard_v3_18_0`，建议平台名 CR8.4-recovery。原版8.4派生，仅取消开局35秒偏置。尚未上传，未与任何平台Player ID绑定。[对照报告](reports/CR84_RECOVERY_REVIEW.md)。

原版 8.1 小改候选：`dist/CR8.1_refined_candidate.zip` 对应 `releases/SkateGuard_v3_17_0`。建议名称 CR8.1-refined，尚未建立平台版本对应；不是旧的 3.14.0 / CR8.1-plus。唯一战术改动为支援预算 35→25 秒。24 局对照 9胜14平1负→10胜14平0负，详见 [报告](reports/CR81_REFINED_REVIEW.md)。

当前 CR8.5 对应 CR8.5.zip，源码 releases/SkateGuard_v3_11_0/。此前 3.10.0 未发布。
CR8.6_candidate.zip 对应 3.13.0，用户已确认实际上传为 CR8.6，Player ID 218。
CR8.7 已在平台出现（Player 225），外战 17 胜 6 负 17 平；此前交付包 CR8.7_candidate.zip 对应 3.15.0，平台未暴露上传包哈希。线上结果见 reports/CR87_PLATFORM_REVIEW.md，不能继续称为已证实升级。
CR8.8_candidate.zip 对应 3.16.0，尚未上传；28 个本地条件净增加一胜，存在三场胜转平，平台强度未验证。
CR8.1_plus_candidate.zip 是直接基于 8.1 的另一条支线，内部版本 3.14.0，建议单独评测名 CR8.1-plus，未上传。
这里只修改 ZIP 外部文件名；所有 ZIP 的字节和 SHA256 均保持原样，内部目录、入口和源码导入未改。
内部 README、旧报告中的建议版本号是生成时的历史标签；当前对应关系以本表为准。
inferred = 按时间推定，未拿到平台上传包哈希；UNCONFIRMED = 未确认发布关系；UNPUBLISHED / DRAFT = 明确未发布；DEV = 开发快照。
平台 API 的无时区 created_at 按 UTC 解释，再加八小时，与用户截图北京时间一致。创建时间与 ZIP 生成时间相近仅是辅助证据。

| 现在文件名 | 原文件名 | 平台创建时间（北京） | 对应依据 |
|---|---|---|---|
| [DEV_my_agent.zip](dist/DEV_my_agent.zip) | my_agent.zip | — | development_snapshot |
| [CR7.zip](dist/CR7.zip) | SkateGuard_v1_0_2.zip | 2026-11-27T16:01:52.284679+08:00 | strong_time_and_history_match |
| [UNCONFIRMED_SkateGuard_v2_0_0.zip](dist/UNCONFIRMED_SkateGuard_v2_0_0.zip) | SkateGuard_v2_0_0.zip | — | unconfirmed |
| [CR7.2_inferred.zip](dist/CR7.2_inferred.zip) | SkateGuard_v2_1_0.zip | 2026-11-27T16:27:21.872661+08:00 | inferred_from_time |
| [CR7.3_inferred.zip](dist/CR7.3_inferred.zip) | SkateGuard_v2_2_0.zip | 2026-11-27T16:45:12.559246+08:00 | inferred_from_time |
| [CR7.4.zip](dist/CR7.4.zip) | SkateGuard_v3_0_0.zip | 2026-11-27T17:07:51.185827+08:00 | user_confirmed |
| [CR7.5.zip](dist/CR7.5.zip) | SkateGuard_v3_1_0.zip | 2026-11-27T17:31:26.740880+08:00 | user_confirmed |
| [CR7.6.zip](dist/CR7.6.zip) | SkateGuard_v3_2_0.zip | 2026-11-27T17:49:46.326868+08:00 | user_confirmed |
| [CR7.7.zip](dist/CR7.7.zip) | SkateGuard_v3_3_0.zip | 2026-11-27T23:57:47.688057+08:00 | history_and_time_match |
| [CR7.8.zip](dist/CR7.8.zip) | SkateGuard_v3_4_0.zip | 2026-11-28T16:57:27.631574+08:00 | user_confirmed |
| [CR7.9.zip](dist/CR7.9.zip) | SkateGuard_v3_5_0.zip | 2026-11-28T23:08:10.201635+08:00 | history_and_time_match |
| [CR8.1.zip](dist/CR8.1.zip) | SkateGuard_v3_6_0.zip | 2026-11-28T23:40:02.068303+08:00 | user_confirmed |
| [CR8.2.zip](dist/CR8.2.zip) | SkateGuard_v3_7_0.zip | 2026-11-28T23:58:31.750166+08:00 | history_and_time_match |
| [UNCONFIRMED_CR8.3_SkateGuard_v3_8_0.zip](dist/UNCONFIRMED_CR8.3_SkateGuard_v3_8_0.zip) | SkateGuard_v3_8_0.zip | — | unconfirmed |
| [DRAFT_SkateGuard_v3_9_0.zip](dist/DRAFT_SkateGuard_v3_9_0.zip) | SkateGuard_v3_9_0.zip | — | unpublished_draft |
| [CR8.4.zip](dist/CR8.4.zip) | SkateGuard_v3_9_1.zip | 2026-11-29T01:08:22.568675+08:00 | history_and_time_match |
| [UNPUBLISHED_SkateGuard_v3_10_0.zip](dist/UNPUBLISHED_SkateGuard_v3_10_0.zip) | SkateGuard_v3_10_0.zip | — | user_confirmed_unpublished |
| [CR8.5.zip](dist/CR8.5.zip) | SkateGuard_v3_11_0.zip | — | user_confirmed |
| [EXPERIMENTAL_roles62_v3_12_0.zip](dist/EXPERIMENTAL_roles62_v3_12_0.zip) | SkateGuard_v3_12_0.zip | 未发布 | experimental_regression_not_recommended |
| [CR8.6_candidate.zip](dist/CR8.6_candidate.zip) | SkateGuard_v3_13_0.zip | CR8.6，用户确认 | user_confirmed |
| [CR8.7_candidate.zip](dist/CR8.7_candidate.zip) | SkateGuard_v3_15_0.zip | 平台 CR8.7 已出现；包哈希未核验 | platform_name_observed_archive_hash_unverified |
| [CR8.8_candidate.zip](dist/CR8.8_candidate.zip) | SkateGuard_v3_16_0.zip | 未发布，建议 CR8.8 | local_candidate_small_net_gain_platform_unmeasured |
| [CR8.1_plus_candidate.zip](dist/CR8.1_plus_candidate.zip) | SkateGuard_v3_14_0.zip | 未发布，建议 CR8.1-plus | local_validated_unpublished_candidate |

完整证据、原包时间、Player ID、哈希及可逆映射见 release_versions.json；平台字段快照在 validation/platform_version_metadata.json。
cr777、cr777.1、cr777.2、cr777.3 没有找到 dist 中可验证对应包，未将其他包强行改成这些名称。
源码目录继续保留 SkateGuard_v... 名称，避免破坏历史实验引用。重新打包和审计脚本通过 scripts/dist_artifacts.py 解析当前包名。
重新生成 ZIP 会改变哈希，须重新审计并更新索引；本轮不重新打包。

```powershell
Get-FileHash .\dist\CR8.5.zip -Algorithm SHA256
```
