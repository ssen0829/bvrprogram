"""Freeze the evaluated nearest-target CR8.1/8.4 combination, never overwrite."""
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    src=ROOT/'experiments/merge8184/nearest8184'
    dst=ROOT/'releases/SkateGuard_v3_15_0'
    shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'nearest8184_core').rename(dst/'merge315_core')
    for p in dst.rglob('*.py'):
        p.write_text(p.read_text(encoding='utf-8').replace('nearest8184_core','merge315_core'),encoding='utf-8')
    (dst/'README.md').write_text('''# SkateGuard 3.15.0 — CR8.1 / CR8.4 combination

Entrypoint: player.py / Player. Standard library only.

Based directly on published CR8.4 (3.9.1), preserving its 35-second
opening, 35-second missile support, launch reservations, defensive
shootback and per-episode response learning. Uses CR8.1's nearest eligible
target ordering and 62/54 km first/follow-up shot windows. A newly observed
enemy launch revokes a contradicted passive-response classification.

No CR8.6 launch-profile trigger or roles; no shortened 18-second support.
Own-radar launch legality, incoming missile defense and episode reset remain.

See reports/MERGE8184_RELEASE_REVIEW.md in the repository for actual local
results, all regressions, platform evidence and limitations. Candidate ELO
is unmeasured. Local proxy opponents do not reproduce leaderboard players.
''',encoding='utf-8')
    (dst/'PROVENANCE.md').write_text('''# Provenance

Parent: releases/SkateGuard_v3_9_1, actual published CR8.4.
focus.py changes FIRST 58000 -> 62000, FOLLOW 48000 -> 54000 and prioritizes
nearest eligible target before coverage, following published CR8.1 / 3.6.0.
revision.py comes from 3.11.0; __init__.py exports its AdaptiveFlight.
All other Python behavior is unchanged from CR8.4 except package namespace.

Evaluated source: experiments/merge8184/nearest8184. Release Python sources
differ only by the unique local package name merge315_core.
Original archives and original sources remain unchanged.
''',encoding='utf-8')
    print(dst)


if __name__=='__main__':main()
