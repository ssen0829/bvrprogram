# 队友本机启动

安装 Git、Python 3.12、Docker Desktop（Linux 容器），先启动 Docker 引擎。
克隆本仓库后，在仓库根目录执行 PowerShell：

```powershell
py -3.12 -m venv bvr-mission-20261126/.venv
& ./bvr-mission-20261126/.venv/Scripts/python.exe -m pip install ./bvr_env-2.0.0-py3-none-any.whl
docker pull registry.baiyangtimes.com/cloud/afsim_mission:v1.1.12
& ./bvr-mission-20261126/.venv/Scripts/python.exe scripts/package.py --agent releases/SkateGuard_v3_11_0 --validate-only
& ./bvr-mission-20261126/.venv/Scripts/python.exe scripts/evaluate.py --agent releases/SkateGuard_v3_11_0/player.py --opponents grind wall --repeats 1 --port 19925 --label teammate_baseline
```

若镜像仓库不可访问，请向队友索取官方 `afsim_mission_v1.1.12_amd64.tar.gz`，然后 `docker load -i <文件路径>`。
官方场景已包含在 `bvr-mission-20261126/scenarios/air_to_air`。镜像归原提供方所有，仓库不包含镜像或 Tacview 安装包。
评测结果、原始帧和 ACMI 生成到 `experiments/`，不纳入 Git。

当前 **CR8.5** 的源码为 `releases/SkateGuard_v3_11_0/`，提交包为 `dist/CR8.5.zip`。此前 3.10.0 未发布；源码目录和包内目录未改名。
所有版本的源码、排行榜名称与提交包名对应见 [VERSION_MAP.md](VERSION_MAP.md)，机器可读映射为 `release_versions.json`。新机器 ZIP 不在 Git 中时，可运行 `scripts/package.py --agent releases/SkateGuard_v3_11_0`，会按映射生成 `dist/CR8.5.zip`。
当前参数、实测对照和限制见 [评测报告](reports/CR86_RELEASE_REVIEW.md)，历史源码均保留用于对照。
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
