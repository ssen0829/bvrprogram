"""Verify a handoff and export line-addressable evidence, without inferring kills.

ACMI frame indexes are ordinal # records, separate from simulation seconds.
Final platform scores remain authoritative, including terminal-frame losses.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'platform_sync'))
from analyze_head_to_head import parse_acmi, sample_at, dist


def references(path):
    lookup = {}
    time, frame = 0.0, -1
    for line_number, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        if line.startswith('#'):
            time = float(line[1:]); frame += 1
        elif ',' in line and not line.startswith('0,'):
            oid = line.split(',', 1)[0]
            if oid.isdigit():
                lookup[oid, time] = dict(line=line_number, frame_index=frame, sim_time=time)
    return lookup


def review(root, player='CR7.6'):
    player_key = player.lower().replace('.', '')
    manifest = json.loads((root / 'manifest.json').read_text(encoding='utf-8'))
    checked = 0
    records = []
    for item in sorted(manifest['matches'], key=lambda x: x['match_id']):
        for info in item['files'].values():
            path = (root / info['path']).resolve()
            if not path.is_relative_to(root.resolve()):
                raise ValueError('Manifest path escapes handoff')
            if hashlib.sha256(path.read_bytes()).hexdigest() != info['sha256']:
                raise ValueError(f'Hash mismatch: {path}')
            checked += 1
        folder = root / f"match_{item['match_id']}"
        meta = json.loads((folder / 'metadata_evidence.json').read_text(encoding='utf-8'))
        path = folder / 'replay.acmi'
        aircraft, missiles, end = parse_acmi(path)
        refs = references(path)
        def ref(oid, time):
            return dict(file=f'{folder.name}/replay.acmi', **refs[oid, time])
        jets = {}
        for name, jet in aircraft.items():
            samples = jet['samples']
            # CallSign is a name, while line IDs are numeric; resolve once.
            numeric = None
            for line in path.read_text(encoding='utf-8-sig').splitlines():
                if f'CallSign={name},' in line or line.endswith(f'CallSign={name}'):
                    numeric = line.split(',', 1)[0]; break
            if numeric is None:
                raise ValueError(f'Missing aircraft line ID: {name}')
            transitions = []
            previous = None
            for time, xyz, fields in samples:
                state = fields.get('ManeuverType')
                if state != previous:
                    transitions.append(dict(maneuver=state, previous=previous,
                        position=xyz, missiles_left=fields.get('MissileCount'), evidence=ref(numeric, time)))
                    previous = state
            jets[name] = dict(first=ref(numeric, samples[0][0]), last=ref(numeric, samples[-1][0]),
                final_missiles_left=samples[-1][2].get('MissileCount'),
                initial_position=samples[0][1], final_position=samples[-1][1],
                transitions=transitions)
        shots = []
        for oid, missile in missiles.items():
            samples = missile['samples']
            nearest = None
            target = aircraft.get(missile['target'])
            if target:
                for time, xyz, fields in samples:
                    target_sample = sample_at(target['samples'], time, 0)
                    if target_sample is not None:
                        recorded = fields.get('MissileToTargetDistance')
                        separation = float(recorded) if recorded is not None else dist(xyz, target_sample[1])
                        if nearest is None or separation < nearest['distance_m']:
                            nearest = dict(distance_m=separation, evidence=ref(oid, time),
                                source='MissileToTargetDistance' if recorded is not None else 'sampled_positions')
            distance = samples[0][2].get('MissileToTargetDistance')
            shots.append(dict(launcher=missile['launcher'], target=missile['target'],
                launch=ref(oid, samples[0][0]), last=ref(oid, samples[-1][0]),
                launch_range_m=float(distance) if distance else None,
                nearest_same_time_sample=nearest))
        # Stable trajectory identity excludes global header timestamps.
        trajectory = hashlib.sha256(json.dumps([aircraft, missiles, end], sort_keys=True).encode()).hexdigest()
        side = meta[player_key + '_side']
        enemy = 'blue' if side == 'red' else 'red'
        ownshots = [s for s in shots if (s['launcher'] or '').startswith(side + '_')]
        records.append(dict(match_id=item['match_id'], side=side, opponent=meta['players'][enemy],
            result=meta['result'], score=meta['score'], elo=meta['elo'],
            platform_elo_delta=meta['elo'].get(side + '_delta'),
            self_play=meta['players'][enemy]['name'] == player,
            metadata_evidence=f'{folder.name}/metadata_evidence.json',
            runtime_logs=meta['runtime_logs'], trajectory_fingerprint=trajectory,
            sim_end_s=end, own_shot_count=len(ownshots),
            own_first_shot_s=min((s['launch']['sim_time'] for s in ownshots), default=None),
            aircraft=jets, shots=shots))
    groups = {}
    for r in records:
        groups.setdefault(r['trajectory_fingerprint'], []).append(r['match_id'])
    return dict(note='Selected conditional sample, not overall win rate. No kills inferred from ACMI. Frames are ordinal # records; times are simulation seconds.',
        files_verified=checked, record_count=len(records), unique_trajectories=len(groups),
        duplicate_groups=list(groups.values()),
        player=player,
        selected_results=dict(Counter(r['result'][player_key] for r in records)),
        selected_platform_elo_delta_sum=round(sum(r['platform_elo_delta'] for r in records), 2),
        matches=records)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', default='incoming/cr76_review')
    parser.add_argument('--player', default='CR7.6')
    parser.add_argument('--output', default='validation/cr76_handoff_review.json')
    args = parser.parse_args()
    result = review(Path(args.input), args.player)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k != 'matches'}, ensure_ascii=True))


if __name__ == '__main__':
    main()
