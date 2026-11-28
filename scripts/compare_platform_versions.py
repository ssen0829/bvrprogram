"""Compare recorded player versions by exact opponent identity and side.

Uses platform scores/Elo, preserves repeats, excludes self-play from totals,
and never attributes kills from ACMI proximity. Inputs may include handoffs.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'platform_sync'))
from analyze_head_to_head import parse_acmi


def summarize(rows):
    valid = [r for r in rows if r.get('status') == 'ok' and not r['self_play']]
    elo = [r['elo_delta'] for r in valid if r['elo_delta'] is not None]
    return dict(records=len(rows), valid_external=len(valid),
        self_play=sum(r.get('self_play', False) for r in rows),
        errors=sum(r.get('status') == 'error' for r in rows),
        results=dict(Counter(r['result'] for r in valid)),
        observed_unique_trajectories=len({r['trajectory_sha256'] for r in valid if r.get('trajectory_sha256')}),
        missing_replays=sum(not r.get('trajectory_sha256') for r in valid),
        elo_record_count=len(elo), selected_elo_delta_sum=round(sum(elo), 2) if elo else None)


def collect(roots, players):
    rows, seen = [], {}
    for root in roots:
        for path in sorted(root.glob('match_*/metadata.json')):
            match_id = path.parent.name
            try:
                meta = json.loads(path.read_text(encoding='utf-8-sig'))
                names = meta['players']
                relevant = [side for side in ('red', 'blue') if names[side]['name'] in players]
                if not relevant:
                    continue
                match_id = meta['match_id']
                identity = json.dumps([names, meta.get('score'), meta.get('result_platform'), meta.get('elo')], sort_keys=True)
                if match_id in seen:
                    if seen[match_id] != identity:
                        raise ValueError('Conflicting metadata for an existing match ID')
                    continue
                seen[match_id] = identity
                replay = path.parent / 'replay.acmi'
                evidence = {}
                if replay.exists():
                    expected = meta.get('files', {}).get('replay.acmi', {}).get('sha256')
                    digest = hashlib.sha256(replay.read_bytes()).hexdigest()
                    if expected and digest != expected:
                        raise ValueError('Replay checksum mismatch')
                    aircraft, missiles, end = parse_acmi(replay)
                    if not aircraft:
                        raise ValueError('Replay has no aircraft records')
                    evidence = dict(aircraft=aircraft, missiles=missiles, end=end,
                        trajectory_sha256=hashlib.sha256(json.dumps([aircraft, missiles, end], sort_keys=True).encode()).hexdigest())
                for side in relevant:
                    other = 'blue' if side == 'red' else 'red'
                    own, enemy = meta['score'][side], meta['score'][other]
                    if type(own) is not int or type(enemy) is not int or not (0 <= own <= 2 and 0 <= enemy <= 2):
                        raise ValueError('Invalid 2v2 platform score')
                    result = 'draw' if own == enemy else 'win' if own > enemy else 'loss'
                    expected_result = 'draw' if own == enemy else side + '_win' if own > enemy else other + '_win'
                    if meta.get('result_platform') and meta['result_platform'] != expected_result:
                        raise ValueError('Platform result conflicts with score')
                    elo = meta.get('elo') or {}
                    delta = elo.get(side + '_delta')
                    if delta is None and elo.get(side+'_before') is not None and elo.get(side+'_after') is not None:
                        delta = elo[side+'_after'] - elo[side+'_before']
                    ownshots = [m for m in evidence.get('missiles', {}).values() if (m['launcher'] or '').startswith(side + '_')]
                    jets = {n:dict(last_seen_s=a['samples'][-1][0], final_ammo=a['samples'][-1][2].get('MissileCount'))
                        for n,a in evidence.get('aircraft', {}).items() if n.startswith(side+'_')}
                    rows.append(dict(status='ok', match_id=match_id, player=names[side]['name'], side=side,
                        opponent=names[other], self_play=bool(meta.get('self_play')) or names[side]['id'] == names[other]['id'],
                        score=[own,enemy], result=result, elo_delta=delta,
                        trajectory_sha256=evidence.get('trajectory_sha256'),
                        observed_shots=len(ownshots) if evidence else None,
                        first_observed_shot_s=min((m['samples'][0][0] for m in ownshots), default=None),
                        aircraft=jets, source=path.as_posix()))
            except (KeyError, ValueError, TypeError, OSError) as exc:
                rows.append(dict(status='error', match_id=match_id, source=path.as_posix(), error=str(exc)))
    return rows


def compare(rows, players):
    groups = defaultdict(list)
    for row in rows:
        if row['status'] == 'ok' and not row['self_play']:
            key = (row['opponent'].get('id'), row['opponent']['name'], row['side'])
            groups[key].append(row)
    paired = []
    for key, group in sorted(groups.items(), key=lambda x: str(x[0])):
        by_player = {p:[r for r in group if r['player'] == p] for p in players}
        if all(by_player.values()):
            paired.append(dict(opponent_id=key[0], opponent_name=key[1], side=key[2],
                versions={p:dict(summary=summarize(v), match_ids=[r['match_id'] for r in v]) for p,v in by_player.items()}))
    return dict(note='Selected records, not full platform win rates or causal proof. Repeats preserved. Matched groups use exact opponent ID/name and side; scenario/seed equivalence is not established. Selected Elo sums are not a contiguous rating change.',
        versions={p:summarize([r for r in rows if r.get('player') == p]) for p in players},
        errors=[r for r in rows if r['status'] == 'error'], matched_groups=paired, matches=rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--roots', nargs='+', type=Path, default=[Path('platform_replays')])
    parser.add_argument('--players', nargs='+', default=['CR7.6','CR7.7'])
    parser.add_argument('--output', type=Path, default=Path('experiments/platform_version_comparison.json'))
    args = parser.parse_args()
    result = compare(collect(args.roots, args.players), args.players)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(dict(versions=result['versions'], matched_groups=len(result['matched_groups']), errors=len(result['errors'])), ensure_ascii=True))
    return 1 if result['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
