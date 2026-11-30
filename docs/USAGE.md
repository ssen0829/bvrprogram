# 运行与接入

## 环境

- Python 3.10+；建议3.12。
- Agent、测试和提交包构建仅使用标准库。
- 仅重生成图表需要 Matplotlib：`python -m pip install -r requirements-viz.txt`。
- 完整比赛另需主办方环境、场景与运行器；当前仓库不附环境wheel、Docker镜像、参考对手或场景资产。

## 验证与打包

```bash
python -m unittest discover -s tests -v
python tools/build_submission.py
```

第一条命令运行33项检查：合法动作、缺失观测、目标索引、来弹几何、跨局清理、发射确认、目标排序、支援与标签修订，以及评分示例。测试数据为可控fixture，不启动实际飞行仿真。

第二条命令先核对源码SHA256，验证红蓝降级接口，再生成`dist/CR8.7.zip`与同名`.sha256`。压缩包顶层为`CR8.7/`，入口为`player.py`，内核位于`merge315_core/`。打包后会在临时目录解压并用独立Python进程验证入口。

公开构建包与历史上传包的目录和文档不同，ZIP哈希不相同。Python策略文件逐字节保留；[identity.json](../data/identity.json)同时记录历史包哈希和当前每个Python文件哈希。平台未提供上传包哈希，版本对应依据是当时交付记录与平台名称，不能冒称平台签名认证。

## Player接口

```python
from agent.player import Player

player = Player()
player.reset(side="red", platforms=["red_1", "red_2"])
actions = player.step(observation)  # observation由比赛运行器提供
player.close()
```

`observation`按平台名组织，每个成员包含`agent_flag`、`agent_done`及`obs`；`obs`需要比赛运行器提供的`raw`态势与当前`targets`顺序。输出为每架存活飞机的四字段动作：`maneuver`、`direction`、`target_select`、`launch_select`。

运行器的数值枚举和观测契约由比赛环境定义，不能直接接入其他空战仿真并假定语义相同。缺失原始态势时只返回降级占位动作，不凭空推测目标。

## 修改策略

当前代码作为赛后冻结参考。直接编辑Python文件后，打包工具会因哈希变化停止。开展新实验时应复制为新分支、记录新的身份与哈希，重新验证，而不是让改动后的策略继续冒用历史CR8.7成绩。

## 重生成图表

```bash
python -m pip install -r requirements-viz.txt
python tools/render_results.py
```

图表只读取`data/results.json`，不访问平台，不需要账号。网页可能停止服务，但保留的数据与说明无需联网即可阅读。
