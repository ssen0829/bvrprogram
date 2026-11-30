# 第二组 BVR 比赛汇报资料

本目录用于队友克隆项目后制作 **10 分钟汇报 + 5 分钟点评**。压缩资料是 2026-11-29 的历史快照，本地后续修改不自动包含在该快照中。后续 CR8.7 已出现平台记录，线上 17 胜 6 负 17 平，详见 reports/CR87_PLATFORM_REVIEW.md；下面“候选未上传”描述仅属于打包时快照，不能作为最新状态。证据共 12,489 个文件、10 份独立 ZIP，压缩约 305 MiB，解压约 1.81 GiB；包含所有分卷的普通 git clone 即可获取，无需 Git LFS 或平台账号。

## 克隆与使用

```powershell
git clone https://github.com/ssen0829/bvrprogram.git
cd bvrprogram
python scripts/unpack_presentation_materials.py --verify-only
python scripts/unpack_presentation_materials.py
```

已有仓库的队友先提交或保存自己的修改，再 `git pull --ff-only`。脚本只依赖 Python 3.10+ 标准库。验证会检查每份 ZIP 与每个成员文件的 SHA256；解压恢复到原相对路径，遇到已有不同内容的文件会停止，不会覆盖。完整解压需要约数 GB 可用空间，请先查看 `evidence/manifest.json` 中 files 的 bytes 总和；不必在 C 盘操作。

只做平台图表时可减少解压量：

```powershell
python scripts/unpack_presentation_materials.py --group platform
```

分析现有资料不需要平台账号、Playwright、Docker 或原作者的 Python 绝对路径。重新跑仿真需要按仓库环境说明安装依赖及 Docker；仅制作 PPT 无需运行比赛。旧报告里的 `D:\bvrprogram` 是原工作目录，在队友机器上按仓库根目录替换。

## 从哪里开始读

1. `VERSION_MAP.md`、`release_versions.json`：排行榜名称与内部版本的对应关系。
2. `reports/MERGE8184_RELEASE_REVIEW.md`：最新合并策略、真实结果与限制。
3. `reports/MERGE8184_MATCH_TABLE.md`：逐局本地对照。
4. `reports/MERGE8184_PLATFORM_REVIEW.md`：CR8.6 线上失利与证据缺口。
5. `reports/CR81_BRANCH_REVIEW.md`、`reports/CR84_RELEASE_REVIEW.md`：关键历史策略。
6. `reports/THREE_VERSION_PLATFORM_REVIEW.md`、`reports/THREE_VERSION_TRAJECTORY_EVIDENCE.md`：历史平台比较，注意快照时间。
7. `releases/`：历史源码；`scripts/platform_sync/analyze_head_to_head.py` 等为已有回放解析工具。

## 压缩资料包含什么

- `platform_*.zip`：incoming 与 platform_replays 下允许分享的 ACMI、metadata、API 行缓存、索引和分析说明；不同采集批次可能重复，不得把它们直接相加为独立样本。
- `local_sources_and_results_*.zip`：历史实验源码、冻结源码、manifest、逐局结果与汇总。用于追溯策略迭代，不含全部历史逐帧遥测。
- `merge8184_detailed_*.zip`：本轮合并候选及对照、淘汰分支的逐帧遥测、回放和控制台日志，支持详细复盘。
- `release_archives_*.zip`：历史提交包、校验值和版本索引。只分析源码时不必解压此组。
- `evidence/manifest.json`：每份文件的原路径、所属分卷、大小和 SHA256；分卷独立 ZIP，不需外部压缩软件。

## 必须统一的事实

| 平台/候选名称 | 内部版本 | 状态 |
|---|---|---|
| CR8.1 | 3.6.0 | 已有平台记录 |
| CR8.4 | 3.9.1 | 已有平台记录 |
| CR8.6 | 3.13.0 | 用户确认实际上传 |
| CR8.1-plus | 3.14.0 | 本地候选，未确认上传 |
| CR8.7_candidate | 3.15.0 | 本地候选，未上传 |

最新合并候选完整 24 个本地条件：**11 胜 13 平 0 负**。双方均完成的 15 个条件：实际 8.4 为 **4 胜 9 平 2 负**，合并版 **6 胜 9 平 0 负**。原版其余 9 次因 Docker 磁盘空间故障未完成，不能说已完成 24 局受控升级验证。84 项是测试执行次数，包含继承用例重复，不是 84 个独立场景。随机种子未受控，候选平台 ELO 未测。

平台表现、具体对手、阵营、自对局、对手异常退出和重复轨迹必须保留。合成代理不是排行榜对手源码，规则识别不是神经网络训练；不要写“稳赢”“保证第一”。不同对手池下的 ELO 快照不能证明策略净提升。

## 三人分工

- 技术复盘：使用 `prompts/01_research.md`，输出 `handoff/presentation_research/`。
- 数据与回放图：使用 `prompts/02_visuals.md`，输出 `handoff/presentation_visuals/`。
- PPT 整合：使用 `prompts/03_slides.md`，结合前两份交付，输出 `handoff/final_presentation/`。

建议每人创建自己的 Git 分支，避免同时覆盖同一份 PPT。

## 仍需人工补充

- 主办方 `ppt模板.pptx`：目前只有通知截图信息，未找到本地原文件，不在资料包中。
- 最终榜单截图、最终统计截止时间：现有数据只是采集快照，不自动代表最终成绩。
- 队员姓名、实际分工、汇报人，以及可公开展示的比赛趣事或照片。

浏览器会话、账号凭据、本机平台 config.json、虚拟环境、Docker 镜像未打包。源码中的鉴权字段名称属于程序实现，不是可用的登录凭据。
