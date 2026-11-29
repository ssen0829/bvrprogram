# 提交包与排行榜名称对照

当前 CR8.5 对应 CR8.5.zip，源码 releases/SkateGuard_v3_11_0/。此前 3.10.0 未发布。
CR8.6_candidate.zip 对应 3.13.0，用户已确认实际上传为 CR8.6，Player ID 218。
最新 CR8.7_candidate.zip 对应 3.15.0，建议评测名称 CR8.7，尚未上传；完整结论见 reports/MERGE8184_RELEASE_REVIEW.md。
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
| [CR8.7_candidate.zip](dist/CR8.7_candidate.zip) | SkateGuard_v3_15_0.zip | 未发布，建议 CR8.7 | local_candidate_partial_baseline_comparison |
| [CR8.1_plus_candidate.zip](dist/CR8.1_plus_candidate.zip) | SkateGuard_v3_14_0.zip | 未发布，建议 CR8.1-plus | local_validated_unpublished_candidate |

完整证据、原包时间、Player ID、哈希及可逆映射见 release_versions.json；平台字段快照在 validation/platform_version_metadata.json。
cr777、cr777.1、cr777.2、cr777.3 没有找到 dist 中可验证对应包，未将其他包强行改成这些名称。
源码目录继续保留 SkateGuard_v... 名称，避免破坏历史实验引用。重新打包和审计脚本通过 scripts/dist_artifacts.py 解析当前包名。
重新生成 ZIP 会改变哈希，须重新审计并更新索引；本轮不重新打包。

```powershell
Get-FileHash .\dist\CR8.5.zip -Algorithm SHA256
```
