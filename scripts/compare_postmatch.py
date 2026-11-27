#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""比较两次复盘结果（修复前/后）：逐场结果、汇总、发现代码变化。

用法：
  python scripts/compare_postmatch.py --baseline <exp>/postmatch/findings.json \
                                      --candidate <exp2>/postmatch/findings.json
  ... --out reports/postmatch_compare.md
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def match_key(row: dict) -> str:
    return f"{row.get('opponent')}/{row.get('side')}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    b = load(Path(args.baseline))
    c = load(Path(args.candidate))
    bs, cs = b["summary"], c["summary"]

    lines = ["# 修复前后对照", ""]
    lines.append("## 汇总")
    lines.append("")
    lines.append("| 指标 | 基线 | 候选 |")
    lines.append("|---|---|---|")
    for key, label in [("planned", "计划局数"), ("actual", "实际运行"), ("valid", "有效局"),
                       ("errors", "错误局"), ("win", "胜"), ("draw", "平"), ("loss", "负"),
                       ("self_play", "自对局")]:
        lines.append(f"| {label} | {bs.get(key)} | {cs.get(key)} |")
    lines.append("")

    bm = {match_key(r): r for r in bs.get("matches", [])}
    cm = {match_key(r): r for r in cs.get("matches", [])}
    keys = sorted(set(bm) | set(cm))
    lines.append("## 逐场")
    lines.append("")
    lines.append("| 对局 | 基线阵营/结果 | 候选阵营/结果 | 红余/蓝余（基线→候选） |")
    lines.append("|---|---|---|---|")
    for key in keys:
        br = bm.get(key, {})
        cr = cm.get(key, {})
        lines.append(
            f"| {key} | {br.get('side','-')}/{br.get('outcome','-')} | "
            f"{cr.get('side','-')}/{cr.get('outcome','-')} | "
            f"{br.get('red_remaining','-')}/{br.get('blue_remaining','-')} → "
            f"{cr.get('red_remaining','-')}/{cr.get('blue_remaining','-')} |")
    lines.append("")

    def counts(payload):
        return Counter((f["code"], f["category"], f["severity"]) for f in payload.get("findings", []))

    bc, cc = counts(b), counts(c)
    codes = sorted({k[0] for k in set(bc) | set(cc)})
    lines.append("## 发现代码变化")
    lines.append("")
    lines.append("| 代码 | 基线 | 候选 | 变化 |")
    lines.append("|---|---|---|---|")
    for code in codes:
        bn = sum(v for (k, _, _), v in bc.items() if k == code)
        cn = sum(v for (k, _, _), v in cc.items() if k == code)
        change = "消除" if bn and not cn else "新增" if cn and not bn else "持平" if bn == cn else f"{bn}→{cn}"
        lines.append(f"| {code} | {bn} | {cn} | {change} |")
    lines.append("")
    lines.append("## 分类计数")
    lines.append("")
    lines.append("| 分类 | 基线 | 候选 |")
    lines.append("|---|---|---|")
    for cat in ("confirmed_problem", "hypothesis", "missing_evidence"):
        lines.append(f"| {cat} | {sum(v for (_, k, _), v in bc.items() if k == cat)} | "
                     f"{sum(v for (_, k, _), v in cc.items() if k == cat)} |")
    lines.append("")
    lines.append("## 合约自检")
    lines.append("")
    bchecks = {x["check"]: x["status"] for x in b.get("contract_checks", [])}
    cchecks = {x["check"]: x["status"] for x in c.get("contract_checks", [])}
    lines.append("| 检查 | 基线 | 候选 |")
    lines.append("|---|---|---|")
    for name in sorted(set(bchecks) | set(cchecks)):
        lines.append(f"| {name} | {bchecks.get(name, '-')} | {cchecks.get(name, '-')} |")
    lines.append("")
    lines.append("> 说明：本地评估不产生平台 ELO；候选与基线使用相同对手、场景、端口区间和红蓝安排。")

    text = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"已写入 {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
