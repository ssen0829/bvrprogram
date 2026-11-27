# Windows 参赛 / 观战手册

适用：Windows 10 / 11 64 位。赛事提供的 mission 镜像版本为 **v1.1.12**。观测和动作字段请查阅 [Player 开发指南](https://race.we-taos.com/api/docs/player-guide)，其中附有完整的真实运行观测样例。

分两种角色：

| 角色 | 需要装什么 |
|------|-----------|
| 参赛队员（只看结果、做提交） | 浏览器 + **Tacview**（看回放），不需要 Python / Docker |
| 本地自测 / 主办方（自己起 mission） | Python 3.10/3.11 + Docker Desktop + bvr_env + Tacview |

---

## 1. 参赛队伍：下载 Tacview 看自己的对局

1. 打开 Tacview 官网：<https://www.tacview.net/product/en/>，或直接到下载页
   <https://www.tacview.net/download/en/>。
2. 下载并安装 **Tacview Standard（免费版）** 即可；Advanced 是付费版，功能更多但不必须。
3. 回到赛事平台 → 「对战记录」，找到本队参与的对局那一行，点右侧的 **ACMI** 下载按钮，
   得到 `2v2_replay_20261116_143000.acmi` 之类的文件。其它队伍的对局不会出现在列表里，也不能下载。
4. 双击该 `.acmi` 文件（或拖进 Tacview 窗口）即可打开。

Tacview 里常用操作：

- 时间轴拖动 / 空格播放暂停；默认从红方视角开始。
- 右键点飞机 → **Focus / Lock On**（锁定跟随），可分别观察红蓝双方。
- 切换到 **2D / 3D / 地图** 视角；按 `Tab` 可看事件列表（发射、命中、阵亡）。
- 导弹轨迹用不同颜色区分；结合事件时间能看出「为什么这发没打中」。

> 只有**评估成功**的场次才会产出 ACMI。若该行没有 ACMI 下载按钮，说明这场
> `error_message` 非空（mission 没连上、Player 报错等），先看对战记录里的错误原因。

Windows 上打不开 / 下载异常：

| 现象 | 处理 |
|------|------|
| 双击没反应 | 右键 → 打开方式 → 选 Tacview；或先开 Tacview 再 `File → Open` |
| 文件变成 `.acmi.txt` | 浏览器自动加了后缀，手动改回 `.acmi`，并关闭浏览器的「自动添加扩展名」 |
| 文件内容只有几行 | 文件没写完，联系管理员重新导出；正常的 ACMI 每帧都有 `#时间` 与实体行 |
| 提示版本不兼容 | 升级到 Tacview 较新版本（建议 1.9+），ACMI 头部为 `FileType=text/acmi/tacview` |

---

## 2. 本地自测 / 主办方：在 Windows 起整套环境

### 2.1 Python（建议 3.10 或 3.11）

```powershell
# 从 python.org 安装 64 位 Python 后，用 py 启动器建虚拟环境
cd C:\work\bvr_elo\backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -i https://pypi.org/simple -r requirements-dev.txt
```

如果 `Activate.ps1` 报「禁止运行脚本」，只当前用户放开一次：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 2.2 Docker Desktop + mission 镜像（离线 tar）

1. 安装 Docker Desktop，勾选 **Use WSL 2 based engine**，启动后确认右下角鲸鱼图标是绿色。
2. 向主办方拿到 `afsim_mission_*.tar`（几百 MB，不走镜像仓库），解压/复制到本地目录。
3. 在赛事平台「参赛指南 → 下载文件」下载 `bvr_2v2_scenarios.zip`，解压到 `C:\work\bvr_2v2_scenarios`。
   镜像里**没有**场景文件，必须挂载；解压后的 `air_to_air` 目录含 `2v2_six_dof*.txt` 与
   `platforms/`、`weapons/` 等依赖，缺一不可。
4. 导入并起容器：

```powershell
docker load -i .\afsim_mission_2v2.tar
docker images | Select-String afsim        # 记下输出的 REPOSITORY:TAG

$SCEN = "C:\work\bvr_2v2_scenarios\air_to_air"

# 关键：镜像默认 CMD 是 /bin/bash，直接 `docker run -d <镜像名>:<TAG>` 会「秒退」
# （容器 Exited (0)、docker logs 为空）。必须显式给出 mission 命令并挂载场景。
# 赛事提供 v1.1.12 镜像：场景自带 grpc_server 块
docker run -d --name afsim-2v2 -p 127.0.0.1:19920:19920 `
  -v "${SCEN}:/scenario:ro" <镜像名>:<TAG> `
  /afsim290/install/linux/bin/mission /scenario/2v2_six_dof.20250214-rl-decision.txt

docker ps --filter name=afsim-2v2                       # 状态应为 Up，端口 127.0.0.1:19920->19920/tcp
docker logs afsim-2v2 | Select-String "GRPC Server listening"   # 看到这行才算启动成功
```

`<镜像名>:<TAG>` 以 `docker load` / `docker images` 打印的为准，不要写死。

Linux / WSL 版同一命令（去掉 PowerShell 的反引号续行）：

```bash
docker run -d --name afsim-2v2 -p 127.0.0.1:19920:19920 \
  -v "$SCEN":/scenario:ro <镜像名>:<TAG> \
  /afsim290/install/linux/bin/mission /scenario/2v2_six_dof.20250214-rl-decision.txt
docker logs afsim-2v2 | grep 'GRPC Server listening'
```

### 2.3 安装 bvr_env 并起后端

```powershell
# 仍在 backend 目录下
pip install ..\demos\bvr_env-2.0.0-py3-none-any.whl
pip install gymnasium

$env:AFSIM_IP = "127.0.0.1"
$env:AFSIM_BASE_PORT = "19920"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8020   # 8000 可能已被占用
```

另开一个 PowerShell 检查：

```powershell
Invoke-RestMethod http://localhost:8020/api/health
# status=ok, match_backend=afsim
```

前端可选（不装也能用后端托管的生产页面）：

```powershell
cd ..\frontend
npm install
npm run build     # 产物 frontend\dist 由 FastAPI 直接托管，单端口（示例 8020）
```

---

## 3. Windows 打包提交包

入口文件必须叫 `player.py`（或上传时指定 `entry_file`），允许在 zip 的子目录里。

```powershell
cd C:\work\bvr_elo\backend\players\examples
Copy-Item -Recurse bt_demo my_bt
# 修改 my_bt\player.py / tree.py
Compress-Archive -Path .\my_bt -DestinationPath .\my_bt.zip -Force
```

也可安装 7-Zip 右键压缩为 zip。**不要用 rar / 7z 格式**，平台只收 `.zip` / `.py`。

---

## 4. Windows 常见坑

| 现象 | 处理 |
|------|------|
| `python` 不是内部命令 | 用 `py -3.11`；或安装时勾选 Add Python to PATH |
| `Activate.ps1` 禁止运行 | 见 2.1，设置 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| 终端中文乱码 | `chcp 65001` 切到 UTF-8；记录日志时用 `Start-Transcript` |
| 容器秒退：`docker ps` 里没有、`Exited (0)`、`docker logs` 为空 | 镜像 CMD 是 `/bin/bash`，直接 `docker run -d <镜像名>:<TAG>` 必退；按 2.2 显式给 mission 命令并挂载场景目录 |
| Docker 起容器报端口占用 | `netstat -ano | findstr 19920` 找 PID，`taskkill /PID <pid> /F` |
| 评估每场都报 `AFSIM_IP 未配置` | PowerShell 环境变量只在当前窗口有效，重新执行 `$env:AFSIM_IP=...` 再起后端 |
| 上传报「入口文件不存在」 | zip 里必须是 `player.py` 或 `xxx/player.py`；不要压缩成 `my_bt/my_bt/player.py` 两层同名目录 |
| ACMI 按钮没出现 | 该场评估有错误；先看 `error_message`，再看 `backend\logs\eval-*\backend.log` |

---

## 5. 安全提醒

- 演示账号仅供体验，**不要用于正式提交**。
- 正式部署前必须改 `bvr_elo.env` 里的 `AUTH_SECRET`、`ADMIN_USERNAME`、`ADMIN_INIT_PASSWORD`。
- 镜像 tar 体积大，不要传到代码仓库或聊天群；按主办方给的渠道获取。
