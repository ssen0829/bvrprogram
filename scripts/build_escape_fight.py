#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the escape_fight candidate: v3.3 (1.0) + fight-recommit phase fix.

Refuses to run if the target directory already exists (never overwrites).
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "releases" / "SkateGuard_v3_3_0"
DST = ROOT / "releases" / "candidates" / "escape_fight"
OLD_PKG = "v33_core"
NEW_PKG = "escape_fight_core"


def tree_fingerprint(folder: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(p for p in folder.rglob("*")
                    if p.suffix in (".py", ".json") and "__pycache__" not in p.parts):
        h.update(p.relative_to(folder).as_posix().encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def patch_flight(text: str) -> str:
    # 1) reset(): add fight-recommit state
    old = """        self.memory: Dict[str, _JetMemory] = {}
        self.events: List[Dict[str, Any]] = []
        self.decisions: List[Dict[str, Any]] = []"""
    new = """        self.memory: Dict[str, _JetMemory] = {}
        self.events: List[Dict[str, Any]] = []
        self.decisions: List[Dict[str, Any]] = []
        self._fight_recommit = False          # 脱离失败后的战斗再投入: 不再因 inside DOR 中止"""
    assert old in text, "reset anchor not found"
    text = text.replace(old, new)

    # 2) _set_phase(): clear the flag when entering OUT
    old = """        self._event("phase", frm=self.phase.value, to=phase.value, reason=reason,
                    out_type=self.out_type.value if self.out_type else None,
                    jets=sorted(self.jets))
        self.phase, self.phase_since = phase, self.time"""
    new = """        self._event("phase", frm=self.phase.value, to=phase.value, reason=reason,
                    out_type=self.out_type.value if self.out_type else None,
                    jets=sorted(self.jets))
        if phase == FlightPhase.OUT:
            self._fight_recommit = False
        self.phase, self.phase_since = phase, self.time"""
    assert old in text, "_set_phase anchor not found"
    text = text.replace(old, new)

    # 3) _enter_commit(): clear the flag (defensive, keeps state clean)
    old = """    def _enter_commit(self, reason: str) -> None:
        self.out_type = self._pick_out_type()
        self.cycle_shots, self.volley_start = {}, None
        self._update_sort(force=True)
        self._set_phase(FlightPhase.COMMIT, reason)"""
    new = """    def _enter_commit(self, reason: str) -> None:
        self.out_type = self._pick_out_type()
        self.cycle_shots, self.volley_start = {}, None
        self._fight_recommit = False
        self._update_sort(force=True)
        self._set_phase(FlightPhase.COMMIT, reason)"""
    assert old in text, "_enter_commit anchor not found"
    text = text.replace(old, new)

    # 4) OUT exit: escape timed out while the threat is still inside MRR -> fight
    old = """            elif age >= cfg.out_max_s:
                self._set_phase(P.RECOMMIT, "out time limit")
            elif all(self._bounded(pid) for pid in self.jets):
                self._set_phase(P.RECOMMIT, "boxed in by the boundary")"""
    new = """            elif age >= cfg.out_max_s:
                now = self.threat_range()
                if now is not None and now < cfg.mrr_m:
                    self._fight_recommit = True
                    self._set_phase(P.RECOMMIT,
                                    f"out time limit, threat still at {_km(now)} km: recommit to fight")
                else:
                    self._set_phase(P.RECOMMIT, "out time limit")
            elif all(self._bounded(pid) for pid in self.jets):
                self._fight_recommit = True
                self._set_phase(P.RECOMMIT, "boxed in by the boundary")"""
    assert old in text, "OUT exit anchor not found"
    text = text.replace(old, new)

    # 5) RECOMMIT abort: skip the inside-DOR abort when this recommit is a fight
    old = """        elif phase == P.RECOMMIT:
            if inside and age >= cfg.abort_cooldown_s:
                self._set_phase(P.OUT, f"{_km(threat)} km: inside {self._out_label()} while recommitting")"""
    new = """        elif phase == P.RECOMMIT:
            if inside and age >= cfg.abort_cooldown_s and not self._fight_recommit:
                self._set_phase(P.OUT, f"{_km(threat)} km: inside {self._out_label()} while recommitting")"""
    assert old in text, "RECOMMIT abort anchor not found"
    text = text.replace(old, new)

    # 6) module docstring: document the new edge
    old = "    OUT ──≥ out_min_s 且(推算 R ≥ MRR、≥ out_max_s 或两机都受边界限制)──► RECOMMIT ──两机都看到敌机──► COMMIT"
    new = ("    OUT ──≥ out_min_s 且(推算 R ≥ MRR、≥ out_max_s 或两机都受边界限制)──► RECOMMIT ──两机都看到敌机──► COMMIT\n"
           "    OUT 满 out_max_s 时威胁仍在 MRR 内(脱离失败): RECOMMIT 不再因 inside DOR 中止, 转身交战")
    assert old in text, "docstring anchor not found"
    text = text.replace(old, new)
    return text


def main() -> int:
    if DST.exists():
        print(f"拒绝覆盖已有目录：{DST}", file=sys.stderr)
        return 2
    shutil.copytree(SRC, DST, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    (DST / OLD_PKG).rename(DST / NEW_PKG)
    entry = DST / "player.py"
    entry.write_text(entry.read_text(encoding="utf-8").replace(OLD_PKG, NEW_PKG),
                     encoding="utf-8")
    flight = DST / NEW_PKG / "flight.py"
    flight.write_text(patch_flight(flight.read_text(encoding="utf-8")), encoding="utf-8")

    (DST / "CANDIDATE.md").write_text(
        "# escape_fight 候选\n\n"
        "基于 `releases/SkateGuard_v3_3_0/`（平台「天穹战机1.0」，46 场外战 32 胜 9 平 5 负，净 +276.27）。\n"
        "唯一改动是 WallFlight 相位机（`flight.py`），战术参数与 1.0 完全相同。\n\n"
        "## 动机（平台证据）\n\n"
        "- CR7.6（v3.2 同源相位机）对 `v`：执红 5 胜、执蓝 5 负。2133 局蓝方幸存者 344 s 进入 OUT，"
        "因威胁距离卡在 DOR(45 km) 以内、MRR(50 km) 以外，OUT→RECOMMIT→中止→OUT 循环，"
        "310 s 后一弹未发，470 s 左右被击落。\n"
        "- 本地日志同样存在 OUT↔RECOMMIT 循环（每个 12 局实验 1-3 场）。\n\n"
        "## 改动\n\n"
        "- OUT 满 `out_max_s` 时，若威胁仍在 `mrr_m` 内（脱离失败），进入“战斗再投入”："
        "RECOMMIT 不再因为 inside DOR 而中止回 OUT，转而转身交战（重新获得航迹后 COMMIT）。\n"
        "- 被边界困住（boxed in）的再投入同样按战斗处理。\n"
        "- 进入 OUT / COMMIT 时清除该标记，正常逃脱路径行为不变。\n\n"
        "## 验证\n\n"
        "- `scripts/test_escape_fight.py`：相位机单元测试（含 2133 型卡死复现）。\n"
        "- 12 局固定对手套件 + 与 1.0 的直接红蓝对照 + `postmatch_review`。\n"
        "- 平台效应未验证；上传前先小样本。\n",
        encoding="utf-8")
    manifest = {
        "candidate": "escape_fight",
        "base": str(SRC),
        "base_source_fingerprint": tree_fingerprint(SRC),
        "candidate_source_fingerprint": tree_fingerprint(DST),
        "changes": ["flight.py: fight-recommit phase fix only"],
        "note": "Platform-evidence-driven phase fix on top of 1.0; parameters identical to 1.0.",
    }
    (DST / "CANDIDATE_MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(DST)
    print("fingerprint:", manifest["candidate_source_fingerprint"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
