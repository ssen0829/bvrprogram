# 结题增量证据包

本目录分卷保存后期平台原始回放/API快照、关键本地实验的配置/结果/冻结源码，以及dist中的历史提交包。不是本地磁盘完整备份；大型逐帧实验日志、虚拟环境和Docker磁盘未收入Git。

先核对manifest.json中的分卷SHA256，再用ZIP工具检查完整性；需要恢复原路径时请先解压到临时目录，避免覆盖队友本地修改。每个成员的相对路径、字节数与SHA256均在manifest中。最终提交包对应 `dist/CR8.4.zip`，内部3.9.1，源码 `releases/SkateGuard_v3_9_1`。

结题总结：../../reports/FINAL_PROJECT_SUMMARY.md。网站独立离线资料：../final_20261130/index.html。旧证据分卷：../../handoff/presentation_materials/evidence。
