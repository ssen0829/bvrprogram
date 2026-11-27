# Player 开发指南（行为树）

本版本只支持 **`bt`（行为树）** 一种选手类型。系统把每架己方飞机交给你的决策代码，你返回「机动 + 方向 + 目标选择 + 是否发射」，剩下交给仿真。

参考实现：`backend/players/examples/bt_demo/`（可直接打包提交，也是新人模板）。

---

## 1. 运行方式

```
local_runner.run_local_match()
   │
   ├─ 加载红方 Player（你的包）       ← Player.reset(side="red", platforms=[...])
   ├─ 加载蓝方 Player（基线或对手包）  ← Player.reset(side="blue", ...)
   │
   └─ for step in range(MATCH_MAX_STEPS):
        obs = env.unwrapped.data            # AFSIM mission 的 re2v2 原始数据
        act_r = red.step(wrap(obs, "red"))  # 你的代码，只拿到己方平台
        act_b = blue.step(wrap(obs, "blue"))
        env.step(act_r | act_b)             # mission 推进一帧并返回记分板
```

- 默认启用选手沙箱，双方 Player 分别运行；观测顶层只有己方平台，但 `obs["raw"]` 包含全局态势，可用于决策。
- 每场对局都是新实例：`reset()` 会被重新调用，不要依赖模块级状态跨局累积（会被复用进程污染）。
- 单方选手代码异常、沙箱超时或动作非法时该方按 0:2 判负；非自战正常计入 ELO。基础设施错误或双方同时故障则对局作废。

---

## 2. 必须实现的接口

### 2.1 导出 `Player`

上传包的入口文件（默认 `player.py`）里必须能拿到 `Player`。支持以下写法：

```python
class Player:            # 1. 类，系统会实例化
    ...
Player = Player          # 入口文件末尾导出

Player = MyPlayer        # 2. 别名导出类
Player = MyPlayer()      # 3. 直接导出实例
Player = build_player    # 4. 工厂函数，调用后返回类或实例
```

### 2.2 生命周期

```python
class Player:
    def reset(self, *, side: str, platforms: list[str], **kwargs) -> None:
        """每场开始调用一次。side 是 'red' 或 'blue'，platforms 形如 ['red_1','red_2']。"""

    def step(self, observation: dict) -> dict:
        """每个仿真步调用一次，返回 {平台名: 动作}。"""

    def close(self) -> None:
        """可选。对局结束清理资源。"""
```

> 选手代码需要实际提供 `reset()` 和 `step()`；不要依赖运行沙箱中存在平台内部的 `BasePlayer`。

---

## 3. 观测（observation）

本节以当前线上相同的 mission 镜像、场景和平台观测适配代码为准，并通过独立对局采样核对了开局、目标跟踪、发射、在飞导弹、命中和飞机消失时的观测。第 3.6 节提供实测完整 `observation` JSON。3.1 节的简要示例为便于阅读做了截取和取整，3.6 节的完整样例保留运行时原值；实际值随对局变化，没有覆盖到的可选字段以当前场景代码为准。

常用单位：距离和海拔为**米（m）**，速度和速度分量为**米/秒（m/s）**，时间及持续时间为**秒（s）**，经纬度和姿态/相对方位角为**度（°）**。ID、数量和 0/1 状态没有物理单位。`x/y` 是经纬度别名，单位仍是度。遇到未定义含义的辅助字段，不应自行假设单位。

`step(observation)` 收到的是普通 Python 字典；顶层只列出己方飞机名，例如红方 `red_1`、`red_2`。但每架飞机的 `obs["raw"]` 都含完整双方态势，可用于决策。注意不要把传给 `step` 的顶层 `observation` 和其中单架飞机的 `obs` 混淆：

```python
snap = observation.get("red_1", {})
obs = snap.get("obs", {})
me = obs.get("self", {})
targets = obs.get("targets", [])
raw = obs.get("raw", {})
```

### 3.1 单架飞机观测结构

下面省略 `raw` 的内容；第 3.4 节列出其字段。`self` 与 `targets` 同时出现在单机快照顶层和 `obs` 中，内容相同，推荐从 `obs` 读取。

```python
{
  "red_1": {
    "agent_flag": "red",
    "agent_done": False,
    "self": {...},                 # 与 obs["self"] 内容相同
    "targets": [...],              # 与 obs["targets"] 内容相同
    "obs": {
      "time": 4.0,                 # 仿真时间，秒
      "self": {
        "name": "red_1", "side": "red", "id": 3,
        "pos": {"latitude": 48.7142, "longitude": 1.0193, "altitude": 5503.7,
                "x": 1.0193, "y": 48.7142, "z": 5503.7},
        "att": {"heading": 82.18, "pitch": 15.79, "roll": -13.09},
        "speed": 274.64, "current_fuel": 0.0, "is_alive": 1,
        "weapons": {"fox3": {"type": "MEDIUM_RANGE_RADAR_MISSILE", "on": 1,
                             "count": 4.0, "time_since_last_fired": 1.7976931348623157e308}},
        "missiles_left": 4
      },
      "targets": [{
        "name": "blue_1", "target_id": 1, "range_m": 198606.4,
        "info": {...}              # 第 3.3 节
      }],
      "distances": {"red_1": 0.0, "blue_1": 198606.4},
      "raw": {...}                 # 第 3.4 节
    }
  },
  "red_2": {...}
}
```

上面 `distances` 只展示部分键；实际包含当前可用的其他平台，也可能包含导弹。红蓝名称和 ID 以当局数据为准。`agent_done=True` 表示平台适配器将其标为结束，但 **`False` 不保证飞机仍存活**：实测飞机被击落并从 `raw` 消失后，该字段仍可能为 `False`，此时 `self.is_alive` 为 `None`，位置为空。安全的判断方式如下，也兼容上传试跑的假观测：

```python
def is_alive(name, snap):
    if not snap or snap.get("agent_done", False):
        return False
    obs = snap.get("obs") or {}
    raw = obs.get("raw")
    side = snap.get("agent_flag")
    if isinstance(raw, dict) and isinstance(raw.get(side), dict):
        platform = raw[side].get(name)
        return isinstance(platform, dict) and platform.get("is_alive", 1) != 0
    # 上传校验用假观测没有 raw / is_alive。
    return (obs.get("self") or {}).get("is_alive", 1) != 0
```

### 3.2 本机字段 `obs["self"]`

| 字段 | 类型 / 单位 | 含义 |
|---|---|---|
| `name`、`side`、`id` | 字符串、字符串、整数或 `None` | 本机名称、阵营、平台 ID。 |
| `pos` | 字典 | `longitude` 经度、`latitude` 纬度（度），`altitude` 海拔高度（米）；`x` 等于经度、`y` 等于纬度、`z` 等于海拔高度。**x/y 不是以米为单位的平面坐标。** |
| `att` | 字典，度 | `heading` 航向、`pitch` 俯仰、`roll` 滚转。航向以北为 0、东为 90；实测可能出现负值，可用 `heading % 360` 归一化。 |
| `speed` | 数值，m/s | 本机速度大小。需要速度分量时读取 `raw[side][name]["vel"]`。 |
| `is_alive` | 1、0 或 `None` | 原始平台状态；平台消失时可为 `None`，应结合前面的 `is_alive()` 判断。 |
| `weapons` | 字典 | 当前场景输出的武器明细，通常为 `weapons["fox3"]`；不存在时可能是空字典。 |
| `missiles_left` | 整数 | 对观测到的武器 `count` 求和；当前场景只采集 `fox3`。 |
| `current_fuel` | 数值或 `None` | 场景辅助字段；实测为 0，代码会覆盖原始燃油值，不建议用作真实燃油余量。 |

`weapons["fox3"]` 含 `type`（型号）、`on`（0/1）、`count`（剩余数量，可能是浮点数）、`time_since_last_fired`（距离上次发射的秒数）。从未发射时实测该时间为极大的浮点数，并非 `None`。

### 3.3 本机目标 `obs["targets"]`

这是本机当前跟踪列表，**按 `range_m` 从近到远排序**，不是全局敌机列表。每项有 `name`（目标名）、`target_id`、`range_m`（米）、`info`。当距离不可获得时适配器可能返回无穷大。两架己机的列表可以不同，也可能随每步变化。

`info` 是对应原始航迹对象，当前场景字段如下：

| 字段 | 含义 |
|---|---|
| `target_id`、`target_name`、`target_side_name`、`target_model`、`target_contact_type` | 目标 ID、名称、阵营、型号和接触类型。 |
| `target_longitude`、`target_latitude`、`target_altitude` | 目标经度、纬度（度）及海拔高度（米）。这些值由场景读取目标平台状态，不保证是带误差的雷达测量值。 |
| `target_heading`、`target_pitch`、`target_roll` | 目标姿态，度；航向可能为负值。 |
| `target_speed` | 目标速度大小，m/s。 |
| `target_vel` | 目标速度分量，优先读取 `vel_north`、`vel_east`、`vel_up`，单位 m/s。实测还可能出现 `target_vel_north`、`target_vel_east`、`target_vel_up` 额外键，来源于复用对象，不宜与前三个字段混用。 |
| `id`、`name`、`sideName`、`model`、`contact_type` | **本机** ID、名称、阵营、型号和类型，不是目标信息。 |
| `lon`、`lat`、`alt`、`heading`、`pitch`、`roll`、`speed` | **本机**经纬度、高度、姿态和速度。 |

上表本机 `lon/lat` 和姿态单位为度，`alt` 为米，`speed` 为 m/s；名称、型号、阵营、ID 和类型没有物理单位。`info` 当前由场景读取目标平台状态构造，已跟踪不意味着字段存在雷达测量误差。

`aspect_deg`、`closure_mps`、`alt_diff_m` 不保证由当前真实目标列表直接提供；需要时由位置、速度和航向自行计算。`range_m` 优先使用全局 `distances`，缺失时回退到航迹信息或估算。

### 3.4 全局原始态势 `obs["raw"]`

实测顶层包含 `time`、`message_type`、`red`、`blue`、`distances`、`angles`、`targets`、`redFOV`、`blueFOV`、`fires`、`hits`、`missed`。同一帧内各己机观测携带相同全局态势；飞机或导弹消失后，其键可能不再存在。

| 路径 | 含义 |
|---|---|
| `raw["time"]`、`raw["message_type"]` | 仿真时间（秒）、`"situation"`。 |
| `raw["red"]`、`raw["blue"]` | 以平台名为键的双方飞机与在飞导弹字典。 |
| `raw["distances"][a][b]` | 平台 a 到 b 的斜距，米；平台消失时对应键可能消失。 |
| `raw["angles"]["los"][a][b]` | a 相对自身航向看 b 的水平相对方位角，度；前方约 0，右侧为正、左侧为负。 |
| `raw["angles"]["aa"][a][b]` | b 相对自身航向看 a 的水平相对方位角，度；前方约 0，右侧为正、左侧为负。不是现成的统一约定 aspect 指标。 |
| `raw["fires"]`、`raw["hits"]`、`raw["missed"]` | 按武器平台名索引的发射、命中、未命中事件；输出后会清空，按帧读取和自行累计。 |
| `raw["targets"]`、`raw["redFOV"]`、`raw["blueFOV"]` | 场景采集器的内部汇总字段，存在对象复用、覆盖或未清理情况；不要当作全局目标清单。优先读各飞机自己的 `raw[side][name]["targets"]`。 |

`raw[side][platform_name]` 的字段：

| 字段 | 含义 |
|---|---|
| `id`、`entity_type`、`is_alive` | 平台 ID、类型（如 `fighter`、`missile`）、有效状态。 |
| `pos`、`att`、`speed` | 位置、姿态和速度大小，格式与 3.2 相同。 |
| `vel` | `vel_north`、`vel_east`、`vel_up`，m/s。 |
| `climb` | 部分六自由度平台的飞行航迹角，单位度，向上为正；可能缺失，不要与 `vel_up`（m/s）混用。 |
| `sensor` | 传感器状态字典，目前只写第一个传感器的 `on`（0/1），可能缺失。 |
| `targets` | 当前平台的原始航迹字典：键是目标平台名，值为 3.3 的 `info`。 |
| `weapons` | 武器明细；在飞导弹通常为空字典。 |
| `current_fuel`、`state`、`mID`、`groupID`、`num`、`from_airport`、`my_airspace` | 场景辅助字段；可能为空字符串、0 或缺失，不保证具有稳定战术含义。 |

在飞导弹还可能含 `commander_name`、`firing_platform`、`target_platform_name`、`time_since_creation`（秒）和 `active_track_count`（传感器活动跟踪数，可能缺失）。例如：

```python
raw = (observation.get("red_1", {}).get("obs") or {}).get("raw") or {}
for missile_name, item in (raw.get("blue") or {}).items():
    if item.get("entity_type") == "missile":
        print(missile_name, item.get("firing_platform"), item.get("target_platform_name"))
```

不要仅凭 `active_track_count` 或到目标的距离断言已命中、必然自导或必然失效。

事件字段以实际出现为准：

- `fires[weapon_name]`：`time`、`message_type`、`commander_name`、`firing_id`、`firing_platform`、`firing_type`、`firing_side`、`firing_pos`、`firing_att`、`target_side`、`target_pos`、`target_type`、`truth_target_id`、`truth_target_platform`、`truth_target_type`、`truth_target_side`、`truth_target_pos`、`weapon_id`、`weapon_platform`、`weapon_type`、`weapon_side`、`target_distance`、`relative_ata`。其中 `target_side/pos/type` 只在对应航迹信息有效时提供；`relative_ata` 为目标视角到发射导弹的相对方位角，单位度；`target_distance` 单位米。
- `hits` / `missed`：`time`、`message_type`、`commander_name`、`target_platform_name`、`firing_platform`、`self_side`、`self_name`、`self_id`、`self_type`、`target_side`、`target_name`、`target_id`、`target_type`、`weapon_name`、`weapon_id`、`weapon_type`、`weapon_side`、`f_pole_distance`、`miss_distance`、`end_velocity`。发射平台已不存在时 `self_*` 可能缺失，`f_pole_distance` 也可能缺失；距离单位为米，速度单位为 m/s。

### 3.5 上传校验与真实对局

