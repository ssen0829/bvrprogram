# 队友本机启动

安装 Git、Python 3.12、Docker Desktop（Linux 容器），先启动 Docker 引擎。
克隆本仓库后，在仓库根目录执行 PowerShell：

```powershell
py -3.12 -m venv bvr-mission-20261126/.venv
& ./bvr-mission-20261126/.venv/Scripts/python.exe -m pip install ./bvr_env-2.0.0-py3-none-any.whl
docker pull registry.baiyangtimes.com/cloud/afsim_mission:v1.1.12
& ./bvr-mission-20261126/.venv/Scripts/python.exe scripts/package.py --agent releases/SkateGuard_v3_1_0 --validate-only
& ./bvr-mission-20261126/.venv/Scripts/python.exe scripts/evaluate.py --agent releases/SkateGuard_v3_1_0/player.py --opponents grind wall --repeats 1 --port 19925 --label teammate_baseline
```

若镜像仓库不可访问，请向队友索取官方 `afsim_mission_v1.1.12_amd64.tar.gz`，然后 `docker load -i <文件路径>`。
官方场景已包含在 `bvr-mission-20261126/scenarios/air_to_air`。镜像归原提供方所有，仓库不包含镜像或 Tacview 安装包。
评测结果、原始帧和 ACMI 生成到 `experiments/`，不纳入 Git。

当前平台提交为 `releases/SkateGuard_v3_3_0/`（平台名「天穹战机1.0」，外战 32 胜 9 平 5 负，版本对应为行为推断）。
下一提交候选为 `releases/SkateGuard_v3_5_0/`（「天穹战机1.1（稳版）」），本地对照与限制见 `RELEASE_v3_5.md`；尚未上传平台。
`releases/SkateGuard_v3_4_0/` 是激进早手实验版，不建议上传；`releases/SkateGuard_v3_3_0/` 是平台 1.0 的源码。
3.2 试验候选保留在 `releases/SkateGuard_v3_2_0/`，3.1 线上基线在 `releases/SkateGuard_v3_1_0/`；历史参数与限制见各自 RELEASE 文档。
候选参数、结果和限制见 `RELEASE_v3_1.md`，平台回放发现见 `PLATFORM_FINDINGS_20261127.md`。
本地对战不需要 GPU。不要更改官方物理参数来提高成绩。

## 同步平台回放（可选）

```powershell
Copy-Item scripts/platform_sync/config.example.json scripts/platform_sync/config.json
& ./bvr-mission-20261126/.venv/Scripts/python.exe -m pip install playwright
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $PWD '.playwright-browsers'
& ./bvr-mission-20261126/.venv/Scripts/python.exe -m playwright install chromium
& ./bvr-mission-20261126/.venv/Scripts/python.exe scripts/platform_sync/platform_sync.py login
& ./bvr-mission-20261126/.venv/Scripts/python.exe scripts/platform_sync/platform_sync.py sync --limit 2
```

使用本人平台账号登录；凭据、浏览器会话、下载资料和本机配置均被 Git 忽略。需要代理时自行修改 config.json。
每次运行下载工具前设置相同的 PLAYWRIGHT_BROWSERS_PATH。更多选项见下载工具 README。

## 协作

每人使用独立分支。新候选使用独立目录和不同的内部 Python 包名，避免导入缓存串版本。
保留红蓝换边、对手版本、代码指纹及失败记录，不将固定场景重复对局当作独立胜率证据。
仓库未包含大体积实验快照和回放，必要时通过其他渠道分享。
