# 平台优先的前瞻评测

本协议从2026-11-30开始执行。历史对手全部属于开发资料；现有本地测试是工程回归，不能证明平台实力。

冻结基线为Player245（CR8.1_REVENGE/3.19，截图关联，API未提供上传包哈希）。候选3.20已冻结源码和ZIP，用户明确尚未上传，因此没有平台版本对应，也没有平台提升结论。

## 运行

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONIOENCODING='utf-8'
D:\python312d\python.exe scripts/test_evaluation_protocol.py
D:\python312d\python.exe scripts/evaluation_protocol.py report --label 3.20 --snapshot incoming/recent_platform_20261130_011235
```

协议已初始化，不要重新执行init。protocol_v1.json、candidates中的源码/包哈希不得覆盖。新候选使用新label。

平台上传由用户完成。拿到明确Player ID后再绑定，不能仅按名称、创建时间猜测：

```powershell
D:\python312d\python.exe scripts/evaluation_protocol.py bind --label 3.20 --player-id <实际ID> --basis "用户确认上传3.20包及平台名称"
```

之后沿用只读下载器刷新，--summary-only避免把新保留组的逐局比分打印到终端。原始API/回放仍保存用于校验；这不是权限隔离的盲测系统，需遵守不提前查看保留结果的工作约定。

```powershell
D:\python312d\python.exe scripts/collect_recent_platform.py --since <最近快照目录> --player CR8.1_REVENGE --player <候选平台名称> --summary-only
D:\python312d\python.exe scripts/evaluation_protocol.py report --label 3.20 --snapshot <新快照目录>
```

原始记录分页合并；抓取页中旧ID状态变化会刷新；已缓存未完成目标对局尽量继续翻页核对。超出5000条边界未核对的ID会列入unresolved_not_revalidated，不用旧胜局静默填补。排行榜累计数字是原始记录，不能当匹配条件统计。

## 分组和准入

- 冻结时已有209个跨队Player ID全部归开发组。它们即使以前没实测，也不能重新命名为未见保留组。
- 之后首次出现的Player ID按固定salt和ID的SHA256预先分组，约1/3保留。分组不读取胜负，红蓝属于同一组。
- 候选冻结前已见的对手不用于该候选保留验证；一次开启的保留组对手不能被后续候选再次当新证据。
- 开发筛选至少24条件/12个对手，保留至少12条件/6个对手，红蓝均衡。必须有回放、足够独立轨迹，错误和未完成记录单列。
- 按相同对手ID、相同阵营各取最新一场；最新未完成时不得回退到旧胜局。同名不同ID不合并。
- 统计胜平负、2:0、红蓝表现、每项退步和逐局ID。重复轨迹保留原记录，另算有效证据；相同轨迹对跨不同对手ID出现时合并统计簇。
- 开发筛选要求胜局增加、两侧不减胜不增负、2:0不减少且无胜平负退步；这是保守筛选条件，不是强度证明。
- 正常报告不输出保留对手逐局战果，也不输出会泄露保留战果的累计胜率/ELO。原始数据仍由用户保留。

开发筛选通过且保留覆盖足够后才运行以下命令；开启后无论成功失败都消耗这组保留证据，不可调参后重新宣称未见：

```powershell
D:\python312d\python.exe scripts/evaluation_protocol.py report --label 3.20 --snapshot <新快照目录> --open-holdout
```

保留结果同样检查红蓝、2:0与退步；按对手/重复轨迹簇做描述性bootstrap。仅当筛选通过且得分差区间下界大于0时记positive_platform_signal。否则为not_established。即使通过，也不保证普遍获胜、统计因果或平台ELO上涨：场景、种子和对手可变配置未受控。

保留轨迹与开发轨迹重复会标记污染，不能据此认证提升。若一直没有足够新对手，明确报告证据不足，不拿旧对手填补。

## 当前交付

- reports/3.20.json：awaiting_platform_mapping。
- reports/3.20_diagnostic_240.json、237.json：仅诊断旧平台版本相对245，绝不绑定到3.20。
- 本轮平台资料：incoming/recent_platform_20261130_011235，16个新回放；日志403如实记unavailable。
- 没有上传、创建对局、修改平台调度或发布新策略；3.20 ZIP字节保持不变。