上传时系统构造一帧**假观测**调用 `reset` 和 `step`。假观测包含旧字段 `self.x/y/alt_m/speed_mps/heading_deg` 和目标 `id/aspect_deg/closure_mps/alt_diff_m`，但没有真实的 `raw`、`self.pos` 及目标 `name/info`。策略读取时应使用 `.get()` 并处理缺失；上传通过不等于真实整局通过。上述 `is_alive()` 示例可同时处理两种输入。


### 3.6 实际运行时完整观测样例

下面是使用赛事提供的 **v1.1.12** 镜像、当前 2v2 场景独立运行时，红方 `Player.step(observation)` 在仿真时间 137 秒收到的完整数据，包含 `red_1`、`red_2` 和它们各自的完整 `raw`。原样保留字段和数值，没有用省略号；这是单次测试的示例，真实对局的飞机、目标、导弹数量和事件会变化。原始观测通过 JSON 传输，布尔值使用 `true/false`，在 Python 中对应 `True/False`。为保持原始结构，两架飞机的 `raw` 会重复出现。

```json
{
  "red_1": {
    "obs": {
      "self": {
        "name": "red_1",
        "side": "red",
        "id": 3,
        "pos": {
          "altitude": 9000.485501515679,
          "latitude": 48.75693812219332,
          "longitude": 1.6178806728725532,
          "x": 1.6178806728725532,
          "y": 48.75693812219332,
          "z": 9000.485501515679
        },
        "att": {
          "heading": 81.98224753156933,
          "pitch": 2.262265147012057,
          "roll": -1.3171173399378353
        },
        "speed": 339.20157118052356,
        "current_fuel": 0.0,
        "is_alive": 1,
        "weapons": {
          "fox3": {
            "count": 4.0,
            "on": 1,
            "time_since_last_fired": 1.7976931348623157e+308,
            "type": "MEDIUM_RANGE_RADAR_MISSILE"
          }
        },
        "missiles_left": 4
      },
      "targets": [
        {
          "name": "blue_2",
          "target_id": 2,
          "range_m": 89381.31713022226,
          "info": {
            "alt": 9000.485501515679,
            "contact_type": "RED_FIGHTER_PM6",
            "heading": 81.98224753156933,
            "id": 3,
            "lat": 48.75693812219332,
            "lon": 1.6178806728725532,
            "model": "RED_FIGHTER_PM6",
            "name": "red_1",
            "pitch": 2.262265147012057,
            "roll": -1.3171173399378353,
            "sideName": "red",
            "speed": 339.20157118052356,
            "target_altitude": 8999.945012204349,
            "target_contact_type": "BLUE_FIGHTER_PM6",
            "target_heading": -75.70546951734714,
            "target_id": 2,
            "target_latitude": 48.78399248404065,
            "target_longitude": 2.8314525206605836,
            "target_model": "BLUE_FIGHTER_PM6",
            "target_name": "blue_2",
            "target_pitch": 2.282530728939804,
            "target_roll": -0.31716371878269217,
            "target_side_name": "blue",
            "target_speed": 339.21896317797626,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": -328.6981683444972,
              "vel_north": 83.82731587416713,
              "vel_up": -0.014827217858375263
            }
          }
        },
        {
          "name": "blue_1",
          "target_id": 1,
          "range_m": 110411.73997078839,
          "info": {
            "alt": 9000.485501515679,
            "contact_type": "RED_FIGHTER_PM6",
            "heading": 81.98224753156933,
            "id": 3,
            "lat": 48.75693812219332,
            "lon": 1.6178806728725532,
            "model": "RED_FIGHTER_PM6",
            "name": "red_1",
            "pitch": 2.262265147012057,
            "roll": -1.3171173399378353,
            "sideName": "red",
            "speed": 339.20157118052356,
            "target_altitude": 9000.48814615421,
            "target_contact_type": "BLUE_FIGHTER_PM6",
            "target_heading": -95.98572543886516,
            "target_id": 1,
            "target_latitude": 48.96061871004556,
            "target_longitude": 3.088449723449003,
            "target_model": "BLUE_FIGHTER_PM6",
            "target_name": "blue_1",
            "target_pitch": 2.2629809850743383,
            "target_roll": -1.982647481411574,
            "target_side_name": "blue",
            "target_speed": 339.17645404743774,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": -337.3740071542278,
              "vel_north": -34.920560657945735,
              "vel_up": 0.02683705374415979
            }
          }
        }
      ],
      "time": 137.0,
      "distances": {
        "blue_1": 110411.73997078839,
        "blue_2": 89381.31713022226,
        "blue_2_fox3_1": 89315.78849410266,
        "red_1": 0.0,
        "red_2": 27347.75354232766,
        "red_2_fox3_1": 27383.00232839573
      },
      "raw": {
        "angles": {
          "aa": {
            "blue_1": {
              "blue_2": 119.43422438048133,
              "blue_2_fox3_1": 119.55862121815555,
              "red_1": -4.39010442707254,
              "red_2": -14.95689190970512,
              "red_2_fox3_1": -14.96931043862095
            },
            "blue_2": {
              "blue_1": -40.09193731956843,
              "blue_2_fox3_1": 179.69759343232207,
              "red_1": 5.62983061360754,
              "red_2": 0.42076287552856106,
              "red_2_fox3_1": 0.42006420247394355
            },
            "blue_2_fox3_1": {
              "blue_1": -39.968039788424015,
              "blue_2": -0.3029070363078257,
              "red_1": 5.61820032255519,
              "red_2": 0.4205784371848178,
              "red_2_fox3_1": 0.41988009694591033
            },
            "red_1": {
              "blue_1": -5.314632181326509,
              "blue_2": -15.769740116378367,
              "blue_2_fox3_1": -15.780868813821664,
              "red_2": 121.01425512261349,
              "red_2_fox3_1": 121.134768177013
            },
            "red_2": {
              "blue_1": 4.5984970837499635,
              "blue_2": -0.4988850767077784,
              "blue_2_fox3_1": -0.4985690349800051,
              "red_1": -38.507016418221006,
              "red_2_fox3_1": 179.84822075635046
            },
            "red_2_fox3_1": {
              "blue_1": 4.587313896016354,
              "blue_2": -0.49834729943363615,
              "blue_2_fox3_1": -0.49803092493267054,
              "red_1": -38.38526579893479,
              "red_2": -0.15054282709690567
            }
          },
          "los": {
            "blue_1": {
              "blue_2": -40.09193731956843,
              "blue_2_fox3_1": -39.968039788424015,
              "red_1": -5.314632181326509,
              "red_2": 4.5984970837499635,
              "red_2_fox3_1": 4.587313896016354
            },
            "blue_2": {
              "blue_1": 119.43422438048133,
              "blue_2_fox3_1": -0.3029070363078257,
              "red_1": -15.769740116378367,
              "red_2": -0.4988850767077784,
              "red_2_fox3_1": -0.49834729943363615
            },
            "blue_2_fox3_1": {
              "blue_1": 119.55862121815555,
              "blue_2": 179.69759343232207,
              "red_1": -15.780868813821664,
              "red_2": -0.4985690349800051,
              "red_2_fox3_1": -0.49803092493267054
            },
            "red_1": {
              "blue_1": -4.39010442707254,
              "blue_2": 5.62983061360754,
              "blue_2_fox3_1": 5.61820032255519,
              "red_2": -38.507016418221006,
              "red_2_fox3_1": -38.38526579893479
            },
            "red_2": {
              "blue_1": -14.95689190970512,
              "blue_2": 0.42076287552856106,
              "blue_2_fox3_1": 0.4205784371848178,
              "red_1": 121.01425512261349,
              "red_2_fox3_1": -0.15054282709690567
            },
            "red_2_fox3_1": {
              "blue_1": -14.96931043862095,
              "blue_2": 0.42006420247394355,
              "blue_2_fox3_1": 0.41988009694591033,
              "red_1": 121.134768177013,
              "red_2": 179.84822075635046
            }
          }
        },
        "blue": {
          "blue_1": {
            "att": {
              "heading": -95.98572543886516,
              "pitch": 2.2629809850743383,
              "roll": -1.982647481411574
            },
            "climb": 0.004533480721794165,
            "current_fuel": 0.0,
            "from_airport": "",
            "groupID": "",
            "id": 1,
            "is_alive": 1,
            "mID": "",
            "my_airspace": "",
            "num": "",
            "pos": {
              "altitude": 9000.48814615421,
              "latitude": 48.96061871004556,
              "longitude": 3.088449723449003,
              "x": 3.088449723449003,
              "y": 48.96061871004556,
              "z": 9000.48814615421
            },
            "sensor": {
              "on": 1
            },
            "speed": 339.17645404743774,
            "state": "",
            "targets": {
              "red_1": {
                "alt": 9000.48814615421,
                "contact_type": "BLUE_FIGHTER_PM6",
                "heading": -95.98572543886516,
                "id": 1,
                "lat": 48.96061871004556,
                "lon": 3.088449723449003,
                "model": "BLUE_FIGHTER_PM6",
                "name": "blue_1",
                "pitch": 2.2629809850743383,
                "roll": -1.982647481411574,
                "sideName": "blue",
                "speed": 339.17645404743774,
                "target_altitude": 9000.485501515679,
                "target_contact_type": "RED_FIGHTER_PM6",
                "target_heading": 81.98224753156933,
                "target_id": 3,
                "target_latitude": 48.75693812219332,
                "target_longitude": 1.6178806728725532,
                "target_model": "RED_FIGHTER_PM6",
                "target_name": "red_1",
                "target_pitch": 2.262265147012057,
                "target_roll": -1.3171173399378353,
                "target_side_name": "red",
                "target_speed": 339.20157118052356,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": 335.9271819540237,
                  "vel_north": 47.01737461655459,
                  "vel_up": 0.028283045016145536
                }
              },
              "red_2": {
                "alt": 9000.48814615421,
                "contact_type": "BLUE_FIGHTER_PM6",
                "heading": -95.98572543886516,
                "id": 1,
                "lat": 48.96061871004556,
                "lon": 3.088449723449003,
                "model": "BLUE_FIGHTER_PM6",
                "name": "blue_1",
                "pitch": 2.2629809850743383,
                "roll": -1.982647481411574,
                "sideName": "blue",
                "speed": 339.17645404743774,
                "target_altitude": 8999.944673644379,
                "target_contact_type": "RED_FIGHTER_PM6",
                "target_heading": 102.65407420729925,
                "target_id": 4,
                "target_latitude": 48.93485780162832,
                "target_longitude": 1.8743383656486248,
                "target_model": "RED_FIGHTER_PM6",
                "target_name": "red_2",
                "target_pitch": 2.2842482312589296,
                "target_roll": 0.2944584439357703,
                "target_side_name": "red",
                "target_speed": 339.16906426161876,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": 330.94592691226467,
                  "vel_north": -74.23238776319262,
                  "vel_up": -0.014807398419250717
                }
              }
            },
            "vel": {
              "vel_east": -337.3740071542278,
              "vel_north": -34.920560657945735,
              "vel_up": 0.02683705374415979
            },
            "weapons": {
              "fox3": {
                "count": 4.0,
                "on": 1,
                "time_since_last_fired": 1.7976931348623157e+308,
                "type": "MEDIUM_RANGE_RADAR_MISSILE"
              }
            }
          },
          "blue_2": {
            "att": {
              "heading": -75.70546951734714,
              "pitch": 2.282530728939804,
              "roll": -0.31716371878269217
            },
            "climb": -0.0025043912566606657,
            "current_fuel": 0.0,
            "from_airport": "",
            "groupID": "",
            "id": 2,
            "is_alive": 1,
            "mID": "",
            "my_airspace": "",
            "num": "",
            "pos": {
              "altitude": 8999.945012204349,
              "latitude": 48.78399248404065,
              "longitude": 2.8314525206605836,
              "x": 2.8314525206605836,
              "y": 48.78399248404065,
              "z": 8999.945012204349
            },
            "sensor": {
              "on": 1
            },
            "speed": 339.21896317797626,
            "state": "",
            "targets": {
              "red_1": {
                "alt": 8999.945012204349,
                "contact_type": "BLUE_FIGHTER_PM6",
                "heading": -75.70546951734714,
                "id": 2,
                "lat": 48.78399248404065,
                "lon": 2.8314525206605836,
                "model": "BLUE_FIGHTER_PM6",
                "name": "blue_2",
                "pitch": 2.282530728939804,
                "roll": -0.31716371878269217,
                "sideName": "blue",
                "speed": 339.21896317797626,
                "target_altitude": 9000.485501515679,
                "target_contact_type": "RED_FIGHTER_PM6",
                "target_heading": 81.98224753156933,
                "target_id": 3,
                "target_latitude": 48.75693812219332,
                "target_longitude": 1.6178806728725532,
                "target_model": "RED_FIGHTER_PM6",
                "target_name": "red_1",
                "target_pitch": 2.262265147012057,
                "target_roll": -1.3171173399378353,
                "target_side_name": "red",
                "target_speed": 339.20157118052356,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": 335.9271819540237,
                  "vel_north": 47.01737461655459,
                  "vel_up": 0.028283045016145536
                }
              },
              "red_2": {
                "alt": 8999.945012204349,
                "contact_type": "BLUE_FIGHTER_PM6",
                "heading": -75.70546951734714,
                "id": 2,
                "lat": 48.78399248404065,
                "lon": 2.8314525206605836,
                "model": "BLUE_FIGHTER_PM6",
                "name": "blue_2",
                "pitch": 2.282530728939804,
                "roll": -0.31716371878269217,
                "sideName": "blue",
                "speed": 339.21896317797626,
                "target_altitude": 8999.944673644379,
                "target_contact_type": "RED_FIGHTER_PM6",
                "target_heading": 102.65407420729925,
                "target_id": 4,
                "target_latitude": 48.93485780162832,
                "target_longitude": 1.8743383656486248,
                "target_model": "RED_FIGHTER_PM6",
                "target_name": "red_2",
                "target_pitch": 2.2842482312589296,
                "target_roll": 0.2944584439357703,
                "target_side_name": "red",
                "target_speed": 339.16906426161876,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": 330.94592691226467,
                  "vel_north": -74.23238776319262,
                  "vel_up": -0.014807398419250717
                }
              }
            },
            "vel": {
              "vel_east": -328.6981683444972,
              "vel_north": 83.82731587416713,
              "vel_up": -0.014827217858375263
            },
            "weapons": {
              "fox3": {
                "count": 3.0,
                "on": 1,
                "time_since_last_fired": 1.0,
                "type": "MEDIUM_RANGE_RADAR_MISSILE"
              }
            }
          },
          "blue_2_fox3_1": {
            "active_track_count": 0,
            "att": {
              "heading": -75.70664425721286,
              "pitch": -0.3256486290788168,
              "roll": -0.0
            },
            "commander_name": "blue_2",
            "current_fuel": 0.0,
            "entity_type": "missile",
            "firing_platform": "blue_2",
            "from_airport": "",
            "groupID": "",
            "id": 6,
            "is_alive": 1,
            "mID": "",
            "my_airspace": "",
            "num": "",
            "pos": {
              "altitude": 8998.226268658414,
              "latitude": 48.78414007682546,
              "longitude": 2.830556145536388,
              "x": 2.830556145536388,
              "y": 48.78414007682546,
              "z": 8998.226268658414
            },
            "sensor": {
              "on": 0
            },
            "speed": 473.22677719128035,
            "state": "",
            "target_platform_name": "red_2",
            "targets": {
              "red_2": {
                "alt": 8998.226268658414,
                "contact_type": "MEDIUM_RANGE_RADAR_MISSILE",
                "heading": -75.70664425721286,
                "id": 6,
                "lat": 48.78414007682546,
                "lon": 2.830556145536388,
                "model": "MEDIUM_RANGE_RADAR_MISSILE",
                "name": "blue_2_fox3_1",
                "pitch": -0.3256486290788168,
                "roll": -0.0,
                "sideName": "blue",
                "speed": 473.22677719128035,
                "target_altitude": 8999.944673644379,
                "target_contact_type": "RED_FIGHTER_PM6",
                "target_heading": 102.65407420729925,
                "target_id": 4,
                "target_latitude": 48.93485780162832,
                "target_longitude": 1.8743383656486248,
                "target_model": "RED_FIGHTER_PM6",
                "target_name": "red_2",
                "target_pitch": 2.2842482312589296,
                "target_roll": 0.2944584439357703,
                "target_side_name": "red",
                "target_speed": 339.16906426161876,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": 330.94592691226467,
                  "vel_north": -74.23238776319262,
                  "vel_up": -0.014807398419250717
                }
              }
            },
            "time_since_creation": 1.0,
            "vel": {
              "vel_east": -458.5703363131266,
              "vel_north": 116.83148188674718,
              "vel_up": -2.6896365290378412
            },
            "weapons": {}
          }
        },
        "blueFOV": {
          "blue_1": {
            "alt": 9000.48814615421,
            "contact_type": "BLUE_FIGHTER_PM6",
            "heading": -95.98572543886516,
            "id": 1,
            "lat": 48.96061871004556,
            "lon": 3.088449723449003,
            "model": "BLUE_FIGHTER_PM6",
            "name": "blue_1",
            "pitch": 2.2629809850743383,
            "roll": -1.982647481411574,
            "sideName": "blue",
            "speed": 339.17645404743774,
            "target_altitude": 9000.485501515679,
            "target_contact_type": "RED_FIGHTER_PM6",
            "target_heading": 81.98224753156933,
            "target_id": 3,
            "target_latitude": 48.75693812219332,
            "target_longitude": 1.6178806728725532,
            "target_model": "RED_FIGHTER_PM6",
            "target_name": "red_1",
            "target_pitch": 2.262265147012057,
            "target_roll": -1.3171173399378353,
            "target_side_name": "red",
            "target_speed": 339.20157118052356,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": 335.9271819540237,
              "vel_north": 47.01737461655459,
              "vel_up": 0.028283045016145536
            }
          },
          "blue_2": {
            "alt": 8999.945012204349,
            "contact_type": "BLUE_FIGHTER_PM6",
            "heading": -75.70546951734714,
            "id": 2,
            "lat": 48.78399248404065,
            "lon": 2.8314525206605836,
            "model": "BLUE_FIGHTER_PM6",
            "name": "blue_2",
            "pitch": 2.282530728939804,
            "roll": -0.31716371878269217,
            "sideName": "blue",
            "speed": 339.21896317797626,
            "target_altitude": 8999.944673644379,
            "target_contact_type": "RED_FIGHTER_PM6",
            "target_heading": 102.65407420729925,
            "target_id": 4,
            "target_latitude": 48.93485780162832,
            "target_longitude": 1.8743383656486248,
            "target_model": "RED_FIGHTER_PM6",
            "target_name": "red_2",
            "target_pitch": 2.2842482312589296,
            "target_roll": 0.2944584439357703,
            "target_side_name": "red",
            "target_speed": 339.16906426161876,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": 330.94592691226467,
              "vel_north": -74.23238776319262,
              "vel_up": -0.014807398419250717
            }
          },
          "blue_2_fox3_1": {
            "alt": 8998.226268658414,
            "contact_type": "MEDIUM_RANGE_RADAR_MISSILE",
            "heading": -75.70664425721286,
            "id": 6,
            "lat": 48.78414007682546,
            "lon": 2.830556145536388,
            "model": "MEDIUM_RANGE_RADAR_MISSILE",
            "name": "blue_2_fox3_1",
            "pitch": -0.3256486290788168,
            "roll": -0.0,
            "sideName": "blue",
            "speed": 473.22677719128035,
            "target_altitude": 8999.944673644379,
            "target_contact_type": "RED_FIGHTER_PM6",
            "target_heading": 102.65407420729925,
            "target_id": 4,
            "target_latitude": 48.93485780162832,
            "target_longitude": 1.8743383656486248,
            "target_model": "RED_FIGHTER_PM6",
            "target_name": "red_2",
            "target_pitch": 2.2842482312589296,
            "target_roll": 0.2944584439357703,
            "target_side_name": "red",
            "target_speed": 339.16906426161876,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": 330.94592691226467,
              "vel_north": -74.23238776319262,
              "vel_up": -0.014807398419250717
            }
          }
        },
        "distances": {
          "blue_1": {
            "blue_1": 0.0,
            "blue_2": 27264.210208086974,
            "blue_2_fox3_1": 27297.990941980497,
            "red_1": 110411.73997078839,
            "red_2": 89101.39599231094,
            "red_2_fox3_1": 89035.64425461124
          },
          "blue_2": {
            "blue_1": 27264.210208086974,
            "blue_2": 0.0,
            "blue_2_fox3_1": 68.00378815353608,
            "red_1": 89381.31713022226,
            "red_2": 72307.56280351162,
            "red_2_fox3_1": 72239.55652785614
          },
          "blue_2_fox3_1": {
            "blue_1": 27297.990941980497,
            "blue_2": 68.00378815353608,
            "blue_2_fox3_1": 0.0,
            "red_1": 89315.78849410266,
            "red_2": 72239.57252968622,
            "red_2_fox3_1": 72171.56622716376
          },
          "red_1": {
            "blue_1": 110411.73997078839,
            "blue_2": 89381.31713022226,
            "blue_2_fox3_1": 89315.78849410266,
            "red_1": 0.0,
            "red_2": 27347.75354232766,
            "red_2_fox3_1": 27383.00232839573
          },
          "red_2": {
            "blue_1": 89101.39599231094,
            "blue_2": 72307.56280351162,
            "blue_2_fox3_1": 72239.57252968622,
            "red_1": 27347.75354232766,
            "red_2": 0.0,
            "red_2_fox3_1": 68.02278937154726
          },
          "red_2_fox3_1": {
            "blue_1": 89035.64425461124,
            "blue_2": 72239.55652785614,
            "blue_2_fox3_1": 72171.56622716376,
            "red_1": 27383.00232839573,
            "red_2": 68.02278937154726,
            "red_2_fox3_1": 0.0
          }
        },
        "fires": {
          "blue_2_fox3_1": {
            "commander_name": "blue_2",
            "firing_att": {
              "heading": -75.6981060901221,
              "pitch": 2.2823365974754664,
              "roll": -0.31722784288743683
            },
            "firing_id": 2,
            "firing_platform": "blue_2",
            "firing_pos": {
              "altitude": 8999.961466735229,
              "latitude": 48.783239551964826,
              "longitude": 2.835918956009881,
              "x": 2.835918956009881,
              "y": 48.783239551964826,
              "z": 8999.961466735229
            },
            "firing_side": "blue",
            "firing_type": "BLUE_FIGHTER_PM6",
            "message_type": "fire",
            "relative_ata": 0.4377726704535276,
            "target_distance": 72985.91673322162,
            "target_pos": {
              "altitude": 8999.960747247562,
              "latitude": 48.935524214385744,
              "longitude": 1.8698276622025394,
              "x": 1.8698276622025394,
              "y": 48.935524214385744,
              "z": 8999.960747247562
            },
            "target_side": "red",
            "time": 136.0,
            "truth_target_id": 4,
            "truth_target_platform": "red_2",
            "truth_target_pos": {
              "altitude": 8999.961114066653,
              "latitude": 48.93552419238537,
              "longitude": 1.869827654889135,
              "x": 1.869827654889135,
              "y": 48.93552419238537,
              "z": 8999.961114066653
            },
            "truth_target_side": "red",
            "truth_target_type": "RED_FIGHTER_PM6",
            "weapon_id": 6,
            "weapon_platform": "blue_2_fox3_1",
            "weapon_side": "blue",
            "weapon_type": "MEDIUM_RANGE_RADAR_MISSILE"
          },
          "red_2_fox3_1": {
            "commander_name": "red_2",
            "firing_att": {
              "heading": 102.64737698657433,
              "pitch": 2.2840545599113007,
              "roll": 0.2946184524817635
            },
            "firing_id": 4,
            "firing_platform": "red_2",
            "firing_pos": {
              "altitude": 8999.961114066653,
              "latitude": 48.93552419238537,
              "longitude": 1.869827654889135,
              "x": 1.869827654889135,
              "y": 48.93552419238537,
              "z": 8999.961114066653
            },
            "firing_side": "red",
            "firing_type": "RED_FIGHTER_PM6",
            "message_type": "fire",
            "relative_ata": -0.5170832032045937,
            "target_distance": 72985.91674001739,
            "target_pos": {
              "altitude": 8999.961101725698,
              "latitude": 48.78323957833747,
              "longitude": 2.8359189663429247,
              "x": 2.8359189663429247,
              "y": 48.78323957833747,
              "z": 8999.961101725698
            },
            "target_side": "blue",
            "time": 136.0,
            "truth_target_id": 2,
            "truth_target_platform": "blue_2",
            "truth_target_pos": {
              "altitude": 8999.961466735229,
              "latitude": 48.783239551964826,
              "longitude": 2.835918956009881,
              "x": 2.835918956009881,
              "y": 48.783239551964826,
              "z": 8999.961466735229
            },
            "truth_target_side": "blue",
            "truth_target_type": "BLUE_FIGHTER_PM6",
            "weapon_id": 5,
            "weapon_platform": "red_2_fox3_1",
            "weapon_side": "red",
            "weapon_type": "MEDIUM_RANGE_RADAR_MISSILE"
          }
        },
        "hits": null,
        "message_type": "situation",
        "missed": null,
        "red": {
          "red_1": {
            "att": {
              "heading": 81.98224753156933,
              "pitch": 2.262265147012057,
              "roll": -1.3171173399378353
            },
            "climb": 0.0047773927091244485,
            "current_fuel": 0.0,
            "from_airport": "",
            "groupID": "",
            "id": 3,
            "is_alive": 1,
            "mID": "",
            "my_airspace": "",
            "num": "",
            "pos": {
              "altitude": 9000.485501515679,
              "latitude": 48.75693812219332,
              "longitude": 1.6178806728725532,
              "x": 1.6178806728725532,
              "y": 48.75693812219332,
              "z": 9000.485501515679
            },
            "sensor": {
              "on": 1
            },
            "speed": 339.20157118052356,
            "state": "",
            "targets": {
              "blue_1": {
                "alt": 9000.485501515679,
                "contact_type": "RED_FIGHTER_PM6",
                "heading": 81.98224753156933,
                "id": 3,
                "lat": 48.75693812219332,
                "lon": 1.6178806728725532,
                "model": "RED_FIGHTER_PM6",
                "name": "red_1",
                "pitch": 2.262265147012057,
                "roll": -1.3171173399378353,
                "sideName": "red",
                "speed": 339.20157118052356,
                "target_altitude": 9000.48814615421,
                "target_contact_type": "BLUE_FIGHTER_PM6",
                "target_heading": -95.98572543886516,
                "target_id": 1,
                "target_latitude": 48.96061871004556,
                "target_longitude": 3.088449723449003,
                "target_model": "BLUE_FIGHTER_PM6",
                "target_name": "blue_1",
                "target_pitch": 2.2629809850743383,
                "target_roll": -1.982647481411574,
                "target_side_name": "blue",
                "target_speed": 339.17645404743774,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": -337.3740071542278,
                  "vel_north": -34.920560657945735,
                  "vel_up": 0.02683705374415979
                }
              },
              "blue_2": {
                "alt": 9000.485501515679,
                "contact_type": "RED_FIGHTER_PM6",
                "heading": 81.98224753156933,
                "id": 3,
                "lat": 48.75693812219332,
                "lon": 1.6178806728725532,
                "model": "RED_FIGHTER_PM6",
                "name": "red_1",
                "pitch": 2.262265147012057,
                "roll": -1.3171173399378353,
                "sideName": "red",
                "speed": 339.20157118052356,
                "target_altitude": 8999.945012204349,
                "target_contact_type": "BLUE_FIGHTER_PM6",
                "target_heading": -75.70546951734714,
                "target_id": 2,
                "target_latitude": 48.78399248404065,
                "target_longitude": 2.8314525206605836,
                "target_model": "BLUE_FIGHTER_PM6",
                "target_name": "blue_2",
                "target_pitch": 2.282530728939804,
                "target_roll": -0.31716371878269217,
                "target_side_name": "blue",
                "target_speed": 339.21896317797626,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": -328.6981683444972,
                  "vel_north": 83.82731587416713,
                  "vel_up": -0.014827217858375263
                }
              }
            },
            "vel": {
              "vel_east": 335.9271819540237,
              "vel_north": 47.01737461655459,
              "vel_up": 0.028283045016145536
            },
            "weapons": {
              "fox3": {
                "count": 4.0,
                "on": 1,
                "time_since_last_fired": 1.7976931348623157e+308,
                "type": "MEDIUM_RANGE_RADAR_MISSILE"
              }
            }
          },
          "red_2": {
            "att": {
              "heading": 102.65407420729925,
              "pitch": 2.2842482312589296,
              "roll": 0.2944584439357703
            },
            "climb": -0.0025014116104847546,
            "current_fuel": 0.0,
            "from_airport": "",
            "groupID": "",
            "id": 4,
            "is_alive": 1,
            "mID": "",
            "my_airspace": "",
            "num": "",
            "pos": {
              "altitude": 8999.944673644379,
              "latitude": 48.93485780162832,
              "longitude": 1.8743383656486248,
              "x": 1.8743383656486248,
              "y": 48.93485780162832,
              "z": 8999.944673644379
            },
            "sensor": {
              "on": 1
            },
            "speed": 339.16906426161876,
            "state": "",
            "targets": {
              "blue_1": {
                "alt": 8999.944673644379,
                "contact_type": "RED_FIGHTER_PM6",
                "heading": 102.65407420729925,
                "id": 4,
                "lat": 48.93485780162832,
                "lon": 1.8743383656486248,
                "model": "RED_FIGHTER_PM6",
                "name": "red_2",
                "pitch": 2.2842482312589296,
                "roll": 0.2944584439357703,
                "sideName": "red",
                "speed": 339.16906426161876,
                "target_altitude": 9000.48814615421,
                "target_contact_type": "BLUE_FIGHTER_PM6",
                "target_heading": -95.98572543886516,
                "target_id": 1,
                "target_latitude": 48.96061871004556,
                "target_longitude": 3.088449723449003,
                "target_model": "BLUE_FIGHTER_PM6",
                "target_name": "blue_1",
                "target_pitch": 2.2629809850743383,
                "target_roll": -1.982647481411574,
                "target_side_name": "blue",
                "target_speed": 339.17645404743774,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": -337.3740071542278,
                  "vel_north": -34.920560657945735,
                  "vel_up": 0.02683705374415979
                }
              },
              "blue_2": {
                "alt": 8999.944673644379,
                "contact_type": "RED_FIGHTER_PM6",
                "heading": 102.65407420729925,
                "id": 4,
                "lat": 48.93485780162832,
                "lon": 1.8743383656486248,
                "model": "RED_FIGHTER_PM6",
                "name": "red_2",
                "pitch": 2.2842482312589296,
                "roll": 0.2944584439357703,
                "sideName": "red",
                "speed": 339.16906426161876,
                "target_altitude": 8999.945012204349,
                "target_contact_type": "BLUE_FIGHTER_PM6",
                "target_heading": -75.70546951734714,
                "target_id": 2,
                "target_latitude": 48.78399248404065,
                "target_longitude": 2.8314525206605836,
                "target_model": "BLUE_FIGHTER_PM6",
                "target_name": "blue_2",
                "target_pitch": 2.282530728939804,
                "target_roll": -0.31716371878269217,
                "target_side_name": "blue",
                "target_speed": 339.21896317797626,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": -328.6981683444972,
                  "vel_north": 83.82731587416713,
                  "vel_up": -0.014827217858375263
                }
              }
            },
            "vel": {
              "vel_east": 330.94592691226467,
              "vel_north": -74.23238776319262,
              "vel_up": -0.014807398419250717
            },
            "weapons": {
              "fox3": {
                "count": 3.0,
                "on": 1,
                "time_since_last_fired": 1.0,
                "type": "MEDIUM_RANGE_RADAR_MISSILE"
              }
            }
          },
          "red_2_fox3_1": {
            "active_track_count": 0,
            "att": {
              "heading": 102.65599284498998,
              "pitch": -0.3259115462846491,
              "roll": 0.0
            },
            "commander_name": "red_2",
            "current_fuel": 0.0,
            "entity_type": "missile",
            "firing_platform": "red_2",
            "from_airport": "",
            "groupID": "",
            "id": 5,
            "is_alive": 1,
            "mID": "",
            "my_airspace": "",
            "num": "",
            "pos": {
              "altitude": 8998.224935381673,
              "latitude": 48.934725600886395,
              "longitude": 1.8752432007675062,
              "x": 1.8752432007675062,
              "y": 48.934725600886395,
              "z": 8998.224935381673
            },
            "sensor": {
              "on": 0
            },
            "speed": 473.17773029277475,
            "state": "",
            "target_platform_name": "blue_2",
            "targets": {
              "blue_2": {
                "alt": 8998.224935381673,
                "contact_type": "MEDIUM_RANGE_RADAR_MISSILE",
                "heading": 102.65599284498998,
                "id": 5,
                "lat": 48.934725600886395,
                "lon": 1.8752432007675062,
                "model": "MEDIUM_RANGE_RADAR_MISSILE",
                "name": "red_2_fox3_1",
                "pitch": -0.3259115462846491,
                "roll": 0.0,
                "sideName": "red",
                "speed": 473.17773029277475,
                "target_altitude": 8999.945012204349,
                "target_contact_type": "BLUE_FIGHTER_PM6",
                "target_heading": -75.70546951734714,
                "target_id": 2,
                "target_latitude": 48.78399248404065,
                "target_longitude": 2.8314525206605836,
                "target_model": "BLUE_FIGHTER_PM6",
                "target_name": "blue_2",
                "target_pitch": 2.282530728939804,
                "target_roll": -0.31716371878269217,
                "target_side_name": "blue",
                "target_speed": 339.21896317797626,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": -328.6981683444972,
                  "vel_north": 83.82731587416713,
                  "vel_up": -0.014827217858375263
                }
              }
            },
            "time_since_creation": 1.0,
            "vel": {
              "vel_east": 461.6735155933008,
              "vel_north": -103.67007821063679,
              "vel_up": -2.691529034687427
            },
            "weapons": {}
          }
        },
        "redFOV": {
          "red_1": {
            "alt": 9000.485501515679,
            "contact_type": "RED_FIGHTER_PM6",
            "heading": 81.98224753156933,
            "id": 3,
            "lat": 48.75693812219332,
            "lon": 1.6178806728725532,
            "model": "RED_FIGHTER_PM6",
            "name": "red_1",
            "pitch": 2.262265147012057,
            "roll": -1.3171173399378353,
            "sideName": "red",
            "speed": 339.20157118052356,
            "target_altitude": 8999.945012204349,
            "target_contact_type": "BLUE_FIGHTER_PM6",
            "target_heading": -75.70546951734714,
            "target_id": 2,
            "target_latitude": 48.78399248404065,
            "target_longitude": 2.8314525206605836,
            "target_model": "BLUE_FIGHTER_PM6",
            "target_name": "blue_2",
            "target_pitch": 2.282530728939804,
            "target_roll": -0.31716371878269217,
            "target_side_name": "blue",
            "target_speed": 339.21896317797626,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": -328.6981683444972,
              "vel_north": 83.82731587416713,
              "vel_up": -0.014827217858375263
            }
          },
          "red_2": {
            "alt": 8999.944673644379,
            "contact_type": "RED_FIGHTER_PM6",
            "heading": 102.65407420729925,
            "id": 4,
            "lat": 48.93485780162832,
            "lon": 1.8743383656486248,
            "model": "RED_FIGHTER_PM6",
            "name": "red_2",
            "pitch": 2.2842482312589296,
            "roll": 0.2944584439357703,
            "sideName": "red",
            "speed": 339.16906426161876,
            "target_altitude": 8999.945012204349,
            "target_contact_type": "BLUE_FIGHTER_PM6",
            "target_heading": -75.70546951734714,
            "target_id": 2,
            "target_latitude": 48.78399248404065,
            "target_longitude": 2.8314525206605836,
            "target_model": "BLUE_FIGHTER_PM6",
            "target_name": "blue_2",
            "target_pitch": 2.282530728939804,
            "target_roll": -0.31716371878269217,
            "target_side_name": "blue",
            "target_speed": 339.21896317797626,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": -328.6981683444972,
              "vel_north": 83.82731587416713,
              "vel_up": -0.014827217858375263
            }
          },
          "red_2_fox3_1": {
            "alt": 8998.224935381673,
            "contact_type": "MEDIUM_RANGE_RADAR_MISSILE",
            "heading": 102.65599284498998,
            "id": 5,
            "lat": 48.934725600886395,
            "lon": 1.8752432007675062,
            "model": "MEDIUM_RANGE_RADAR_MISSILE",
            "name": "red_2_fox3_1",
            "pitch": -0.3259115462846491,
            "roll": 0.0,
            "sideName": "red",
            "speed": 473.17773029277475,
            "target_altitude": 8999.945012204349,
            "target_contact_type": "BLUE_FIGHTER_PM6",
            "target_heading": -75.70546951734714,
            "target_id": 2,
            "target_latitude": 48.78399248404065,
            "target_longitude": 2.8314525206605836,
            "target_model": "BLUE_FIGHTER_PM6",
            "target_name": "blue_2",
            "target_pitch": 2.282530728939804,
            "target_roll": -0.31716371878269217,
            "target_side_name": "blue",
            "target_speed": 339.21896317797626,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": -328.6981683444972,
              "vel_north": 83.82731587416713,
              "vel_up": -0.014827217858375263
            }
          }
        },
        "targets": {
          "red_2": {
            "alt": 8998.226268658414,
            "contact_type": "MEDIUM_RANGE_RADAR_MISSILE",
            "heading": -75.70664425721286,
            "id": 6,
            "lat": 48.78414007682546,
            "lon": 2.830556145536388,
            "model": "MEDIUM_RANGE_RADAR_MISSILE",
            "name": "blue_2_fox3_1",
            "pitch": -0.3256486290788168,
            "roll": -0.0,
            "sideName": "blue",
            "speed": 473.22677719128035,
            "target_altitude": 8999.944673644379,
            "target_contact_type": "RED_FIGHTER_PM6",
            "target_heading": 102.65407420729925,
            "target_id": 4,
            "target_latitude": 48.93485780162832,
            "target_longitude": 1.8743383656486248,
            "target_model": "RED_FIGHTER_PM6",
            "target_name": "red_2",
            "target_pitch": 2.2842482312589296,
            "target_roll": 0.2944584439357703,
            "target_side_name": "red",
            "target_speed": 339.16906426161876,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": 330.94592691226467,
              "vel_north": -74.23238776319262,
              "vel_up": -0.014807398419250717
            }
          }
        },
        "time": 137.0
      }
    },
    "self": {
      "name": "red_1",
      "side": "red",
      "id": 3,
      "pos": {
        "altitude": 9000.485501515679,
        "latitude": 48.75693812219332,
        "longitude": 1.6178806728725532,
        "x": 1.6178806728725532,
        "y": 48.75693812219332,
        "z": 9000.485501515679
      },
      "att": {
        "heading": 81.98224753156933,
        "pitch": 2.262265147012057,
        "roll": -1.3171173399378353
      },
      "speed": 339.20157118052356,
      "current_fuel": 0.0,
      "is_alive": 1,
      "weapons": {
        "fox3": {
          "count": 4.0,
          "on": 1,
          "time_since_last_fired": 1.7976931348623157e+308,
          "type": "MEDIUM_RANGE_RADAR_MISSILE"
        }
      },
      "missiles_left": 4
    },
    "targets": [
      {
        "name": "blue_2",
        "target_id": 2,
        "range_m": 89381.31713022226,
        "info": {
          "alt": 9000.485501515679,
          "contact_type": "RED_FIGHTER_PM6",
          "heading": 81.98224753156933,
          "id": 3,
          "lat": 48.75693812219332,
          "lon": 1.6178806728725532,
          "model": "RED_FIGHTER_PM6",
          "name": "red_1",
          "pitch": 2.262265147012057,
          "roll": -1.3171173399378353,
          "sideName": "red",
          "speed": 339.20157118052356,
          "target_altitude": 8999.945012204349,
          "target_contact_type": "BLUE_FIGHTER_PM6",
          "target_heading": -75.70546951734714,
          "target_id": 2,
          "target_latitude": 48.78399248404065,
          "target_longitude": 2.8314525206605836,
          "target_model": "BLUE_FIGHTER_PM6",
          "target_name": "blue_2",
          "target_pitch": 2.282530728939804,
          "target_roll": -0.31716371878269217,
          "target_side_name": "blue",
          "target_speed": 339.21896317797626,
          "target_vel": {
            "target_vel_east": 0.014807398419250717,
            "target_vel_north": -74.23238776319262,
            "target_vel_up": -330.94592691226467,
            "vel_east": -328.6981683444972,
            "vel_north": 83.82731587416713,
            "vel_up": -0.014827217858375263
          }
        }
      },
      {
        "name": "blue_1",
        "target_id": 1,
        "range_m": 110411.73997078839,
        "info": {
          "alt": 9000.485501515679,
          "contact_type": "RED_FIGHTER_PM6",
          "heading": 81.98224753156933,
          "id": 3,
          "lat": 48.75693812219332,
          "lon": 1.6178806728725532,
          "model": "RED_FIGHTER_PM6",
          "name": "red_1",
          "pitch": 2.262265147012057,
          "roll": -1.3171173399378353,
          "sideName": "red",
          "speed": 339.20157118052356,
          "target_altitude": 9000.48814615421,
          "target_contact_type": "BLUE_FIGHTER_PM6",
          "target_heading": -95.98572543886516,
          "target_id": 1,
          "target_latitude": 48.96061871004556,
          "target_longitude": 3.088449723449003,
          "target_model": "BLUE_FIGHTER_PM6",
          "target_name": "blue_1",
          "target_pitch": 2.2629809850743383,
          "target_roll": -1.982647481411574,
          "target_side_name": "blue",
          "target_speed": 339.17645404743774,
          "target_vel": {
            "target_vel_east": 0.014807398419250717,
            "target_vel_north": -74.23238776319262,
            "target_vel_up": -330.94592691226467,
            "vel_east": -337.3740071542278,
            "vel_north": -34.920560657945735,
            "vel_up": 0.02683705374415979
          }
        }
      }
    ],
    "agent_flag": "red",
    "agent_done": false
  },
  "red_2": {
    "obs": {
      "self": {
        "name": "red_2",
        "side": "red",
        "id": 4,
        "pos": {
          "altitude": 8999.944673644379,
          "latitude": 48.93485780162832,
          "longitude": 1.8743383656486248,
          "x": 1.8743383656486248,
          "y": 48.93485780162832,
          "z": 8999.944673644379
        },
        "att": {
          "heading": 102.65407420729925,
          "pitch": 2.2842482312589296,
          "roll": 0.2944584439357703
        },
        "speed": 339.16906426161876,
        "current_fuel": 0.0,
        "is_alive": 1,
        "weapons": {
          "fox3": {
            "count": 3.0,
            "on": 1,
            "time_since_last_fired": 1.0,
            "type": "MEDIUM_RANGE_RADAR_MISSILE"
          }
        },
        "missiles_left": 3
      },
      "targets": [
        {
          "name": "blue_2",
          "target_id": 2,
          "range_m": 72307.56280351162,
          "info": {
            "alt": 8999.944673644379,
            "contact_type": "RED_FIGHTER_PM6",
            "heading": 102.65407420729925,
            "id": 4,
            "lat": 48.93485780162832,
            "lon": 1.8743383656486248,
            "model": "RED_FIGHTER_PM6",
            "name": "red_2",
            "pitch": 2.2842482312589296,
            "roll": 0.2944584439357703,
            "sideName": "red",
            "speed": 339.16906426161876,
            "target_altitude": 8999.945012204349,
            "target_contact_type": "BLUE_FIGHTER_PM6",
            "target_heading": -75.70546951734714,
            "target_id": 2,
            "target_latitude": 48.78399248404065,
            "target_longitude": 2.8314525206605836,
            "target_model": "BLUE_FIGHTER_PM6",
            "target_name": "blue_2",
            "target_pitch": 2.282530728939804,
            "target_roll": -0.31716371878269217,
            "target_side_name": "blue",
            "target_speed": 339.21896317797626,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": -328.6981683444972,
              "vel_north": 83.82731587416713,
              "vel_up": -0.014827217858375263
            }
          }
        },
        {
          "name": "blue_1",
          "target_id": 1,
          "range_m": 89101.39599231094,
          "info": {
            "alt": 8999.944673644379,
            "contact_type": "RED_FIGHTER_PM6",
            "heading": 102.65407420729925,
            "id": 4,
            "lat": 48.93485780162832,
            "lon": 1.8743383656486248,
            "model": "RED_FIGHTER_PM6",
            "name": "red_2",
            "pitch": 2.2842482312589296,
            "roll": 0.2944584439357703,
            "sideName": "red",
            "speed": 339.16906426161876,
            "target_altitude": 9000.48814615421,
            "target_contact_type": "BLUE_FIGHTER_PM6",
            "target_heading": -95.98572543886516,
            "target_id": 1,
            "target_latitude": 48.96061871004556,
            "target_longitude": 3.088449723449003,
            "target_model": "BLUE_FIGHTER_PM6",
            "target_name": "blue_1",
            "target_pitch": 2.2629809850743383,
            "target_roll": -1.982647481411574,
            "target_side_name": "blue",
            "target_speed": 339.17645404743774,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": -337.3740071542278,
              "vel_north": -34.920560657945735,
              "vel_up": 0.02683705374415979
            }
          }
        }
      ],
      "time": 137.0,
      "distances": {
        "blue_1": 89101.39599231094,
        "blue_2": 72307.56280351162,
        "blue_2_fox3_1": 72239.57252968622,
        "red_1": 27347.75354232766,
        "red_2": 0.0,
        "red_2_fox3_1": 68.02278937154726
      },
      "raw": {
        "angles": {
          "aa": {
            "blue_1": {
              "blue_2": 119.43422438048133,
              "blue_2_fox3_1": 119.55862121815555,
              "red_1": -4.39010442707254,
              "red_2": -14.95689190970512,
              "red_2_fox3_1": -14.96931043862095
            },
            "blue_2": {
              "blue_1": -40.09193731956843,
              "blue_2_fox3_1": 179.69759343232207,
              "red_1": 5.62983061360754,
              "red_2": 0.42076287552856106,
              "red_2_fox3_1": 0.42006420247394355
            },
            "blue_2_fox3_1": {
              "blue_1": -39.968039788424015,
              "blue_2": -0.3029070363078257,
              "red_1": 5.61820032255519,
              "red_2": 0.4205784371848178,
              "red_2_fox3_1": 0.41988009694591033
            },
            "red_1": {
              "blue_1": -5.314632181326509,
              "blue_2": -15.769740116378367,
              "blue_2_fox3_1": -15.780868813821664,
              "red_2": 121.01425512261349,
              "red_2_fox3_1": 121.134768177013
            },
            "red_2": {
              "blue_1": 4.5984970837499635,
              "blue_2": -0.4988850767077784,
              "blue_2_fox3_1": -0.4985690349800051,
              "red_1": -38.507016418221006,
              "red_2_fox3_1": 179.84822075635046
            },
            "red_2_fox3_1": {
              "blue_1": 4.587313896016354,
              "blue_2": -0.49834729943363615,
              "blue_2_fox3_1": -0.49803092493267054,
              "red_1": -38.38526579893479,
              "red_2": -0.15054282709690567
            }
          },
          "los": {
            "blue_1": {
              "blue_2": -40.09193731956843,
              "blue_2_fox3_1": -39.968039788424015,
              "red_1": -5.314632181326509,
              "red_2": 4.5984970837499635,
              "red_2_fox3_1": 4.587313896016354
            },
            "blue_2": {
              "blue_1": 119.43422438048133,
              "blue_2_fox3_1": -0.3029070363078257,
              "red_1": -15.769740116378367,
              "red_2": -0.4988850767077784,
              "red_2_fox3_1": -0.49834729943363615
            },
            "blue_2_fox3_1": {
              "blue_1": 119.55862121815555,
              "blue_2": 179.69759343232207,
              "red_1": -15.780868813821664,
              "red_2": -0.4985690349800051,
              "red_2_fox3_1": -0.49803092493267054
            },
            "red_1": {
              "blue_1": -4.39010442707254,
              "blue_2": 5.62983061360754,
              "blue_2_fox3_1": 5.61820032255519,
              "red_2": -38.507016418221006,
              "red_2_fox3_1": -38.38526579893479
            },
            "red_2": {
              "blue_1": -14.95689190970512,
              "blue_2": 0.42076287552856106,
              "blue_2_fox3_1": 0.4205784371848178,
              "red_1": 121.01425512261349,
              "red_2_fox3_1": -0.15054282709690567
            },
            "red_2_fox3_1": {
              "blue_1": -14.96931043862095,
              "blue_2": 0.42006420247394355,
              "blue_2_fox3_1": 0.41988009694591033,
              "red_1": 121.134768177013,
              "red_2": 179.84822075635046
            }
          }
        },
        "blue": {
          "blue_1": {
            "att": {
              "heading": -95.98572543886516,
              "pitch": 2.2629809850743383,
              "roll": -1.982647481411574
            },
            "climb": 0.004533480721794165,
            "current_fuel": 0.0,
            "from_airport": "",
            "groupID": "",
            "id": 1,
            "is_alive": 1,
            "mID": "",
            "my_airspace": "",
            "num": "",
            "pos": {
              "altitude": 9000.48814615421,
              "latitude": 48.96061871004556,
              "longitude": 3.088449723449003,
              "x": 3.088449723449003,
              "y": 48.96061871004556,
              "z": 9000.48814615421
            },
            "sensor": {
              "on": 1
            },
            "speed": 339.17645404743774,
            "state": "",
            "targets": {
              "red_1": {
                "alt": 9000.48814615421,
                "contact_type": "BLUE_FIGHTER_PM6",
                "heading": -95.98572543886516,
                "id": 1,
                "lat": 48.96061871004556,
                "lon": 3.088449723449003,
                "model": "BLUE_FIGHTER_PM6",
                "name": "blue_1",
                "pitch": 2.2629809850743383,
                "roll": -1.982647481411574,
                "sideName": "blue",
                "speed": 339.17645404743774,
                "target_altitude": 9000.485501515679,
                "target_contact_type": "RED_FIGHTER_PM6",
                "target_heading": 81.98224753156933,
                "target_id": 3,
                "target_latitude": 48.75693812219332,
                "target_longitude": 1.6178806728725532,
                "target_model": "RED_FIGHTER_PM6",
                "target_name": "red_1",
                "target_pitch": 2.262265147012057,
                "target_roll": -1.3171173399378353,
                "target_side_name": "red",
                "target_speed": 339.20157118052356,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": 335.9271819540237,
                  "vel_north": 47.01737461655459,
                  "vel_up": 0.028283045016145536
                }
              },
              "red_2": {
                "alt": 9000.48814615421,
                "contact_type": "BLUE_FIGHTER_PM6",
                "heading": -95.98572543886516,
                "id": 1,
                "lat": 48.96061871004556,
                "lon": 3.088449723449003,
                "model": "BLUE_FIGHTER_PM6",
                "name": "blue_1",
                "pitch": 2.2629809850743383,
                "roll": -1.982647481411574,
                "sideName": "blue",
                "speed": 339.17645404743774,
                "target_altitude": 8999.944673644379,
                "target_contact_type": "RED_FIGHTER_PM6",
                "target_heading": 102.65407420729925,
                "target_id": 4,
                "target_latitude": 48.93485780162832,
                "target_longitude": 1.8743383656486248,
                "target_model": "RED_FIGHTER_PM6",
                "target_name": "red_2",
                "target_pitch": 2.2842482312589296,
                "target_roll": 0.2944584439357703,
                "target_side_name": "red",
                "target_speed": 339.16906426161876,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": 330.94592691226467,
                  "vel_north": -74.23238776319262,
                  "vel_up": -0.014807398419250717
                }
              }
            },
            "vel": {
              "vel_east": -337.3740071542278,
              "vel_north": -34.920560657945735,
              "vel_up": 0.02683705374415979
            },
            "weapons": {
              "fox3": {
                "count": 4.0,
                "on": 1,
                "time_since_last_fired": 1.7976931348623157e+308,
                "type": "MEDIUM_RANGE_RADAR_MISSILE"
              }
            }
          },
          "blue_2": {
            "att": {
              "heading": -75.70546951734714,
              "pitch": 2.282530728939804,
              "roll": -0.31716371878269217
            },
            "climb": -0.0025043912566606657,
            "current_fuel": 0.0,
            "from_airport": "",
            "groupID": "",
            "id": 2,
            "is_alive": 1,
            "mID": "",
            "my_airspace": "",
            "num": "",
            "pos": {
              "altitude": 8999.945012204349,
              "latitude": 48.78399248404065,
              "longitude": 2.8314525206605836,
              "x": 2.8314525206605836,
              "y": 48.78399248404065,
              "z": 8999.945012204349
            },
            "sensor": {
              "on": 1
            },
            "speed": 339.21896317797626,
            "state": "",
            "targets": {
              "red_1": {
                "alt": 8999.945012204349,
                "contact_type": "BLUE_FIGHTER_PM6",
                "heading": -75.70546951734714,
                "id": 2,
                "lat": 48.78399248404065,
                "lon": 2.8314525206605836,
                "model": "BLUE_FIGHTER_PM6",
                "name": "blue_2",
                "pitch": 2.282530728939804,
                "roll": -0.31716371878269217,
                "sideName": "blue",
                "speed": 339.21896317797626,
                "target_altitude": 9000.485501515679,
                "target_contact_type": "RED_FIGHTER_PM6",
                "target_heading": 81.98224753156933,
                "target_id": 3,
                "target_latitude": 48.75693812219332,
                "target_longitude": 1.6178806728725532,
                "target_model": "RED_FIGHTER_PM6",
                "target_name": "red_1",
                "target_pitch": 2.262265147012057,
                "target_roll": -1.3171173399378353,
                "target_side_name": "red",
                "target_speed": 339.20157118052356,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": 335.9271819540237,
                  "vel_north": 47.01737461655459,
                  "vel_up": 0.028283045016145536
                }
              },
              "red_2": {
                "alt": 8999.945012204349,
                "contact_type": "BLUE_FIGHTER_PM6",
                "heading": -75.70546951734714,
                "id": 2,
                "lat": 48.78399248404065,
                "lon": 2.8314525206605836,
                "model": "BLUE_FIGHTER_PM6",
                "name": "blue_2",
                "pitch": 2.282530728939804,
                "roll": -0.31716371878269217,
                "sideName": "blue",
                "speed": 339.21896317797626,
                "target_altitude": 8999.944673644379,
                "target_contact_type": "RED_FIGHTER_PM6",
                "target_heading": 102.65407420729925,
                "target_id": 4,
                "target_latitude": 48.93485780162832,
                "target_longitude": 1.8743383656486248,
                "target_model": "RED_FIGHTER_PM6",
                "target_name": "red_2",
                "target_pitch": 2.2842482312589296,
                "target_roll": 0.2944584439357703,
                "target_side_name": "red",
                "target_speed": 339.16906426161876,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": 330.94592691226467,
                  "vel_north": -74.23238776319262,
                  "vel_up": -0.014807398419250717
                }
              }
            },
            "vel": {
              "vel_east": -328.6981683444972,
              "vel_north": 83.82731587416713,
              "vel_up": -0.014827217858375263
            },
            "weapons": {
              "fox3": {
                "count": 3.0,
                "on": 1,
                "time_since_last_fired": 1.0,
                "type": "MEDIUM_RANGE_RADAR_MISSILE"
              }
            }
          },
          "blue_2_fox3_1": {
            "active_track_count": 0,
            "att": {
              "heading": -75.70664425721286,
              "pitch": -0.3256486290788168,
              "roll": -0.0
            },
            "commander_name": "blue_2",
            "current_fuel": 0.0,
            "entity_type": "missile",
            "firing_platform": "blue_2",
            "from_airport": "",
            "groupID": "",
            "id": 6,
            "is_alive": 1,
            "mID": "",
            "my_airspace": "",
            "num": "",
            "pos": {
              "altitude": 8998.226268658414,
              "latitude": 48.78414007682546,
              "longitude": 2.830556145536388,
              "x": 2.830556145536388,
              "y": 48.78414007682546,
              "z": 8998.226268658414
            },
            "sensor": {
              "on": 0
            },
            "speed": 473.22677719128035,
            "state": "",
            "target_platform_name": "red_2",
            "targets": {
              "red_2": {
                "alt": 8998.226268658414,
                "contact_type": "MEDIUM_RANGE_RADAR_MISSILE",
                "heading": -75.70664425721286,
                "id": 6,
                "lat": 48.78414007682546,
                "lon": 2.830556145536388,
                "model": "MEDIUM_RANGE_RADAR_MISSILE",
                "name": "blue_2_fox3_1",
                "pitch": -0.3256486290788168,
                "roll": -0.0,
                "sideName": "blue",
                "speed": 473.22677719128035,
                "target_altitude": 8999.944673644379,
                "target_contact_type": "RED_FIGHTER_PM6",
                "target_heading": 102.65407420729925,
                "target_id": 4,
                "target_latitude": 48.93485780162832,
                "target_longitude": 1.8743383656486248,
                "target_model": "RED_FIGHTER_PM6",
                "target_name": "red_2",
                "target_pitch": 2.2842482312589296,
                "target_roll": 0.2944584439357703,
                "target_side_name": "red",
                "target_speed": 339.16906426161876,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": 330.94592691226467,
                  "vel_north": -74.23238776319262,
                  "vel_up": -0.014807398419250717
                }
              }
            },
            "time_since_creation": 1.0,
            "vel": {
              "vel_east": -458.5703363131266,
              "vel_north": 116.83148188674718,
              "vel_up": -2.6896365290378412
            },
            "weapons": {}
          }
        },
        "blueFOV": {
          "blue_1": {
            "alt": 9000.48814615421,
            "contact_type": "BLUE_FIGHTER_PM6",
            "heading": -95.98572543886516,
            "id": 1,
            "lat": 48.96061871004556,
            "lon": 3.088449723449003,
            "model": "BLUE_FIGHTER_PM6",
            "name": "blue_1",
            "pitch": 2.2629809850743383,
            "roll": -1.982647481411574,
            "sideName": "blue",
            "speed": 339.17645404743774,
            "target_altitude": 9000.485501515679,
            "target_contact_type": "RED_FIGHTER_PM6",
            "target_heading": 81.98224753156933,
            "target_id": 3,
            "target_latitude": 48.75693812219332,
            "target_longitude": 1.6178806728725532,
            "target_model": "RED_FIGHTER_PM6",
            "target_name": "red_1",
            "target_pitch": 2.262265147012057,
            "target_roll": -1.3171173399378353,
            "target_side_name": "red",
            "target_speed": 339.20157118052356,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": 335.9271819540237,
              "vel_north": 47.01737461655459,
              "vel_up": 0.028283045016145536
            }
          },
          "blue_2": {
            "alt": 8999.945012204349,
            "contact_type": "BLUE_FIGHTER_PM6",
            "heading": -75.70546951734714,
            "id": 2,
            "lat": 48.78399248404065,
            "lon": 2.8314525206605836,
            "model": "BLUE_FIGHTER_PM6",
            "name": "blue_2",
            "pitch": 2.282530728939804,
            "roll": -0.31716371878269217,
            "sideName": "blue",
            "speed": 339.21896317797626,
            "target_altitude": 8999.944673644379,
            "target_contact_type": "RED_FIGHTER_PM6",
            "target_heading": 102.65407420729925,
            "target_id": 4,
            "target_latitude": 48.93485780162832,
            "target_longitude": 1.8743383656486248,
            "target_model": "RED_FIGHTER_PM6",
            "target_name": "red_2",
            "target_pitch": 2.2842482312589296,
            "target_roll": 0.2944584439357703,
            "target_side_name": "red",
            "target_speed": 339.16906426161876,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": 330.94592691226467,
              "vel_north": -74.23238776319262,
              "vel_up": -0.014807398419250717
            }
          },
          "blue_2_fox3_1": {
            "alt": 8998.226268658414,
            "contact_type": "MEDIUM_RANGE_RADAR_MISSILE",
            "heading": -75.70664425721286,
            "id": 6,
            "lat": 48.78414007682546,
            "lon": 2.830556145536388,
            "model": "MEDIUM_RANGE_RADAR_MISSILE",
            "name": "blue_2_fox3_1",
            "pitch": -0.3256486290788168,
            "roll": -0.0,
            "sideName": "blue",
            "speed": 473.22677719128035,
            "target_altitude": 8999.944673644379,
            "target_contact_type": "RED_FIGHTER_PM6",
            "target_heading": 102.65407420729925,
            "target_id": 4,
            "target_latitude": 48.93485780162832,
            "target_longitude": 1.8743383656486248,
            "target_model": "RED_FIGHTER_PM6",
            "target_name": "red_2",
            "target_pitch": 2.2842482312589296,
            "target_roll": 0.2944584439357703,
            "target_side_name": "red",
            "target_speed": 339.16906426161876,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": 330.94592691226467,
              "vel_north": -74.23238776319262,
              "vel_up": -0.014807398419250717
            }
          }
        },
        "distances": {
          "blue_1": {
            "blue_1": 0.0,
            "blue_2": 27264.210208086974,
            "blue_2_fox3_1": 27297.990941980497,
            "red_1": 110411.73997078839,
            "red_2": 89101.39599231094,
            "red_2_fox3_1": 89035.64425461124
          },
          "blue_2": {
            "blue_1": 27264.210208086974,
            "blue_2": 0.0,
            "blue_2_fox3_1": 68.00378815353608,
            "red_1": 89381.31713022226,
            "red_2": 72307.56280351162,
            "red_2_fox3_1": 72239.55652785614
          },
          "blue_2_fox3_1": {
            "blue_1": 27297.990941980497,
            "blue_2": 68.00378815353608,
            "blue_2_fox3_1": 0.0,
            "red_1": 89315.78849410266,
            "red_2": 72239.57252968622,
            "red_2_fox3_1": 72171.56622716376
          },
          "red_1": {
            "blue_1": 110411.73997078839,
            "blue_2": 89381.31713022226,
            "blue_2_fox3_1": 89315.78849410266,
            "red_1": 0.0,
            "red_2": 27347.75354232766,
            "red_2_fox3_1": 27383.00232839573
          },
          "red_2": {
            "blue_1": 89101.39599231094,
            "blue_2": 72307.56280351162,
            "blue_2_fox3_1": 72239.57252968622,
            "red_1": 27347.75354232766,
            "red_2": 0.0,
            "red_2_fox3_1": 68.02278937154726
          },
          "red_2_fox3_1": {
            "blue_1": 89035.64425461124,
            "blue_2": 72239.55652785614,
            "blue_2_fox3_1": 72171.56622716376,
            "red_1": 27383.00232839573,
            "red_2": 68.02278937154726,
            "red_2_fox3_1": 0.0
          }
        },
        "fires": {
          "blue_2_fox3_1": {
            "commander_name": "blue_2",
            "firing_att": {
              "heading": -75.6981060901221,
              "pitch": 2.2823365974754664,
              "roll": -0.31722784288743683
            },
            "firing_id": 2,
            "firing_platform": "blue_2",
            "firing_pos": {
              "altitude": 8999.961466735229,
              "latitude": 48.783239551964826,
              "longitude": 2.835918956009881,
              "x": 2.835918956009881,
              "y": 48.783239551964826,
              "z": 8999.961466735229
            },
            "firing_side": "blue",
            "firing_type": "BLUE_FIGHTER_PM6",
            "message_type": "fire",
            "relative_ata": 0.4377726704535276,
            "target_distance": 72985.91673322162,
            "target_pos": {
              "altitude": 8999.960747247562,
              "latitude": 48.935524214385744,
              "longitude": 1.8698276622025394,
              "x": 1.8698276622025394,
              "y": 48.935524214385744,
              "z": 8999.960747247562
            },
            "target_side": "red",
            "time": 136.0,
            "truth_target_id": 4,
            "truth_target_platform": "red_2",
            "truth_target_pos": {
              "altitude": 8999.961114066653,
              "latitude": 48.93552419238537,
              "longitude": 1.869827654889135,
              "x": 1.869827654889135,
              "y": 48.93552419238537,
              "z": 8999.961114066653
            },
            "truth_target_side": "red",
            "truth_target_type": "RED_FIGHTER_PM6",
            "weapon_id": 6,
            "weapon_platform": "blue_2_fox3_1",
            "weapon_side": "blue",
            "weapon_type": "MEDIUM_RANGE_RADAR_MISSILE"
          },
          "red_2_fox3_1": {
            "commander_name": "red_2",
            "firing_att": {
              "heading": 102.64737698657433,
              "pitch": 2.2840545599113007,
              "roll": 0.2946184524817635
            },
            "firing_id": 4,
            "firing_platform": "red_2",
            "firing_pos": {
              "altitude": 8999.961114066653,
              "latitude": 48.93552419238537,
              "longitude": 1.869827654889135,
              "x": 1.869827654889135,
              "y": 48.93552419238537,
              "z": 8999.961114066653
            },
            "firing_side": "red",
            "firing_type": "RED_FIGHTER_PM6",
            "message_type": "fire",
            "relative_ata": -0.5170832032045937,
            "target_distance": 72985.91674001739,
            "target_pos": {
              "altitude": 8999.961101725698,
              "latitude": 48.78323957833747,
              "longitude": 2.8359189663429247,
              "x": 2.8359189663429247,
              "y": 48.78323957833747,
              "z": 8999.961101725698
            },
            "target_side": "blue",
            "time": 136.0,
            "truth_target_id": 2,
            "truth_target_platform": "blue_2",
            "truth_target_pos": {
              "altitude": 8999.961466735229,
              "latitude": 48.783239551964826,
              "longitude": 2.835918956009881,
              "x": 2.835918956009881,
              "y": 48.783239551964826,
              "z": 8999.961466735229
            },
            "truth_target_side": "blue",
            "truth_target_type": "BLUE_FIGHTER_PM6",
            "weapon_id": 5,
            "weapon_platform": "red_2_fox3_1",
            "weapon_side": "red",
            "weapon_type": "MEDIUM_RANGE_RADAR_MISSILE"
          }
        },
        "hits": null,
        "message_type": "situation",
        "missed": null,
        "red": {
          "red_1": {
            "att": {
              "heading": 81.98224753156933,
              "pitch": 2.262265147012057,
              "roll": -1.3171173399378353
            },
            "climb": 0.0047773927091244485,
            "current_fuel": 0.0,
            "from_airport": "",
            "groupID": "",
            "id": 3,
            "is_alive": 1,
            "mID": "",
            "my_airspace": "",
            "num": "",
            "pos": {
              "altitude": 9000.485501515679,
              "latitude": 48.75693812219332,
              "longitude": 1.6178806728725532,
              "x": 1.6178806728725532,
              "y": 48.75693812219332,
              "z": 9000.485501515679
            },
            "sensor": {
              "on": 1
            },
            "speed": 339.20157118052356,
            "state": "",
            "targets": {
              "blue_1": {
                "alt": 9000.485501515679,
                "contact_type": "RED_FIGHTER_PM6",
                "heading": 81.98224753156933,
                "id": 3,
                "lat": 48.75693812219332,
                "lon": 1.6178806728725532,
                "model": "RED_FIGHTER_PM6",
                "name": "red_1",
                "pitch": 2.262265147012057,
                "roll": -1.3171173399378353,
                "sideName": "red",
                "speed": 339.20157118052356,
                "target_altitude": 9000.48814615421,
                "target_contact_type": "BLUE_FIGHTER_PM6",
                "target_heading": -95.98572543886516,
                "target_id": 1,
                "target_latitude": 48.96061871004556,
                "target_longitude": 3.088449723449003,
                "target_model": "BLUE_FIGHTER_PM6",
                "target_name": "blue_1",
                "target_pitch": 2.2629809850743383,
                "target_roll": -1.982647481411574,
                "target_side_name": "blue",
                "target_speed": 339.17645404743774,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": -337.3740071542278,
                  "vel_north": -34.920560657945735,
                  "vel_up": 0.02683705374415979
                }
              },
              "blue_2": {
                "alt": 9000.485501515679,
                "contact_type": "RED_FIGHTER_PM6",
                "heading": 81.98224753156933,
                "id": 3,
                "lat": 48.75693812219332,
                "lon": 1.6178806728725532,
                "model": "RED_FIGHTER_PM6",
                "name": "red_1",
                "pitch": 2.262265147012057,
                "roll": -1.3171173399378353,
                "sideName": "red",
                "speed": 339.20157118052356,
                "target_altitude": 8999.945012204349,
                "target_contact_type": "BLUE_FIGHTER_PM6",
                "target_heading": -75.70546951734714,
                "target_id": 2,
                "target_latitude": 48.78399248404065,
                "target_longitude": 2.8314525206605836,
                "target_model": "BLUE_FIGHTER_PM6",
                "target_name": "blue_2",
                "target_pitch": 2.282530728939804,
                "target_roll": -0.31716371878269217,
                "target_side_name": "blue",
                "target_speed": 339.21896317797626,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": -328.6981683444972,
                  "vel_north": 83.82731587416713,
                  "vel_up": -0.014827217858375263
                }
              }
            },
            "vel": {
              "vel_east": 335.9271819540237,
              "vel_north": 47.01737461655459,
              "vel_up": 0.028283045016145536
            },
            "weapons": {
              "fox3": {
                "count": 4.0,
                "on": 1,
                "time_since_last_fired": 1.7976931348623157e+308,
                "type": "MEDIUM_RANGE_RADAR_MISSILE"
              }
            }
          },
          "red_2": {
            "att": {
              "heading": 102.65407420729925,
              "pitch": 2.2842482312589296,
              "roll": 0.2944584439357703
            },
            "climb": -0.0025014116104847546,
            "current_fuel": 0.0,
            "from_airport": "",
            "groupID": "",
            "id": 4,
            "is_alive": 1,
            "mID": "",
            "my_airspace": "",
            "num": "",
            "pos": {
              "altitude": 8999.944673644379,
              "latitude": 48.93485780162832,
              "longitude": 1.8743383656486248,
              "x": 1.8743383656486248,
              "y": 48.93485780162832,
              "z": 8999.944673644379
            },
            "sensor": {
              "on": 1
            },
            "speed": 339.16906426161876,
            "state": "",
            "targets": {
              "blue_1": {
                "alt": 8999.944673644379,
                "contact_type": "RED_FIGHTER_PM6",
                "heading": 102.65407420729925,
                "id": 4,
                "lat": 48.93485780162832,
                "lon": 1.8743383656486248,
                "model": "RED_FIGHTER_PM6",
                "name": "red_2",
                "pitch": 2.2842482312589296,
                "roll": 0.2944584439357703,
                "sideName": "red",
                "speed": 339.16906426161876,
                "target_altitude": 9000.48814615421,
                "target_contact_type": "BLUE_FIGHTER_PM6",
                "target_heading": -95.98572543886516,
                "target_id": 1,
                "target_latitude": 48.96061871004556,
                "target_longitude": 3.088449723449003,
                "target_model": "BLUE_FIGHTER_PM6",
                "target_name": "blue_1",
                "target_pitch": 2.2629809850743383,
                "target_roll": -1.982647481411574,
                "target_side_name": "blue",
                "target_speed": 339.17645404743774,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": -337.3740071542278,
                  "vel_north": -34.920560657945735,
                  "vel_up": 0.02683705374415979
                }
              },
              "blue_2": {
                "alt": 8999.944673644379,
                "contact_type": "RED_FIGHTER_PM6",
                "heading": 102.65407420729925,
                "id": 4,
                "lat": 48.93485780162832,
                "lon": 1.8743383656486248,
                "model": "RED_FIGHTER_PM6",
                "name": "red_2",
                "pitch": 2.2842482312589296,
                "roll": 0.2944584439357703,
                "sideName": "red",
                "speed": 339.16906426161876,
                "target_altitude": 8999.945012204349,
                "target_contact_type": "BLUE_FIGHTER_PM6",
                "target_heading": -75.70546951734714,
                "target_id": 2,
                "target_latitude": 48.78399248404065,
                "target_longitude": 2.8314525206605836,
                "target_model": "BLUE_FIGHTER_PM6",
                "target_name": "blue_2",
                "target_pitch": 2.282530728939804,
                "target_roll": -0.31716371878269217,
                "target_side_name": "blue",
                "target_speed": 339.21896317797626,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": -328.6981683444972,
                  "vel_north": 83.82731587416713,
                  "vel_up": -0.014827217858375263
                }
              }
            },
            "vel": {
              "vel_east": 330.94592691226467,
              "vel_north": -74.23238776319262,
              "vel_up": -0.014807398419250717
            },
            "weapons": {
              "fox3": {
                "count": 3.0,
                "on": 1,
                "time_since_last_fired": 1.0,
                "type": "MEDIUM_RANGE_RADAR_MISSILE"
              }
            }
          },
          "red_2_fox3_1": {
            "active_track_count": 0,
            "att": {
              "heading": 102.65599284498998,
              "pitch": -0.3259115462846491,
              "roll": 0.0
            },
            "commander_name": "red_2",
            "current_fuel": 0.0,
            "entity_type": "missile",
            "firing_platform": "red_2",
            "from_airport": "",
            "groupID": "",
            "id": 5,
            "is_alive": 1,
            "mID": "",
            "my_airspace": "",
            "num": "",
            "pos": {
              "altitude": 8998.224935381673,
              "latitude": 48.934725600886395,
              "longitude": 1.8752432007675062,
              "x": 1.8752432007675062,
              "y": 48.934725600886395,
              "z": 8998.224935381673
            },
            "sensor": {
              "on": 0
            },
            "speed": 473.17773029277475,
            "state": "",
            "target_platform_name": "blue_2",
            "targets": {
              "blue_2": {
                "alt": 8998.224935381673,
                "contact_type": "MEDIUM_RANGE_RADAR_MISSILE",
                "heading": 102.65599284498998,
                "id": 5,
                "lat": 48.934725600886395,
                "lon": 1.8752432007675062,
                "model": "MEDIUM_RANGE_RADAR_MISSILE",
                "name": "red_2_fox3_1",
                "pitch": -0.3259115462846491,
                "roll": 0.0,
                "sideName": "red",
                "speed": 473.17773029277475,
                "target_altitude": 8999.945012204349,
                "target_contact_type": "BLUE_FIGHTER_PM6",
                "target_heading": -75.70546951734714,
                "target_id": 2,
                "target_latitude": 48.78399248404065,
                "target_longitude": 2.8314525206605836,
                "target_model": "BLUE_FIGHTER_PM6",
                "target_name": "blue_2",
                "target_pitch": 2.282530728939804,
                "target_roll": -0.31716371878269217,
                "target_side_name": "blue",
                "target_speed": 339.21896317797626,
                "target_vel": {
                  "target_vel_east": 0.014807398419250717,
                  "target_vel_north": -74.23238776319262,
                  "target_vel_up": -330.94592691226467,
                  "vel_east": -328.6981683444972,
                  "vel_north": 83.82731587416713,
                  "vel_up": -0.014827217858375263
                }
              }
            },
            "time_since_creation": 1.0,
            "vel": {
              "vel_east": 461.6735155933008,
              "vel_north": -103.67007821063679,
              "vel_up": -2.691529034687427
            },
            "weapons": {}
          }
        },
        "redFOV": {
          "red_1": {
            "alt": 9000.485501515679,
            "contact_type": "RED_FIGHTER_PM6",
            "heading": 81.98224753156933,
            "id": 3,
            "lat": 48.75693812219332,
            "lon": 1.6178806728725532,
            "model": "RED_FIGHTER_PM6",
            "name": "red_1",
            "pitch": 2.262265147012057,
            "roll": -1.3171173399378353,
            "sideName": "red",
            "speed": 339.20157118052356,
            "target_altitude": 8999.945012204349,
            "target_contact_type": "BLUE_FIGHTER_PM6",
            "target_heading": -75.70546951734714,
            "target_id": 2,
            "target_latitude": 48.78399248404065,
            "target_longitude": 2.8314525206605836,
            "target_model": "BLUE_FIGHTER_PM6",
            "target_name": "blue_2",
            "target_pitch": 2.282530728939804,
            "target_roll": -0.31716371878269217,
            "target_side_name": "blue",
            "target_speed": 339.21896317797626,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": -328.6981683444972,
              "vel_north": 83.82731587416713,
              "vel_up": -0.014827217858375263
            }
          },
          "red_2": {
            "alt": 8999.944673644379,
            "contact_type": "RED_FIGHTER_PM6",
            "heading": 102.65407420729925,
            "id": 4,
            "lat": 48.93485780162832,
            "lon": 1.8743383656486248,
            "model": "RED_FIGHTER_PM6",
            "name": "red_2",
            "pitch": 2.2842482312589296,
            "roll": 0.2944584439357703,
            "sideName": "red",
            "speed": 339.16906426161876,
            "target_altitude": 8999.945012204349,
            "target_contact_type": "BLUE_FIGHTER_PM6",
            "target_heading": -75.70546951734714,
            "target_id": 2,
            "target_latitude": 48.78399248404065,
            "target_longitude": 2.8314525206605836,
            "target_model": "BLUE_FIGHTER_PM6",
            "target_name": "blue_2",
            "target_pitch": 2.282530728939804,
            "target_roll": -0.31716371878269217,
            "target_side_name": "blue",
            "target_speed": 339.21896317797626,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": -328.6981683444972,
              "vel_north": 83.82731587416713,
              "vel_up": -0.014827217858375263
            }
          },
          "red_2_fox3_1": {
            "alt": 8998.224935381673,
            "contact_type": "MEDIUM_RANGE_RADAR_MISSILE",
            "heading": 102.65599284498998,
            "id": 5,
            "lat": 48.934725600886395,
            "lon": 1.8752432007675062,
            "model": "MEDIUM_RANGE_RADAR_MISSILE",
            "name": "red_2_fox3_1",
            "pitch": -0.3259115462846491,
            "roll": 0.0,
            "sideName": "red",
            "speed": 473.17773029277475,
            "target_altitude": 8999.945012204349,
            "target_contact_type": "BLUE_FIGHTER_PM6",
            "target_heading": -75.70546951734714,
            "target_id": 2,
            "target_latitude": 48.78399248404065,
            "target_longitude": 2.8314525206605836,
            "target_model": "BLUE_FIGHTER_PM6",
            "target_name": "blue_2",
            "target_pitch": 2.282530728939804,
            "target_roll": -0.31716371878269217,
            "target_side_name": "blue",
            "target_speed": 339.21896317797626,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": -328.6981683444972,
              "vel_north": 83.82731587416713,
              "vel_up": -0.014827217858375263
            }
          }
        },
        "targets": {
          "red_2": {
            "alt": 8998.226268658414,
            "contact_type": "MEDIUM_RANGE_RADAR_MISSILE",
            "heading": -75.70664425721286,
            "id": 6,
            "lat": 48.78414007682546,
            "lon": 2.830556145536388,
            "model": "MEDIUM_RANGE_RADAR_MISSILE",
            "name": "blue_2_fox3_1",
            "pitch": -0.3256486290788168,
            "roll": -0.0,
            "sideName": "blue",
            "speed": 473.22677719128035,
            "target_altitude": 8999.944673644379,
            "target_contact_type": "RED_FIGHTER_PM6",
            "target_heading": 102.65407420729925,
            "target_id": 4,
            "target_latitude": 48.93485780162832,
            "target_longitude": 1.8743383656486248,
            "target_model": "RED_FIGHTER_PM6",
            "target_name": "red_2",
            "target_pitch": 2.2842482312589296,
            "target_roll": 0.2944584439357703,
            "target_side_name": "red",
            "target_speed": 339.16906426161876,
            "target_vel": {
              "target_vel_east": 0.014807398419250717,
              "target_vel_north": -74.23238776319262,
              "target_vel_up": -330.94592691226467,
              "vel_east": 330.94592691226467,
              "vel_north": -74.23238776319262,
              "vel_up": -0.014807398419250717
            }
          }
        },
        "time": 137.0
      }
    },
    "self": {
      "name": "red_2",
      "side": "red",
      "id": 4,
      "pos": {
        "altitude": 8999.944673644379,
        "latitude": 48.93485780162832,
        "longitude": 1.8743383656486248,
        "x": 1.8743383656486248,
        "y": 48.93485780162832,
        "z": 8999.944673644379
      },
      "att": {
        "heading": 102.65407420729925,
        "pitch": 2.2842482312589296,
        "roll": 0.2944584439357703
      },
      "speed": 339.16906426161876,
      "current_fuel": 0.0,
      "is_alive": 1,
      "weapons": {
        "fox3": {
          "count": 3.0,
          "on": 1,
          "time_since_last_fired": 1.0,
          "type": "MEDIUM_RANGE_RADAR_MISSILE"
        }
      },
      "missiles_left": 3
    },
    "targets": [
      {
        "name": "blue_2",
        "target_id": 2,
        "range_m": 72307.56280351162,
        "info": {
          "alt": 8999.944673644379,
          "contact_type": "RED_FIGHTER_PM6",
          "heading": 102.65407420729925,
          "id": 4,
          "lat": 48.93485780162832,
          "lon": 1.8743383656486248,
          "model": "RED_FIGHTER_PM6",
          "name": "red_2",
          "pitch": 2.2842482312589296,
          "roll": 0.2944584439357703,
          "sideName": "red",
          "speed": 339.16906426161876,
          "target_altitude": 8999.945012204349,
          "target_contact_type": "BLUE_FIGHTER_PM6",
          "target_heading": -75.70546951734714,
          "target_id": 2,
          "target_latitude": 48.78399248404065,
          "target_longitude": 2.8314525206605836,
          "target_model": "BLUE_FIGHTER_PM6",
          "target_name": "blue_2",
          "target_pitch": 2.282530728939804,
          "target_roll": -0.31716371878269217,
          "target_side_name": "blue",
          "target_speed": 339.21896317797626,
          "target_vel": {
            "target_vel_east": 0.014807398419250717,
            "target_vel_north": -74.23238776319262,
            "target_vel_up": -330.94592691226467,
            "vel_east": -328.6981683444972,
            "vel_north": 83.82731587416713,
            "vel_up": -0.014827217858375263
          }
        }
      },
      {
        "name": "blue_1",
        "target_id": 1,
        "range_m": 89101.39599231094,
        "info": {
          "alt": 8999.944673644379,
          "contact_type": "RED_FIGHTER_PM6",
          "heading": 102.65407420729925,
          "id": 4,
          "lat": 48.93485780162832,
          "lon": 1.8743383656486248,
          "model": "RED_FIGHTER_PM6",
          "name": "red_2",
          "pitch": 2.2842482312589296,
          "roll": 0.2944584439357703,
          "sideName": "red",
          "speed": 339.16906426161876,
          "target_altitude": 9000.48814615421,
          "target_contact_type": "BLUE_FIGHTER_PM6",
          "target_heading": -95.98572543886516,
          "target_id": 1,
          "target_latitude": 48.96061871004556,
          "target_longitude": 3.088449723449003,
          "target_model": "BLUE_FIGHTER_PM6",
          "target_name": "blue_1",
          "target_pitch": 2.2629809850743383,
          "target_roll": -1.982647481411574,
          "target_side_name": "blue",
          "target_speed": 339.17645404743774,
          "target_vel": {
            "target_vel_east": 0.014807398419250717,
            "target_vel_north": -74.23238776319262,
            "target_vel_up": -330.94592691226467,
            "vel_east": -337.3740071542278,
            "vel_north": -34.920560657945735,
            "vel_up": 0.02683705374415979
          }
        }
      }
    ],
    "agent_flag": "red",
    "agent_done": false
  }
}
```

