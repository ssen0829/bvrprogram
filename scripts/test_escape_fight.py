#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""escape_fight / shoot_through 相位机修复的单元测试。

依据平台回放 match_2133（CR7.6 蓝方卡死）构造合成状态:
单机幸存者, 威胁 42 km 迎头, OUT 满 55 s 仍未脱离到 MRR(50 km),
RECOMMIT 因 inside DOR(45 km) 反复中止 -> 永不开火。

断言: 基线(v3.3)按旧行为中止回 OUT(卡死), 修复系(escape_fight / shoot_through)
转入交战(COMMIT); 正常脱离路径两边一致。
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "releases" / "SkateGuard_v3_3_0"))
sys.path.insert(0, str(ROOT / "releases" / "candidates" / "escape_fight"))
sys.path.insert(0, str(ROOT / "releases" / "candidates" / "shoot_through"))
sys.path.insert(0, str(ROOT / "releases" / "candidates" / "fight2"))
sys.path.insert(0, str(ROOT / "releases" / "candidates" / "counter"))
sys.path.insert(0, str(ROOT / "releases" / "candidates" / "endgame"))
sys.path.insert(0, str(ROOT / "releases" / "candidates" / "endgame_v2"))
sys.path.insert(0, str(ROOT / "releases" / "candidates" / "vetokiller3"))
sys.path.insert(0, str(ROOT / "releases" / "candidates" / "cq_v6"))
sys.path.insert(0, str(ROOT / "releases" / "candidates" / "cq_v7"))

import v33_core as base_core  # noqa: E402
import v33_core.picture  # noqa: E402,F401
import v33_core.settings  # noqa: E402,F401
import escape_fight_core as fix_core  # noqa: E402
import escape_fight_core.picture  # noqa: E402,F401
import escape_fight_core.settings  # noqa: E402,F401
import shoot_through_core as shoot_core  # noqa: E402
import shoot_through_core.picture  # noqa: E402,F401
import shoot_through_core.settings  # noqa: E402,F401
import fight2_core  # noqa: E402,F401
import fight2_core.picture  # noqa: E402,F401
import fight2_core.settings  # noqa: E402,F401
import counter_core  # noqa: E402,F401
import counter_core.picture  # noqa: E402,F401
import counter_core.settings  # noqa: E402,F401
import endgame_core  # noqa: E402,F401
import endgame_core.picture  # noqa: E402,F401
import endgame_core.settings  # noqa: E402,F401
import endgame_v2_core  # noqa: E402,F401
import endgame_v2_core.picture  # noqa: E402,F401
import endgame_v2_core.settings  # noqa: E402,F401
import vetokiller3_core  # noqa: E402,F401
import vetokiller3_core.picture  # noqa: E402,F401
import vetokiller3_core.settings  # noqa: E402,F401
import cq_v6_core  # noqa: E402,F401
import cq_v6_core.picture  # noqa: E402,F401
import cq_v6_core.settings  # noqa: E402,F401
import cq_v7_core  # noqa: E402,F401
import cq_v7_core.picture  # noqa: E402,F401
import cq_v7_core.settings  # noqa: E402,F401

BASE_PKG = base_core
# 战斗再投入修复(OUT 超时 -> 战斗再投入); 再投入期内的 inside 中止仍保留
FIX_PKGS = (fix_core, shoot_core)
# fight2/counter/endgame/vetokiller3/cq_v6/cq_v7: 在 FIX_PKGS 基础上, 再投入期内的 inside 中止只对无弹飞机生效
FIGHT2_PKGS = (fight2_core, counter_core, endgame_core, endgame_v2_core, vetokiller3_core, cq_v6_core, cq_v7_core)

CHECKS = []


def check(name: str, fn) -> None:
    CHECKS.append((name, fn))


