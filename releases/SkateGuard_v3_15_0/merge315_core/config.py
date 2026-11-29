"""Wall 战术的决策参数(人工可调)。

距离单位 m, 时间单位 s, 角度 deg。BVR 时间线术语见 ``docs/refs/BMS_mission18.md`` §18.5–18.6:

* TR  (Transition Range): Skate 的最晚发射距离, 发射后导弹能在 DOR 之前转主动。
* DOR (Desired Out Range): Skate 的脱离距离, 脱离可规避敌方首发并保留再投入的距离。
* MSR (Minimum Shot Range): Short Skate 的最晚发射距离。
* MAR (Minimum Abort Range): 最小脱离距离, 任何阶段内对非冷态敌机都不得再近于此。
* DR  (Decision Range): Banzai 发射后侧切 15 s, 仍在 DR 内被锁定则脱离; DOR = DR + 脱离与再投入期间的接近量,
  因此 MAR ≤ DR ≤ DOR。
* MRR (Minimum Recommit Range): 脱离后估计距离大于此值才重新投入。

默认值按本场景 AFSIM fox3 的实测运动学标定(对出生点附近盘旋、不接近的目标): 导弹速度先升到约 1400 m/s
再衰减, 降到约 400 m/s 时结束(发射后 60–87 s), 期间只飞行约 55–65 km。实测 127–135 km 发射全部在距目标
30–63 km 处失速, 70–75 km 发射在 2.7–16 km 处, 52–55 km 发射 4 发 1 中, 44–50 km 发射全部命中。
因此 TR 取 48 km: 齐射后约 39 s 导弹转主动, 其间支援 crank 接近约 9 km, 转主动时距离 37–39 km, 仍在
DOR(36 km)之外; 其余距离保持 MAR ≤ DR ≤ DOR < Banzai < MSR < TR ≤ MRR。
"""

from __future__ import annotations

from dataclasses import dataclass, fields
from enum import Enum
from typing import Any, Mapping, Optional


class OutType(str, Enum):
    """每次投入前由长机决定的脱离方式(BMS §18.5)。"""

    SKATE = "skate"              # 先射后撤: TR 内发射, 支援到导弹转主动或 DOR 后脱离
    SHORT_SKATE = "short_skate"  # 先射后撤(更近): MSR 内发射, 支援到转主动或 MAR 后脱离
    BANZAI = "banzai"            # 先射后判: DR 之前发射, 双机反向侧切, 未被锁定则继续压迫


class OutPolicy(str, Enum):
    """脱离方式的选择策略。ADAPTIVE: 我方数量占优时 BANZAI, 否则 SKATE。"""

    ADAPTIVE = "adaptive"
    SKATE = "skate"
    SHORT_SKATE = "short_skate"
    BANZAI = "banzai"


