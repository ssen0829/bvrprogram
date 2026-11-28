"""Export reproducible local gate evidence with exact JSONL line references."""
import argparse
from collections import Counter
import json
from pathlib import Path


def extract(folder):
    manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
    matches = json.loads((folder / 'matches.json').read_text(encoding='utf-8'))
    output = []
    for sub in sorted(folder.glob('[0-9]*')):
        index = int(sub.name.split('_')[0])
        if index >= len(matches):
            raise ValueError(f'Incomplete experiment: {folder}')
        match = matches[index]
        side = match['side']
        shots, transitions, gates, seen = [], [], [], {}
        modes = Counter()
        for line_no, line in enumerate((sub / (side + '.jsonl')).open(encoding='utf-8'), 1):
            row = json.loads(line)
            ref = dict(file=f'{sub.as_posix()}/{side}.jsonl', line=line_no,
                       frame_index=row['step_index'], sim_time=row['time'])
            for event in row['events']:
                if event['event'] == 'missile':
                    shots.append(dict(event=event, evidence=ref))
                if event['event'] in ('defense_enter', 'defense_exit', 'hard_defense_enter'):
                    transitions.append(dict(event=event, evidence=ref))
            for jet, gate in row.get('weapon_gates', {}).items():
                state = gate['reason']
                modes[(jet, state)] += 1
                if seen.get(jet) != state:
                    gates.append(dict(jet=jet, gate=gate, phase=row['phase'], evidence=ref))
                    seen[jet] = state
        output.append(dict(match_id=f'{folder.name}/{sub.name}', result=match,
            actual_launches=dict(Counter(s['event']['shooter'] for s in shots)),
            launches=shots, defense_transitions=transitions, gate_transitions=gates,
            gate_frame_counts=[dict(jet=j, reason=r, frames=n) for (j, r), n in modes.items()]))
    return dict(experiment=folder.name, fingerprint=manifest['sha256'], matches=output)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('experiments', nargs='+')
    args = parser.parse_args()
    data = dict(note='Local simulator evidence. step_index is the Player input frame index; '
        'gate counts cover calls, not wall time. Error matches remain errors. '
        'Logs are retained under experiments; no platform closed-loop replay implied.',
        experiments=[extract(Path(p)) for p in args.experiments])
    Path(args.output).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    print(args.output)


if __name__ == '__main__':
    main()
