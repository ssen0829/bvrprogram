# 交给负责技术复盘的队友

你是一名比赛结题汇报工程师。先读 handoff/presentation_materials/README.md，再直接分析本仓库，整理第二组 BVR 空战 Agent 比赛成果。汇报共 10 分钟，另有 5 分钟点评。不改 Agent、不上传平台、不覆盖现有资料。

主要证据为 README.md、VERSION_MAP.md、release_versions.json、reports/、validation/、releases/。需要实验原始数据时运行 python scripts/unpack_presentation_materials.py。所有写作输出放在 handoff/presentation_research/。

请交付：

1. project_story.md：任务、输入输出、计分目标；源码 reset 到 step 的实际流程，沿用实际阶段名称；5—7 个关键迭代节点，每个说明问题、改动、原因、验证结果和局限。
2. version_timeline.csv：版本、排行榜名称、改动、结果与证据路径。重点解释实际 CR8.1、CR8.4 的优点及后续为何组合，也保留一次失败迭代。
3. evidence_index.md：每个关键结论与数字对应到文件、对局 ID、阵营、帧号或日志行。说明跨局状态、重复帧、缺失观测、合法动作和发射预约等工程实现及验证。
4. questions_for_team.md：无法从代码确认的姓名、分工和趣事标为待补，不推测。

区分平台实测、本地历史源码对战和合成代理；区分已确认问题、待验证假设及缺失证据。规则适配不能称为神经网络训练。版本映射以 README 和索引为准，未上传候选不能写成平台成绩。最终建议 10 分钟叙事取舍和逐部分时长。