@dataclass(frozen=True)
class WallConfig:
    """Wall 战术的全部决策阈值。两架僚机共享同一份配置(见 ``WallFlight``)。"""

    # ---------------------------------------------------------------- 编队(横队)
    spacing_target_m: float = 8000.0      # 期望横向间隔(战术横队 5-10 km)
    spacing_min_m: float = 5000.0         # 小于该间隔时双机向外偏置
    spacing_max_m: float = 10000.0        # 大于该间隔时双机向内偏置
    align_tolerance_m: float = 2000.0     # 时间线前后差(到各自目标的距离差)在此范围内视为对齐
    align_crank_m: float = 8000.0         # 领先超过该值时用 45° 偏置(而非 30°)减慢接近
    formation_dwell_s: float = 8.0        # 编队保持机动的最短保持时间, 避免反复重新进入转弯
    nose_on_margin_m: float = 3000.0      # 距分配目标不大于发射距离 + 该值时机头对准目标(导弹离轨不必再转弯)
    default_threat_bearing_deg: Optional[float] = None   # 没有航迹时的威胁方位; None: 红 90°, 蓝 270°

    # ---------------------------------------------------------------- 目标分配
    # 方位分配下, 某机在自己目标的发射点(沿当前视线距目标为发射距离处)离另一架敌机不足"脱离距离 + 该值"
    # 时视为前后纵队: 它会在发射之前先进入另一架敌机的脱离距离, 每次投入都在发射前脱离。此时双机都攻击
    # 离编队最近的敌机, 远处的一架留到下一次投入。
    trail_margin_m: float = 3000.0
    trail_hysteresis_m: float = 4000.0    # 已判为纵队时, 余量超过 trail_margin_m + 该值才恢复方位分配

    # ---------------------------------------------------------------- 时间线
    skate_shot_range_m: float = 48000.0         # TR
    dor_m: float = 36000.0                      # DOR
    short_skate_shot_range_m: float = 42000.0   # MSR
    mar_m: float = 26000.0                      # MAR(也是 Banzai 的脱离距离)
    banzai_shot_range_m: float = 38000.0        # Banzai 发射距离(DR 之前)
    dr_m: float = 31000.0                       # DR(侧切结束时敌机迎头且在此距离内视为被锁定)
    notch_time_s: float = 15.0                  # Banzai 侧切时间
    mrr_m: float = 48000.0                      # MRR
    out_min_s: float = 30.0                     # 脱离后至少保持的时间
    out_max_s: float = 90.0                     # 脱离后最长保持的时间(到时强制再投入)
    out_boundary_guard_s: float = 45.0          # 脱离航向在该时间内越界时改为沿边界侧切
    recommit_max_s: float = 60.0                # 再投入盲转最长时间, 到时按当前态势重新进入投入
    abort_cooldown_s: float = 10.0              # 进入投入后该时间内不因距离再次脱离(防止往复)
    launch_settle_s: float = 6.0                # 发射指令后等待导弹出现的时间(自主发射延迟 3 帧)

    # ---------------------------------------------------------------- 齐射与武器
    volley_hold_margin_m: float = 5000.0        # 领先机进入发射距离后最多再等该距离, 之后不等僚机
    volley_window_s: float = 10.0               # 一次齐射从第一发起的最长时间
    same_target_interval_s: float = 45.0        # 对同一目标两次发射的最短间隔(项目要求 >= 45 s)
    max_in_air_per_target: int = 2              # 同一目标上空中我方导弹的上限
    launch_max_off_boresight_deg: float = 55.0  # 发射时目标偏离机头的上限(雷达视场 ±60° 内, 45° crank 中也能发射)
    support_until_pitbull: bool = True          # 支援到本轮导弹全部转主动(导引头有航迹)即脱离

    # ---------------------------------------------------------------- 航迹与姿态
    hot_aspect_deg: float = 60.0      # 敌机机头与"敌机→我机"方向夹角不大于此: 迎头(Banzai 视为锁定)
    cold_aspect_deg: float = 120.0    # 夹角不小于此: 背离(冷态), 不触发距离脱离
    track_coast_s: float = 20.0       # 丢失的航迹最多按最后航向推算的时间, 之后停在推算位置
    track_forget_s: float = 120.0     # 超过该时间未见的航迹不再参与决策

    # ---------------------------------------------------------------- 策略
    out_policy: OutPolicy = OutPolicy.ADAPTIVE

    def __post_init__(self) -> None:
        if not self.spacing_min_m <= self.spacing_target_m <= self.spacing_max_m:
            raise ValueError("spacing_min_m <= spacing_target_m <= spacing_max_m is required")
        if not self.mar_m <= self.dr_m <= self.dor_m:
            raise ValueError("mar_m <= dr_m <= dor_m is required")
        if self.out_min_s > self.out_max_s:
            raise ValueError("out_min_s must not exceed out_max_s")
        if self.trail_hysteresis_m < 0.0:
            raise ValueError("trail_hysteresis_m must not be negative")
        object.__setattr__(self, "out_policy", OutPolicy(self.out_policy))

    # ------------------------------------------------------------ helpers
    def shot_range_m(self, out_type: OutType) -> float:
        """该脱离方式下的最远发射距离。"""
        return {
            OutType.SKATE: self.skate_shot_range_m,
            OutType.SHORT_SKATE: self.short_skate_shot_range_m,
            OutType.BANZAI: self.banzai_shot_range_m,
        }[OutType(out_type)]

    def out_range_m(self, out_type: OutType) -> float:
        """该脱离方式下必须脱离的距离(对非冷态敌机)。"""
        return self.dor_m if OutType(out_type) == OutType.SKATE else self.mar_m

    @classmethod
    def from_mapping(cls, values: Optional[Mapping[str, Any]] = None) -> "WallConfig":
        """从 ``tree_configs`` 一类的字典创建配置; 忽略不是配置字段的键(如 ``flight``)。"""
        names = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in (values or {}).items() if k in names})