def build_flight(pkg, side: str = "red"):
    """按 1.0 的 SETTINGS 构造 AdaptiveFlight, 并注入单机 + 单迎头目标的状态。"""
    WallConfig = pkg.WallConfig
    SETTINGS = pkg.settings.SETTINGS
    cfg = WallConfig.from_mapping({**WallConfig().__dict__, **SETTINGS["wall"]})
    opts = pkg.AgentConfig(**SETTINGS["agent"])
    flight = pkg.AdaptiveFlight(side, cfg, opts)
    # 基础几何: 我方在 lon 2.5, 敌机在东侧, 机头指向我方(迎头)
    flight.time = 400.0
    flight.phase = pkg.FlightPhase.OUT
    flight.phase_since = 400.0 - cfg.out_max_s  # age == out_max_s
    flight.jets = {
        f"{side}_1": pkg.picture.Jet(name=f"{side}_1", number=1, lat=48.7, lon=2.5,
                                     alt=9000.0, heading=90.0, speed=280.0,
                                     track_names=("blue_1",), missiles_left=6),
    }
    track = pkg.picture.Track(name="blue_1", lat=48.7, lon=2.5 + 42.0 / 73.3, alt=9000.0,
                              heading=270.0, speed=280.0, time=400.0, seen_by=(f"{side}_1",))
    flight.tracks = {"blue_1": track}
    flight._update_geometry()
    return flight


def place_track(flight, km: float) -> None:
    """把唯一目标放到本机正东 km 处(保持迎头)。"""
    track = flight.tracks["blue_1"]
    flight.tracks["blue_1"] = type(track)(
        name="blue_1", lat=48.7, lon=2.5 + km / 73.3, alt=9000.0,
        heading=270.0, speed=280.0, time=flight.time, seen_by=("red_1",))
    flight._update_geometry()


# --------------------------------------------------------------------------- tests

def test_stall_repro():
    """2133 卡死复现: OUT 满时威胁仍在 MRR 内 -> 基线中止回 OUT, 修复转 COMMIT。"""
    for fix_pkg in FIX_PKGS:
        results = {}
        for name, pkg in (("base", BASE_PKG), ("fix", fix_pkg)):
            f = build_flight(pkg)
            f._advance_phase()
            step1 = f.phase.value
            flag = getattr(f, "_fight_recommit", None)
            f.time += 15.0                   # RECOMMIT 内 15 s, 超过 abort_cooldown_s(10)
            f._advance_phase()
            results[name] = (step1, flag, f.phase.value)
        assert results["base"][0] == "recommit" and results["base"][1] is None, results
        assert results["base"][2] == "out", f"基线应中止回 OUT(卡死), got {results['base']}"
        assert results["fix"][0] == "recommit" and results["fix"][1] is True, results
        assert results["fix"][2] == "commit", f"{fix_pkg.__name__} 应转入交战, got {results['fix']}"


def test_normal_recommit_unchanged():
    """正常脱离路径不变: OUT 满时威胁已 >= MRR -> 双方都正常再投入并交战。"""
    for fix_pkg in FIX_PKGS:
        results = {}
        for name, pkg in (("base", BASE_PKG), ("fix", fix_pkg)):
            f = build_flight(pkg)
            place_track(f, 55.0)             # 已拉开到 MRR 之外
            f._advance_phase()
            step1 = f.phase.value
            flag = getattr(f, "_fight_recommit", None)
            f.time += 5.0
            f._advance_phase()               # 不在 DOR 内, 看到敌机 -> COMMIT
            results[name] = (step1, flag, f.phase.value)
        assert results["base"] == ("recommit", None, "commit"), results
        assert results["fix"] == ("recommit", False, "commit"), results


def test_inside_abort_preserved():
    """正常再投入(威胁曾 >= MRR)且敌机在转身期压入 DOR: escape_fight 系仍中止; fight2 有弹则交战。"""
    for fix_pkg in FIX_PKGS:
        results = {}
        for name, pkg in (("base", BASE_PKG), ("fix", fix_pkg)):
            f = build_flight(pkg)
            place_track(f, 55.0)
            f._advance_phase()               # RECOMMIT(正常)
            place_track(f, 40.0)             # 敌机在再投入期间压到 40 km(inside)
            f.time += 12.0
            f._advance_phase()
            results[name] = f.phase.value
        assert results["base"] == "out" and results["fix"] == "out", results
    for fight2_pkg in FIGHT2_PKGS:
        results = {}
        for name, pkg in (("base", BASE_PKG), ("fix", fight2_pkg)):
            f = build_flight(pkg)
            place_track(f, 55.0)
            f._advance_phase()               # RECOMMIT(正常)
            place_track(f, 40.0)             # 敌机压到 40 km(inside), 我方有弹
            f.time += 12.0
            f._advance_phase()
            results[name] = f.phase.value
        assert results["base"] == "out", results
        assert results["fix"] == "commit", f"{fight2_pkg.__name__} 有弹应转身交战, got {results['fix']}"


