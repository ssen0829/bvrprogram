"""Export local firing evidence using authoritative simulator terminal events.

Request ranges are measured at the command, not at delayed physical launch.
Unresolved missiles remain unknown and are never classified as misses.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def summarize(folder):
    manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
    matches = json.loads((folder / 'matches.json').read_text(encoding='utf-8'))
    results = []
    for sub in sorted(folder.glob('[0-9]*')):
        row = matches[int(sub.name.split('_')[0])]
        side = row['side']
        events = []
        with (sub / (side + '.jsonl')).open(encoding='utf-8') as stream:
            for line in stream:
                events.extend(json.loads(line).get('events', []))
        requests = [e for e in events if e.get('event') == 'fox3']
        defenses = [e['t'] for e in events if e.get('event') == 'defense_enter']
        missiles = json.loads((sub / 'missile_outcomes.json').read_text(encoding='utf-8'))
        own = [m for name, m in missiles.items() if name.startswith(side + '_')]
        terminals = Counter(m['outcome'] for m in own)
        results.append(dict(
            opponent=row['opponent'].replace('\\', '/'), side=side,
            outcome=row['outcome'], request_count=len(requests),
            request_ranges_km=[e.get('range_km') for e in requests],
            first_request_s=min((e['t'] for e in requests), default=None),
            first_defense_s=min(defenses, default=None),
            observed_missiles=len(own),
            first_observed_missile_s=min((m['first_seen'] for m in own if 'first_seen' in m), default=None),
            terminal_outcomes=dict(terminals)))
    return dict(experiment=folder.name, source_fingerprint=manifest['sha256'], matches=results)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('experiments', nargs='+')
    args = parser.parse_args()
    data = dict(note='Command ranges precede delayed launches. Hits/misses use official simulator events, not ACMI proximity attribution.',
                experiments=[summarize(ROOT / name) for name in args.experiments])
    output = ROOT / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(data, indent=2), encoding='utf-8')
    print(output)


if __name__ == '__main__':
    main()