当前帧有发射事件但无命中事件。下方是同一次测试在 192 秒收到的 `raw["hits"]` 全部内容，用来展示命中事件的完整嵌套结构；它属于后续一帧，不能与上面的时刻混作同一帧。`missed` 的字段见事件字段表；此次采样未观察到脱靶事件。

```json
{
  "blue_2_fox3_1": {
    "commander_name": "blue_2",
    "end_velocity": 640.2410250820116,
    "f_pole_distance": 35110.03464133764,
    "firing_platform": "blue_2",
    "message_type": "hits",
    "miss_distance": 29.445832633540046,
    "self_id": 2,
    "self_name": "blue_2",
    "self_side": "blue",
    "self_type": "BLUE_FIGHTER_PM6",
    "target_id": 4,
    "target_name": "red_2",
    "target_platform_name": "red_2",
    "target_side": "red",
    "target_type": "RED_FIGHTER_PM6",
    "time": 191.85000000001259,
    "weapon_id": 6,
    "weapon_name": "blue_2_fox3_1",
    "weapon_side": "blue",
    "weapon_type": "MEDIUM_RANGE_RADAR_MISSILE"
  },
  "red_2_fox3_1": {
    "commander_name": "red_2",
    "end_velocity": 640.1863690284657,
    "f_pole_distance": 35099.11883661183,
    "firing_platform": "red_2",
    "message_type": "hits",
    "miss_distance": 31.635624129386958,
    "self_id": 4,
    "self_name": "red_2",
    "self_side": "red",
    "self_type": "RED_FIGHTER_PM6",
    "target_id": 2,
    "target_name": "blue_2",
    "target_platform_name": "blue_2",
    "target_side": "blue",
    "target_type": "BLUE_FIGHTER_PM6",
    "time": 191.85000000001259,
    "weapon_id": 5,
    "weapon_name": "red_2_fox3_1",
    "weapon_side": "red",
    "weapon_type": "MEDIUM_RANGE_RADAR_MISSILE"
  }
}
```
---

