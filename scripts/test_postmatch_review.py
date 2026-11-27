#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复盘工具回归测试：合成故障样例必须被检出，正常样例不得误报动作/时间错误。"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "scripts/testdata/postmatch_synthetic"


def load_review():
    spec = importlib.util.spec_from_file_location("postmatch_review", ROOT / "scripts/postmatch_review.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class SyntheticFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load_review()
        cls.matches, cls.notes = cls.m.load_experiment(FIXTURE)
        cls.f = cls.m.Findings()
        for match in cls.matches:
            cls.m.check_match(match, cls.f, FIXTURE, "python scripts/postmatch_review.py --experiment <fixture>")
        cls.dupes = cls.m.check_duplicates(cls.matches, cls.f, FIXTURE,
                                          "python scripts/postmatch_review.py --experiment <fixture>")
        cls.summary = cls.m.summary(cls.matches, cls.dupes, cls.notes)
        cls.codes = {x.code for x in cls.f.items}

    def test_expected_defects_detected(self):
        expected = {
            "PM-ACT-001",  # maneuver=12
            "PM-ACT-002",  # launch target_select=10
            "PM-ACT-004",  # decision launch, action not launching
            "PM-ACT-006",  # target index maps to different name
            "PM-TIME-001",  # time went backwards
            "PM-TIME-002",  # duplicate time blocks
            "PM-DUP-001",  # duplicate decisions in one frame
            "PM-DEF-001",  # launch while defending
            "PM-LOG-001",  # phase event missing reason
            "PM-ERR-001",  # missing result.json
            "PM-ERR-003",  # console traceback
            "PM-DUP-002",  # duplicate trajectory 000/002
        }
        missing = expected - self.codes
        self.assertFalse(missing, f"未检出：{sorted(missing)}；实际：{sorted(self.codes)}")

    def test_clean_matches_have_no_action_or_time_defects(self):
        clean = {"000_syn_red", "002_syn_red"}
        bad = [x for x in self.f.items
               if x.code in {"PM-ACT-001", "PM-ACT-002", "PM-TIME-001", "PM-ERR-001", "PM-DEF-001"}
               and x.match in clean]
        self.assertEqual(bad, [], f"正常样例误报：{[b.to_dict() for b in bad]}")

    def test_categories_and_missing_evidence(self):
        by_code = {}
        for x in self.f.items:
            by_code.setdefault(x.code, set()).add(x.category)
        self.assertIn(self.m.CAT_CONFIRMED, by_code["PM-ACT-001"])
        self.assertIn(self.m.CAT_CONFIRMED, by_code["PM-ERR-001"])
        self.assertIn(self.m.CAT_MISSING, by_code["PM-MISS-004"])
        self.assertIn(self.m.CAT_MISSING, by_code["PM-MISS-005"])
        self.assertIn(self.m.CAT_HYPOTHESIS, by_code["PM-DUP-002"])

    def test_every_finding_has_evidence_and_check(self):
        for x in self.f.items:
            self.assertTrue(x.evidence, f"{x.code} 缺少证据路径")
            self.assertTrue(x.check, f"{x.code} 缺少检查命令")
            self.assertTrue(x.fact, f"{x.code} 缺少事实描述")
            self.assertTrue(x.conclusion, f"{x.code} 缺少结论")
            self.assertTrue(x.finding_id.startswith("F"))

    def test_summary_counts_errors_separately(self):
        self.assertEqual(self.summary["planned"], 3)
        self.assertEqual(self.summary["errors"], 1)
        self.assertEqual(self.summary["win"], 2)
        groups = list(self.summary["duplicate_groups"].values())
        self.assertTrue(any("000_syn_red" in g and "002_syn_red" in g for g in groups))

    def test_written_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            jp, rp = self.m.write_outputs(FIXTURE, Path(tmp), self.f, self.summary, [], self.notes, None, None)
            payload = json.loads(jp.read_text(encoding="utf-8"))
            self.assertGreater(len(payload["findings"]), 0)
            text = rp.read_text(encoding="utf-8")
            for section in ("## 已确认问题", "## 待验证假设", "## 缺失证据", "## 汇总"):
                self.assertIn(section, text)
            self.assertIn("帧 缺失", text)

    def test_cli_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            proc = subprocess.run([sys.executable, str(ROOT / "scripts/postmatch_review.py"),
                                   "--experiment", str(FIXTURE), "--out", str(out)],
                                  capture_output=True, text=True, timeout=120,
                                  encoding="utf-8", errors="replace",
                                  env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue((out / "findings.json").exists())
            self.assertTrue((out / "report.md").exists())


if __name__ == "__main__":
    unittest.main()
