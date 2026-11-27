# BVR 2v2 参赛本地自测包（2026-11-26）

用于在本机启动与赛事平台相同版本的 AFSIM mission，开发并自测 Player。平台地址：https://race.we-taos.com/guide

## 文件

- `afsim_mission_v1.1.12_amd64.tar.gz`：平台当前使用的 mission Docker 镜像，Linux AMD64。
- `bvr_2v2_scenarios.zip`：完整场景目录。镜像不含场景，启动时必须挂载。
- `bvr_env-2.0.0-py3-none-any.whl`：环境、动作接口和 `bvr-match` 自测工具；已检查仅含 bvr_env 和安装元数据。
- `bt_demo.zip`：可修改的 Player 模板，压缩包中已有 `bt_demo/` 顶层目录。
- `SHA256SUMS`：用于检查文件是否完整。

不需要安装或运行赛事平台后端。详细动作、观测和提交规范请查看平台参赛指南及其下载区的 Player 开发指南。

## 准备

安装 Docker Desktop（Windows 使用 WSL 2 引擎）或 Linux Docker、Python 3.10–3.12。Apple Silicon 等 ARM 设备需要 Docker 的 linux/amd64 仿真支持；未在 ARM 环境验证。

Linux/WSL 在本目录执行：

```bash
sha256sum -c SHA256SUMS
docker load -i afsim_mission_v1.1.12_amd64.tar.gz
unzip bvr_2v2_scenarios.zip -d scenarios
unzip bt_demo.zip
python3 -m venv .venv
. .venv/bin/activate
python -m pip install bvr_env-2.0.0-py3-none-any.whl
```

Windows PowerShell 在本目录执行（需先启动 Docker Desktop）：

```powershell
Get-FileHash .\afsim_mission_v1.1.12_amd64.tar.gz -Algorithm SHA256
# 将结果与 SHA256SUMS 中对应值比较
# Docker Desktop 支持读取 gzip 压缩的 docker save 文件。
docker load -i .\afsim_mission_v1.1.12_amd64.tar.gz
Expand-Archive .\bvr_2v2_scenarios.zip -DestinationPath .\scenarios
Expand-Archive .\bt_demo.zip -DestinationPath .
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .\bvr_env-2.0.0-py3-none-any.whl
```

首次安装 Python 依赖可能需要网络，或提前准备依赖离线包。若本机已有旧版同名 wheel，请使用新包重新安装：`python -m pip install --force-reinstall --no-deps bvr_env-2.0.0-py3-none-any.whl`。

## 启动 mission

镜像默认命令是 `/bin/bash`，必须指定 mission 程序。场景是单独挂载的，请勿使用旧场景替代。

Linux/WSL：

```bash
docker run -d --name bvr-mission -p 127.0.0.1:19920:19920 \
  -v "$PWD/scenarios/air_to_air:/scenario:ro" -w /scenario \
  registry.baiyangtimes.com/cloud/afsim_mission:v1.1.12 \
  /afsim290/install/linux/bin/mission /scenario/2v2_six_dof.20250214-rl-decision.txt
docker logs bvr-mission
```

Windows PowerShell：

```powershell
$scenario = (Resolve-Path .\scenarios\air_to_air).Path
docker run -d --name bvr-mission -p 127.0.0.1:19920:19920 `
  -v "${scenario}:/scenario:ro" -w /scenario `
  registry.baiyangtimes.com/cloud/afsim_mission:v1.1.12 `
  /afsim290/install/linux/bin/mission /scenario/2v2_six_dof.20250214-rl-decision.txt
docker logs bvr-mission
```

使用已激活虚拟环境的终端自测：

```bash
bvr-match --red bt_demo/player.py --blue bt_demo/player.py --ip 127.0.0.1 --port 19920 --replay-dir ./replays
```

对局结束后终端会显示结果和 ACMI 回放路径。若端口 19920 已被占用，将上面 Docker 端口映射左侧的 `19920` 换成空闲端口，并将 `bvr-match --port` 改为同一端口。结束后清理容器：`docker rm -f bvr-mission`。

每位参赛选手每天最多成功上传 3 次；校验失败不占次数，北京时间 00:00 重置。对局与最终结果以平台为准。