## 4. 动作（action）

每个仿真步返回 `{己方飞机名: 动作字典}`；只接受本方平台。没有为某飞机提供动作时，它继续当前机动；如果从未收到过机动，执行器默认区域重置。下面是红方示例，蓝方要使用传入的 `platforms`，不要写死红方名称：

```python
{
    "red_1": {"maneuver": 3, "direction": 1, "target_select": 0, "launch_select": 1},
    "red_2": {"maneuver": 5, "direction": 0, "target_select": 0, "launch_select": 0},
}
```

| 字段 | 允许值 / 默认 | 行为 |
|---|---|---|
| `maneuver` | 整数 0–9；无默认 | 请求执行的预设机动，见下表。缺失或为 `None` 时，平台适配器会移除整条动作，本步不提交该机动或发射请求。 |
| `direction` | 0 AUTO / 1 LEFT / 2 RIGHT；缺省 0 | 选择转向、偏置侧或盘旋方向；6、7 忽略此字段。AUTO 综合候选航向、边界和转角选择方向并在本次机动中锁定。 |
| `target_select` | 整数 0–10；缺省 0 | 本机 `obs["targets"]` 的 **0 基索引**，0 表示当前列表第一项；每架飞机、每一步的排序可能不同。范围合法不代表当步存在该目标。平台会映射回 mission 原始航迹顺序。 |
| `launch_select` | 0 NONE / 1 AUTO；缺省 0 | 1 表示向所选目标排入一次自主发射请求，约 3 个仿真帧后尝试执行，不保证成功；不支持旧版协同发射值 2。 |

