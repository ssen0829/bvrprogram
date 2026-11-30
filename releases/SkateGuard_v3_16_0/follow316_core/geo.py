"""动作接口 2.0.0 常量与几何工具(纯标准库)。

逐项取自 ``bvr_env.re2v2.utils``(``constant`` / ``maneuver_presets`` / ``maneuver_geometry`` / ``util``),
只保留 Wall 用到的部分, 让提交包不依赖 ``bvr_env``。约定: 航向为真北顺时针(deg), 多边形顶点为 (lon, lat)。
"""

from __future__ import annotations

import math
from enum import IntEnum
from typing import Optional, Sequence, Tuple


class ManeuverType(IntEnum):
    """预设机动; 枚举值即动作 ID。"""

    DIRECT_APPROACH = 0
    FAST_APPROACH = 1
    OFFSET_APPROACH = 2
    CRANK_SUPPORT = 3
    BEAM_DEFEND = 4
    EXTEND = 5
    DESCEND_ACCELERATE = 6
    CLIMB_POSITION = 7
    REJOIN = 8
    ZONE_RESET = 9


class ManeuverDirection(IntEnum):
    AUTO = 0
    LEFT = 1
    RIGHT = 2


LAUNCH_NONE = 0
LAUNCH_AUTO = 1

#: 偏置类预设相对目标方位的偏置角(``MANEUVER_PRESETS[...].offset_deg``; 其余预设为 0)
PRESET_OFFSET_DEG = {
    ManeuverType.OFFSET_APPROACH: 30.0,
    ManeuverType.CRANK_SUPPORT: 45.0,
    ManeuverType.BEAM_DEFEND: 90.0,
}

#: 任务空域顶点 (lon, lat)(``Config.MISSION_AREA``)
MISSION_AREA = [
    (0.9816, 49.22296),
    (3.72805, 49.21032),
    (3.71879, 48.49034),
    (0.9816, 48.50196),
]
PLATFORMS_PER_SIDE = 2          # Config.PLATFROM_NUM_OF_ONE_SIDE
MISSILES_PER_PLATFORM = 4       # Config.MISSILE_NUM_PER_PLATFORM

EARTH_RADIUS_M = 6371000.0


def normalize_heading(deg: float) -> float:
    """归一化到 [0, 360)。"""
    value = math.fmod(float(deg), 360.0)
    if value < 0.0:
        value += 360.0
    if value >= 360.0 or value == 0.0:
        value = 0.0
    return value


def signed_angle_diff(a: float, b: float) -> float:
    """a - b 归一化到 [-180, 180)。正值表示 a 位于 b 的顺时针(右)侧。"""
    return (float(a) - float(b) + 180.0) % 360.0 - 180.0


def turn_angle(from_heading: float, to_heading: float, direction: ManeuverDirection) -> float:
    """沿指定方向(LEFT 逆时针 / RIGHT 顺时针)从 from 转到 to 的角度, [0, 360)。"""
    if direction == ManeuverDirection.RIGHT:
        return (float(to_heading) - float(from_heading)) % 360.0
    if direction == ManeuverDirection.LEFT:
        return (float(from_heading) - float(to_heading)) % 360.0
    raise ValueError(f"turn_angle needs LEFT or RIGHT, got {direction!r}")


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def bearing_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """点1 到点2 的大圆初始方位, [0, 360)。"""
    p1, l1, p2, l2 = map(math.radians, (lat1, lon1, lat2, lon2))
    dlon = l2 - l1
    y = math.sin(dlon) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dlon)
    return normalize_heading((math.degrees(math.atan2(y, x)) + 360) % 360)


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Haversine 距离(m)。"""
    lon1, lat1, lon2, lat2 = map(math.radians, (lon1, lat1, lon2, lat2))
    a = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * math.asin(math.sqrt(a)) * 6371000


def destination(lat: float, lon: float, bearing: float, distance: float) -> Tuple[float, float]:
    """从 (lat, lon) 沿 bearing 前进 distance 后的 (lat, lon), 球面公式。"""
    if distance == 0.0:
        return float(lat), float(lon)
    delta = float(distance) / EARTH_RADIUS_M
    theta = math.radians(bearing)
    phi1, lam1 = math.radians(lat), math.radians(lon)
    sin_phi2 = math.sin(phi1) * math.cos(delta) + math.cos(phi1) * math.sin(delta) * math.cos(theta)
    phi2 = math.asin(clamp(sin_phi2, -1.0, 1.0))
    lam2 = lam1 + math.atan2(math.sin(theta) * math.sin(delta) * math.cos(phi1),
                             math.cos(delta) - math.sin(phi1) * math.sin(phi2))
    return math.degrees(phi2), (math.degrees(lam2) + 540.0) % 360.0 - 180.0


def to_local(lat: float, lon: float, ref_lat: float, ref_lon: float) -> Tuple[float, float]:
    """(lat, lon) 相对参考点的局部平面坐标 (east, north), m。"""
    north = math.radians(lat - ref_lat) * EARTH_RADIUS_M
    east = math.radians(lon - ref_lon) * EARTH_RADIUS_M * math.cos(math.radians(ref_lat))
    return east, north


def point_in_polygon(lat: float, lon: float, polygon_lonlat: Sequence[Tuple[float, float]]) -> bool:
    """射线法(与 ``util.is_point_in_rectangle`` 相同)。"""
    x, y, inside, n = lon, lat, False, len(polygon_lonlat)
    for i in range(n):
        x1, y1 = polygon_lonlat[i]
        x2, y2 = polygon_lonlat[(i + 1) % n]
        if min(y1, y2) < y <= max(y1, y2):
            if x <= (y - y1) * (x2 - x1) / (y2 - y1) + x1:
                inside = not inside
    return inside


def time_to_boundary(lat: float, lon: float, heading: float, speed: float,
                     polygon_lonlat: Sequence[Tuple[float, float]]) -> Optional[float]:
    """沿给定航向直线飞到多边形边界的时间(s); 已在区域外为 None, 射线不相交为 inf。"""
    if not point_in_polygon(lat, lon, polygon_lonlat):
        return None
    dx, dy = math.sin(math.radians(heading)), math.cos(math.radians(heading))
    pts = [to_local(p_lat, p_lon, lat, lon) for p_lon, p_lat in polygon_lonlat]
    best = math.inf
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        ex, ey = x2 - x1, y2 - y1
        denom = dx * ey - dy * ex
        if abs(denom) < 1e-12:
            continue
        s = (x1 * ey - y1 * ex) / denom
        t = (x1 * dy - y1 * dx) / denom
        if s >= 0.0 and 0.0 <= t <= 1.0:
            best = min(best, s)
    if math.isinf(best):
        return math.inf
    return best / max(float(speed), 1.0)
