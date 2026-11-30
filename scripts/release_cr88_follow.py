"""Freeze the follow62 experiment only after its complete comparison is approved."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]


def main():
    dst=ROOT/'releases/SkateGuard_v3_16_0';src=ROOT/'experiments/cr88/follow62'
    shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'follow62_core').rename(dst/'follow316_core')
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('follow62_core','follow316_core'),encoding='utf-8')
    (dst/'README.md').write_text('''# SkateGuard 3.16.0 / proposed CR8.8

Standard-library Player entry point: player.py.

Compared with CR8.7 /3.15.0, only the hot head-on follow-up range changes
from54km to62km. Existing base weapon legality still applies. First-shot,
cold/crossing aspect, own-radar, off-nose,45s distant interval,35s support,
60km/60s defense, coverage reservations and response revision are unchanged.

This is a platform-trial candidate, not measured platform improvement.
Full same-condition local results, all failed experiments and limitations:
reports/CR88_RELEASE_REVIEW.md in the repository.
''',encoding='utf-8')
    (dst/'PROVENANCE.md').write_text('''# Provenance

Parent: releases/SkateGuard_v3_15_0. Only behavioral source difference is
focus.py FOLLOW=54000 -> FOLLOW=62000, plus unique package namespace.
Evaluated source: experiments/cr88/follow62; frozen source identity audited.
No code from the failed support48, defense48/54, close-skate or single-cover
experiments is included. Original release sources and archives preserved.
''',encoding='utf-8')
    print(dst)


if __name__=='__main__':main()