直接实现 `step()` 时，建议四个字段全部填写且使用整数。平台补全后三个缺省字段，不会替你裁剪越界值；未知字段或非法取值可能导致单方判负。系统会忽略其他阵营的飞机动作。`BasePlayer` 只有在选手自己能提供并成功导入兼容实现时才适用；不要依赖沙箱里存在平台内部的 `app` 包。

`target_select` 同时影响机动参考和发射请求。当前无有效目标时，不会凭 `raw` 直接发射：发射时 mission 仍需找到对应有效航迹；机动可能继续使用之前的目标缓存。**每步都设置 `launch_select=1` 会每步排入新的延迟发射请求**，不会自动去重；后续改回 0 也不等于撤销已排队请求。建议根据目标、剩余弹量和发射间隔控制申请，并观察弹量或 `raw["fires"]` 确认实际发射。

### 4.1 十个机动的默认参数

下表来自当前线上 Python 机动规划器。高度为海拔高度（m），M 为马赫数，g 为过载上限；它们是规划指令，并非飞机每一刻的实际状态。默认高度指令限制在 3,300–10,500 m；任务区边界保护可能暂时覆盖航向。具体结果受飞机动力学、边界及场景配置影响。

| 编号 | 名称 | 高度指令 | 速度指令 | 过载上限 | 主要行为 |
|---:|---|---:|---:|---:|---|
| 0 | `DIRECT_APPROACH` | 9,000 m | M0.95 | 4 g | 朝选定目标接近，带有限前置量。 |
| 1 | `FAST_APPROACH` | 9,000 m | M1.15 | 3 g | 高速朝选定目标接近，带有限前置量。 |
| 2 | `OFFSET_APPROACH` | 9,000 m | M0.95 | 4 g | 相对目标方位左/右偏 30°。 |
| 3 | `CRANK_SUPPORT` | 9,000 m | M0.95 | 4 g | 相对目标方位左/右偏 45°；只是机动指令，不保证导弹持续获得制导。 |
| 4 | `BEAM_DEFEND` | 4,000 m | M0.95 | 6 g | 相对选定参考目标方位左/右偏 90°；参考是选定目标，并不自动选择来袭导弹。 |
| 5 | `EXTEND` | 4,000 m | M1.10 | 转向 6 g；对准后 2 g | 背离选定参考目标；航向误差约 10° 内切换到低过载延伸。 |
| 6 | `DESCEND_ACCELERATE` | 4,000 m | M1.10 | 2.5 g | 保持进入机动时航向下降，忽略方向。 |
| 7 | `CLIMB_POSITION` | 9,000 m | M0.90 | 2.5 g | 保持进入航向爬升；低于 M0.80 暂停爬升，恢复至 M0.90 后继续。 |
| 8 | `REJOIN` | 队友高度 +500 m | M0.80–1.05 | 3 g | 飞向队友后方约 8 km、左/右侧约 2 km 的位置。 |
| 9 | `ZONE_RESET` | 6,000 m | M0.90 | 3 g | 绕进入时确定的中心盘旋，半径约 3 km；中心过于靠近边界时向内调整。 |

