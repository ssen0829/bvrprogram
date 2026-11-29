# 交给负责数据分析与可视化的队友

你是一名比赛汇报数据分析工程师。先读 handoff/presentation_materials/README.md，并运行 python scripts/unpack_presentation_materials.py --group platform。需要本地对照时再解压其他组。先阅读 scripts/platform_sync/README.md 与已有分析代码，复用解析工具，只分析已下载数据，不创建对局、不上传 Player、不绕过接口权限。

分析 incoming/、platform_replays/、validation/、reports/ 和版本索引，输出到 handoff/presentation_visuals/：

1. 绘制关键版本胜平负、红蓝阵营表现与对手分布，图表标注统计截止时间和样本量。
2. 有实际 ELO 历史才画曲线；只有快照则做快照表，不插值或编造最终排名。
3. 自对局、对手异常退出单列；检测跨采集批次重复记录及重复轨迹，报告记录数、唯一 match ID 数与独立轨迹数。
4. 版本比较优先匹配相同对手 Player ID 和阵营，没有共同条件就说明不能作受控比较。
5. 选 2—3 场真实代表性对局，画飞机轨迹、发射点及关键时刻，附 match ID、双方身份和我方比分。可选制作 30—45 秒无旁白字幕回放片段。
6. 导弹经过飞机附近不等于命中，依据官方事件和结果。ACMI 无法识别内部决策时必须标为推测。

交付可运行脚本、figures/ 中 PNG 或 SVG、chart_data/ 中绘图数据、findings.md 中每图结论/来源/局限、replay_storyboard.md 中展示时刻。中文图表适配 16:9 投影。合成代理不得冒充排行榜对手，不写未经验证的“最强”“保证胜利”。缺失项如实列出。