def test_winchester_recommit_aborts():
    """无弹飞机在再投入期被压入 DOR 时所有版本都中止(维持脱离)。"""
    for fix_pkg in FIX_PKGS + FIGHT2_PKGS:
        results = {}
        for name, pkg in (("base", BASE_PKG), ("fix", fix_pkg)):
            f = build_flight(pkg)
            place_track(f, 55.0)
            f._advance_phase()               # RECOMMIT(正常)
            f.jets["red_1"].missiles_left = 0
            place_track(f, 40.0)
            f.time += 12.0
            f._advance_phase()
            results[name] = f.phase.value
        assert results["base"] == "out" and results["fix"] == "out", results


def test_boxed_in_fights():
    """被边界困住的再投入按战斗处理: 基线中止, 修复交战。"""
    for fix_pkg in FIX_PKGS:
        results = {}
        for name, pkg in (("base", BASE_PKG), ("fix", fix_pkg)):
            f = build_flight(pkg)
            f.phase_since = f.time - 30.0    # age 30: out_min(20) < age < out_max(55)
            f._bounded = lambda pid: True    # 模拟脱离与两侧侧切都越界
            f._advance_phase()
            step1 = f.phase.value
            flag = getattr(f, "_fight_recommit", None)
            f.time += 15.0
            f._advance_phase()
            results[name] = (step1, flag, f.phase.value)
        assert results["base"][0] == "recommit" and results["base"][2] == "out", results
        assert results["fix"][0] == "recommit" and results["fix"][1] is True, results
        assert results["fix"][2] == "commit", results


def test_flag_cleared_on_new_out():
    """战斗标记在重新进入 OUT 时清零, 不污染下一个脱离周期。"""
    pkg = FIX_PKGS[0]
    f = build_flight(pkg)
    f._advance_phase()                       # OUT 满 -> 战斗再投入
    assert f._fight_recommit is True
    f.time += 15.0
    f._advance_phase()                       # COMMIT
    assert f.phase.value == "commit"
    f.time += 1.0
    f._set_phase(pkg.FlightPhase.OUT, "test")
    assert f._fight_recommit is False
    f.time += 1.0
    f._enter_commit("test commit")
    assert f._fight_recommit is False


def test_winchester_stays_out():
    """无弹时 OUT 永不再投入(既有行为不变)。"""
    for name, pkg in (("base", BASE_PKG), ("fix", FIX_PKGS[0])):
        f = build_flight(pkg)
        f.jets["red_1"].missiles_left = 0
        f.time += 200.0
        f._advance_phase()
        assert f.phase.value == "out", (name, f.phase.value)


def test_endgame_press_flag():
    """终局窗口内、机数落后、有弹 -> 压迫; 其他组合为 False。"""
    f = build_flight(endgame_core)
    f.time = 700.0                            # 剩余 20 s < endgame_window 180 s
    assert f.presumed_enemies() == 2          # 单机对推定 2 架: 落后
    assert f.endgame_press() is True
    f.time = 500.0                            # 窗口未到
    assert f.endgame_press() is False
    f.time = 700.0
    f.jets["red_1"].missiles_left = 0         # winchester 不压迫
    assert f.endgame_press() is False
    f.jets["red_1"].missiles_left = 6
    f.kills = {"blue_1"}                      # 确认击杀一架后 1v1: 不落后
    assert f.presumed_enemies() == 1
    assert f.endgame_press() is False