目标和持续执行：

- 0–3 使用选定目标；航迹丢失时最多使用约 5 秒的最近观测缓存，过期后暂时降级区域重置，目标恢复后可恢复原机动。
- 4、5 在目标丢失后可继续参考最后一次观测位置，不进行目标位置外推；8 没有可用队友时降级区域重置。
- 重复提交相同机动、目标和方向通常延续当前机动，不会每步重新进入；机动、目标或显式方向改变时可能重新进入。
- 设 `direction=1/2` 可选左/右；对于偏置机动表示目标方位的偏置侧，对 9 表示逆时针/顺时针盘旋。

### 4.2 一个兼容上传校验和真实观测的例子

```python
class Player:
    def reset(self, *, side, platforms, **kwargs):
        self.platforms = platforms
        self.tick = 0

    def step(self, observation):
        self.tick += 1
        actions = {}
        for name in self.platforms:
            snap = observation.get(name) or {}
            if not is_alive(name, snap):  # 使用 3.1 节的辅助函数
                continue
            obs = snap.get("obs") or {}
            me = obs.get("self") or {}
            targets = obs.get("targets") or []
            action = {"maneuver": 9, "direction": 0,
                      "target_select": 0, "launch_select": 0}
            if targets:
                action["maneuver"] = 1
                distance = targets[0].get("range_m", float("inf"))
                if distance < 35000 and me.get("missiles_left", 0) > 0 and self.tick % 15 == 0:
                    action["launch_select"] = 1
            actions[name] = action
        return actions
```

