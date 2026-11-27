#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 SkateGuard 3.2（selective62）生成显式参数的战术候选，不覆盖已有目录。"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "releases/SkateGuard_v3_2_0"
BASE_PACKAGE = "selective62_core"


def tree_fingerprint(folder: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(p for p in folder.rglob("*") if p.suffix in (".py", ".json") and "__pycache__" not in p.parts):
        h.update(p.relative_to(folder).as_posix().encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, help="候选名（同时用于包名前缀）")
    ap.add_argument("--dir-name", default=None, help="输出目录名（默认与 --name 相同）")
    ap.add_argument("--base", default=str(BASE))
    ap.add_argument("--base-package", default=BASE_PACKAGE,
                    help="基线内部包名（trace 基线为 selective62trace_core）")
    ap.add_argument("--output-root", default=str(ROOT / "releases/candidates"))
    ap.add_argument("--shot-head", type=int, default=56000, help="迎头(<=60°)发射距离 m")
    ap.add_argument("--shot-cross", type=int, default=50000, help="横向/未知朝向发射距离 m")
    ap.add_argument("--shot-cold", type=int, default=34000, help="背离目标发射距离 m")
    ap.add_argument("--defense-range", type=int, default=45000)
    ap.add_argument("--defense-ttc", type=float, default=45.0)
    ap.add_argument("--urgent-range", type=int, default=32000)
    ap.add_argument("--hold", type=float, default=8.0)
    ap.add_argument("--support-s", type=float, default=35.0, help="发射后 CRANK 支援持续时间")
    ap.add_argument("--interval", type=float, default=45.0, help="同目标发射间隔 s")
    ap.add_argument("--max-air", type=int, default=2, help="同目标在空导弹上限")
    ap.add_argument("--dor", type=int, default=45000)
    ap.add_argument("--mrr", type=int, default=50000)
    ap.add_argument("--out-min", type=float, default=20.0)
    ap.add_argument("--out-max", type=float, default=55.0)
    args = ap.parse_args()

    base = Path(args.base)
    dst = Path(args.output_root) / (args.dir_name or args.name)
    if dst.exists():
        raise SystemExit(f"拒绝覆盖已有目录：{dst}")
    shutil.copytree(base, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    package = f"{args.name}_core"
    (dst / args.base_package).rename(dst / package)
    entry = dst / "player.py"
    entry.write_text(entry.read_text(encoding="utf-8").replace(args.base_package, package), encoding="utf-8")

    adaptive = dst / package / "adaptive.py"
    text = adaptive.read_text(encoding="utf-8")
    old = "        limit = 35000 if self.is_cold(track,pid) else (62000 if aspect is not None and aspect <= 60 else 54000)"
    new = (f"        limit = {args.shot_cold} if self.is_cold(track,pid) else "
           f"({args.shot_head} if aspect is not None and aspect <= 60 else {args.shot_cross})")
    if old not in text:
        raise SystemExit("未找到 shot_window 距离行，基线可能已变化")
    text = text.replace(old, new)
    old_support = "self.time-m.launch_time < 35"
    if old_support in text:
        text = text.replace(old_support, f"self.time-m.launch_time < {args.support_s:g}")
    adaptive.write_text(text, encoding="utf-8")

    settings = dst / package / "settings.py"
    settings.write_text(
        "SETTINGS = {'agent': {'defense': True, 'defense_hold_s': %g, 'dynamic_launch': False, "
        "'threat_range_m': %d, 'threat_ttc_s': %g, 'urgent_range_m': %d}, "
        "'wall': {'dor_m': %d, 'mrr_m': %d, 'out_min_s': %g, 'out_max_s': %g, "
        "'out_policy': 'skate', 'skate_shot_range_m': 70000, "
        "'same_target_interval_s': %g, 'max_in_air_per_target': %d}}\n" % (
            args.hold, args.defense_range, args.defense_ttc, args.urgent_range,
            args.dor, args.mrr, args.out_min, args.out_max, args.interval, args.max_air),
        encoding="utf-8")

    manifest = {
        "candidate": args.name,
        "base": str(base),
        "base_source_fingerprint": tree_fingerprint(base),
        "candidate_source_fingerprint": tree_fingerprint(dst),
        "parameters": {k: v for k, v in vars(args).items() if k not in ("name", "base", "output_root")},
        "note": "Tactical ablation built from 3.2 selective62; evaluate red/blue against fixed opponents.",
    }
    (dst / "CANDIDATE_MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(dst)
    print("fingerprint:", manifest["candidate_source_fingerprint"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