def test_endgame_press_gates_out():
    """终局落后时 COMMIT 内的 inside-DOR 中止被跳过: 持续压迫; 窗口外行为不变。"""
    results = {}
    for name, pkg, t_now in (("base-window", endgame_core, 500.0), ("endgame", endgame_core, 700.0)):
        f = build_flight(pkg)
        f.time = t_now
        f.phase = pkg.FlightPhase.COMMIT
        f.phase_since = t_now - 15.0          # age 15 > abort_cooldown 10
        place_track(f, 40.0)                  # inside DOR(45 km)
        f._advance_phase()
        results[name] = f.phase.value
    assert results["base-window"] == "out", results
    assert results["endgame"] == "commit", results


def test_endgame_cold_limit():
    """终局压迫时对逃跑(冷态)目标放宽到 46 km; 非压迫保持 32 km。"""
    def cold_flight(pkg, t_now):
        f = build_flight(pkg)
        f.time = t_now
        f.phase = pkg.FlightPhase.COMMIT
        f.volley_start = t_now - 5.0           # 齐射已开始
        track = f.tracks["blue_1"]
        f.tracks["blue_1"] = type(track)(
            name="blue_1", lat=48.7, lon=2.5 + 40.0 / 73.3, alt=9000.0,
            heading=90.0,                      # 背离本机: 冷态
            speed=280.0, time=t_now, seen_by=("red_1",))
        f._update_geometry()
        return f
    base = cold_flight(endgame_core, 500.0)     # 窗口外
    ok, why = base.shot_window("red_1")
    assert not ok and "closing" in why, (ok, why)
    base.time = 700.0                          # 窗口内、落后、有弹 -> 压迫
    ok, why = base.shot_window("red_1")
    assert not ok and "closing" in why, (ok, why)   # 普通 endgame 不改发射限制
    v2 = cold_flight(endgame_v2_core, 700.0)
    ok, why = v2.shot_window("red_1")
    assert ok, (ok, why)


def test_counter_target():
    """制裁 counter-fire: 防御中、射手在 counter_range 内、机头可指向 -> 返回射手名; 否则 None。"""
    f = build_flight(vetokiller3_core)
    f.defending["red_1"] = (f.time + 8.0, {"shooter": "blue_1", "range_m": 45000.0})
    place_track(f, 42.0)                      # 42 km < counter_range 48 km
    assert f.counter_target("red_1") == "blue_1"
    place_track(f, 52.0)                      # 超出 counter_range
    assert f.counter_target("red_1") is None
    place_track(f, 42.0)
    f.jets["red_1"].missiles_left = 0         # winchester 不反打
    assert f.counter_target("red_1") is None
    f.jets["red_1"].missiles_left = 6
    f.defending.pop("red_1")                  # 不在防御中
    assert f.counter_target("red_1") is None
    f.defending["red_1"] = (f.time + 8.0, {"shooter": "blue_1", "range_m": 45000.0})
    f.kills = {"blue_1"}                      # 射手已确认击落
    assert f.counter_target("red_1") is None


check("counter target", test_counter_target)
check("endgame cold limit", test_endgame_cold_limit)
check("endgame press flag", test_endgame_press_flag)
check("endgame press gates OUT", test_endgame_press_gates_out)
check("2133 stall: base aborts, fix fights", test_stall_repro)
check("normal recommit unchanged", test_normal_recommit_unchanged)
check("inside abort preserved for normal recommit / fight2 armed fights", test_inside_abort_preserved)
check("winchester recommit aborts in all versions", test_winchester_recommit_aborts)
check("boxed-in recommit fights", test_boxed_in_fights)
check("fight flag cleared on new OUT/COMMIT", test_flag_cleared_on_new_out)
check("winchester stays OUT", test_winchester_stays_out)


def main() -> int:
    failures = 0
    for name, fn in CHECKS:
        try:
            fn()
            print(f"PASS  {name}")
        except Exception as e:  # noqa: BLE001
            failures += 1
            print(f"FAIL  {name}: {type(e).__name__}: {e}")
    print(f"{len(CHECKS) - failures}/{len(CHECKS)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