35 km 和 15 步只是示例参数，不是保证命中或最优的条件。示例中的 `distance` 单位为米，`self.tick` 统计调用次数，当前场景每步约一秒。提交时把 3.1 节的 `is_alive()` 一并放进 `player.py`。上线前应分别使用红蓝阵营做完整对局自测。

---

## 5. 提交包规范

```
bt_demo.zip
└── bt_demo/            ← 可以有外层目录，入口文件允许在子目录
    ├── player.py       ← 入口文件（默认 player.py，可用 entry_file 指定）
    └── tree.py         ← 辅助模块，导入用同目录相对导入
```

上传时系统按以下步骤校验（包含安全扫描）：

| 步骤 | 检查内容 |
|------|----------|
| 文件校验 | 非空、≤ 50 MB、`.py` 或 `.zip`、文件名合法 |
| 解压 | zip 内无绝对路径 / `..` 穿越；解压后总体积 ≤ 4×上限 |
| 入口文件 | 包内存在 `player.py`（根目录或任意子目录） |
| 安全扫描 | 按配置扫描提交包；生产环境的强制模式会拒绝高危或扫描未完成的包 |
| 入口导入 | 真实 import 一次，能拿到 `Player`；语法/依赖错误在这里暴露 |
| 试跑一步 | 构造假观测调用 `reset` + `step`；检查返回值和部分动作字段，不覆盖所有取值和真实观测 |

