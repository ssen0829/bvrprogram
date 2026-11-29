"""Reproduce the CR8.1 evidence summary without credentials or network writes."""
import collections
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/platform_sync'))
from analyze_head_to_head import parse_acmi


def main():
    root = ROOT / 'incoming/cr81_review'
    counts = collections.Counter()
    matches = []
    groups = collections.defaultdict(list)
    for path in sorted(root.glob('match_*/metadata.json')):
        m = json.loads(path.read_text(encoding='utf-8'))
        replay = path.parent / 'replay.acmi'
        raw = replay.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == m['files']['replay.acmi']['sha256']
        assert len(raw) == m['files']['replay.acmi']['size']
        counts['self' if m['self_play'] else m['our_result']] += 1
        aircraft, missiles, end = parse_acmi(replay)
        canonical = []
        for kind, objects in [('aircraft', aircraft), ('missile', missiles)]:
            for obj in objects.values():
                canonical.append([kind, obj.get('callsign') or obj.get('launcher'),
                    obj.get('target'), obj.get('color'),
                    [[round(t, 3), round(p[0], 7), round(p[1], 7), round(p[2], 2)]
                     for t, p, fields in obj['samples']]])
        canonical.sort(key=lambda v: json.dumps(v, sort_keys=True))
        fingerprint = hashlib.sha256(json.dumps(canonical, separators=(',', ':')).encode()).hexdigest()
        groups[fingerprint].append(m['match_id'])
        matches.append(dict(match_id=m['match_id'], side=m['our_side'], players=m['players'],
            score=m['score'], result=m['our_result'], self_play=m['self_play'],
            elo=m['elo'], replay_sha256=hashlib.sha256(raw).hexdigest(),
            trajectory_sha256=fingerprint, logs=m['logs']))
    report = dict(counts=counts, matches=matches,
        duplicate_groups=[ids for ids in groups.values() if len(ids)>1],
        independent_trajectories=len(groups),
        limitations=['Snapshot only; platform evaluation may still be running.',
            '164-byte backend startup logs do not contain Player decisions.',
            'ACMI does not prove radar visibility or the reason a weapon gate blocked firing.',
            'No missile hits inferred from geometric proximity.'])
    (ROOT / 'validation/cr81_platform_snapshot.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='matches'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
