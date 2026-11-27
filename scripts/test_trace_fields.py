#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""trace 候选回归测试：

1) 候选与 3.2 基线在相同观测序列下产生完全相同的动作（日志修复不影响策略行为）；
2) 候选事件/决策带 frame，phase 事件带 jets；
3) 同一测试在旧基线上能检出缺失（证明测试能抓住修复前的问题）。
"""
import copy
import importlib.util
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "releases/SkateGuard_v3_2_0/player.py"
CANDIDATE = Path(os.environ.get("BVR_TRACE_AGENT", str(ROOT / "releases/SkateGuard_v3_2_0_trace/player.py"))).resolve()


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fixture(side: str = "red"):
    enemy = "blue" if side == "red" else "red"
    jets = {}
    for i in (1, 2):
        targets = {f"{enemy}_{j}": dict(target_latitude=48.8 + j * 0.03, target_longitude=2.5,
                                        target_altitude=9000, target_heading=270, target_speed=300)
                   for j in (1, 2)}
        jets[f"{side}_{i}"] = dict(entity_type="fighter", is_alive=1,
                                   pos=dict(latitude=48.8 + i * 0.03, longitude=2.0, altitude=9000),
                                   att=dict(heading=90), speed=300,
                                   weapons={"fox3": {"count": 4}}, targets=targets)
    raw = {side: jets, enemy: {}, "time": 100}
    observation = {
        n: dict(agent_flag=side, agent_done=False,
                obs=dict(raw=raw, self=p,
                         targets=[{"name": t, "range_m": 35000} for t in p["targets"]]))
        for n, p in jets.items()
    }
    return raw, observation


def run(module, steps: int = 4):
    raw, obs = fixture()
    player = module.Player()
    player.reset(side="red", platforms=["red_1", "red_2"])
    actions, decisions, events = [], [], []
    for i in range(steps):
        raw["time"] = 100 + i
        actions.append(copy.deepcopy(player.step(obs)))
        decisions.extend(copy.deepcopy(getattr(player, "last_decisions", [])))
        events.extend(copy.deepcopy(getattr(player, "last_events", [])))
    return actions, decisions, events


class TraceFields(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = load(BASELINE, "_trace_baseline")
        cls.candidate = load(CANDIDATE, "_trace_candidate")
        cls.actions_base, cls.dec_base, cls.ev_base = run(cls.baseline)
        cls.actions_cand, cls.dec_cand, cls.ev_cand = run(cls.candidate)

    def test_candidate_actions_match_baseline(self):
        self.assertEqual(self.actions_base, self.actions_cand,
                         "日志字段修复改变了动作序列，必须回退")

    def test_candidate_decisions_have_frame(self):
        self.assertGreater(len(self.dec_cand), 0)
        for d in self.dec_cand:
            self.assertIn("frame", d, f"decision 缺 frame: {d}")
            self.assertIsInstance(d["frame"], int)
            self.assertGreaterEqual(d["frame"], 0)
        self.assertEqual(sorted({d["frame"] for d in self.dec_cand}), [0, 1, 2, 3],
                         "frame 应与 Player.step 的 0 基序号一致")

    def test_candidate_phase_events_have_jets(self):
        phases = [e for e in self.ev_cand if e.get("event") == "phase"]
        self.assertGreater(len(phases), 0)
        for e in phases:
            self.assertIn("jets", e, f"phase 事件缺 jets: {e}")
            self.assertEqual(sorted(e["jets"]), ["red_1", "red_2"])

    def test_candidate_events_have_frame(self):
        for e in self.ev_cand:
            self.assertIn("frame", e, f"event 缺 frame: {e}")
            self.assertIsInstance(e["frame"], int)

    def test_old_baseline_lacks_fields_detected(self):
        # 旧实现应被同一断言判为缺失：证明回归测试能检出修复前状态。
        missing_dec = [d for d in self.dec_base if "frame" not in d]
        missing_ev = [e for e in self.ev_base if "frame" not in e]
        phases = [e for e in self.ev_base if e.get("event") == "phase"]
        self.assertTrue(missing_dec, "基线 decision 意外包含 frame，样例失效")
        self.assertTrue(missing_ev, "基线 event 意外包含 frame，样例失效")
        self.assertTrue(all("jets" not in e for e in phases), "基线 phase 意外包含 jets，样例失效")


if __name__ == "__main__":
    unittest.main()