任一步失败会整体回滚（目录被删掉），不会留下半成品。

全部通过后 Player 入库，提交包移动到 `players/team_<队伍id>/p_<Player id>/`，系统随即按 ELO 规则
**自动开始评估**，无需再点任何按钮。名称只要求**本队内唯一**，跨队允许同名；排行榜、对战记录与详情页
会显示「队伍名 · Player 名」以便区分。

### 依赖限制

运行环境**只有标准库 + numpy**。不要 `import torch / gymnasium / pandas`；需要第三方库请自带纯 Python 实现，或提前和主办方确认。

---

## 6. 从示例出发

```bash
cd backend/players/examples
cp -r bt_demo my_bt
# 改 my_bt/player.py：机动策略、发射距离、目标选择
cd my_bt && zip -r ../my_bt.zip . -x '*.pyc' -x '__pycache__/*'
```

或由队长在本队工作台 `/team` 上传 zip；每队每日最多成功提交 12 次，北京时间零点重置，校验失败不占次数。

树内核就在 `bt_demo/tree.py`（约 90 行，无第三方依赖）：`Sequence / Selector / Condition / Action / BehaviourTree`，黑板是普通 dict。想换框架（如 `py_trees`）也行，只要守住 `reset` / `step` 契约。

### 6.1 本地整局自测（runner）

交付的 `bvr_env` wheel 自带整局 runner，不需要平台内部脚本。先按
[`docs/agent_test_guide.md`](agent_test_guide.md) 2.1 起好 AFSIM mission 并挂载场景，然后：

```bash
pip install demos/bvr_env-2.0.0-py3-none-any.whl gymnasium
bvr-match --red my_bt/player.py --blue demos/models/grind/player.py \
  --ip 127.0.0.1 --port 19920 --replay-dir ./replays
# 等价写法：python -m bvr_env.runner --red ... --blue ...
```

跑完会打印 `result / red_remaining / blue_remaining / steps / replay`，其中 `replay`
是 `.acmi` 路径，可直接拖进 Tacview。runner 的观测归一化、动作补全与目标索引映射与平台后端一致；实际 mission、场景、运行依赖与沙箱隔离也须一致，才能更好对照线上。

平台下载清单里还有两个经典对手（动作接口 2.0.0）：`wall_bt.zip`（两机横队齐射 +
Skate/Banzai 脱离再投入）和 `grind.zip`（追击 + 38 km 发射）。解压后把各自的
`player.py` 路径传给 `--red` / `--blue` 即可当陪练，也可改完直接上传参赛。

---

## 7. 评估与计分

- 2v2，后端最多运行 `MATCH_MAX_STEPS` 步（默认 900 步，1 步约 1 秒）；当前环境还会在仿真时间超过 720 秒时提前结束，因此通常不会运行满 900 步。
- 上传后自动评估默认安排 2 场自战预热和 20 场匹配对局，场数可配置；自战不计分。候选对手默认排除自己、停用或未通过校验的 Player 和同队 Player；若没有跨队或无队伍候选，则放宽同队限制，若仍无对手则用自战兜底。
- 候选按 ELO 差排序，优先使用 ±200 分内的对手；该范围为空时使用全部候选。按池中顺序循环取够场次后打乱，因此同一对手可能反复遇到；每场独立随机分配红蓝。包括内置陪练，后续被其他 Player 选中时双方的 ELO 和战绩也可能变化。
- 放宽限制后，同队不同 Player 的对局当前也会计分；仅同一 Player 的自战跳过 ELO。管理员可以手动安排补赛。平台记录的 seed 未传入 mission，不保证用于复现实验。
- 计分场次不含自战和基础设施失败场；选手程序故障判负的有效对局计分。
- 结果权重：平局 ×0.5、小胜 ×1.0、完胜（2:0）×1.5
- 突入要害区不加分，也不会提前结束对局；比分按双方剩余飞机数确定。
- 初始 ELO 1500，K = 32
- 默认注册 `builtin_grind` 和 `builtin_random` 两个陪练基线；已有数据库也可能保留旧的 `builtin_chaser`。内置陪练默认不出现在排行榜上。
- ACMI 录制器可用时会生成 `.acmi` 轨迹，在「对战记录」下载后可用
  [Tacview](https://www.tacview.net/download/en/) 打开观战；详见 `docs/windows_guide.md`

## 8. 可复用的参考实现与基线（来源与取舍）

| 来源 | 内容 | 取舍 |
|------|------|------|
| `backend/players/examples/bt_demo/` | 纯标准库行为树（约 90 行），含 Selector/Sequence/Condition/Action | **推荐起点**；已按真实 mission 观测适配，实测能完成 2v2 并产生胜负 |
| `backend/players/examples/wall_bt/`（`demos/models/wall_bt/` 同步交付） | 上游 `bvr_actor` 的 Wall 双机战术树（横队、齐射、Skate/Banzai 脱离与再投入）的纯标准库移植，动作接口 2.0.0 | 基准对手；下载清单 `wall_bt.zip` 可直接用作本地陪练（见包内 README） |
| `backend/players/examples/bt_zip_example/` | 基于 `BasePlayer` 的多文件参考 | 仅供阅读；沙箱不保证有平台内部 `app` 包，迁移时需自行提供兼容实现。 |
| `backend/players/builtin/grind/`（`demos/models/grind/` 同步交付） | 追击 + 38 km 发射的确定性陪练 | 系统基线，下载清单 `grind.zip` 可作本地陪练 |
| `backend/players/builtin/random/` | 固定种子的随机动作基线 | 对照组；实测会被 `bt_demo` 击败，可用于验证「策略是否真的更强」 |
| 历史提交 `6e9f3be:backend/_deprecated/random_player.py` | 早期 `BasePlayer` 风格随机 Player | 接口仍兼容，可作迁移示例；未直接启用，避免与 `builtin_random` 重复 |
| `bvr_env/re2v2/wrappers/bt_actor_wrapper.py` | 上游 py_trees 风格 BT Actor 参考 | 依赖 py_trees，仅作读代码参考；提交包运行环境不保证有该依赖 |
| `refs/615-*` | 615 项目的 Go/React 代码 | 与 BVR 对战无关，**未采用** |
| 上游 `bvr_group/bvr_elo`（README 记录） | 历史联赛实现 | 当前分支已裁剪；只通过 git 历史取上述 Player 参考，未整库搬运 |

推荐先使用 `bt_demo` 和内置陪练，确认自测与上传链路后再逐步替换策略。
