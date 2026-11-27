"""Export compact shareable match evidence, excluding raw data and local paths."""
import argparse
import json
from pathlib import Path
from elo_score import elo_delta

ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--output',required=True)
p.add_argument('experiments',nargs='+')
args=p.parse_args()
data=[]
for name in args.experiments:
    folder=ROOT/name
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    rows=json.loads((folder/'matches.json').read_text(encoding='utf-8'))
    matches=[]
    for r in rows:
        side=r['side'];other='blue' if side=='red' else 'red'
        own,enemy=r.get(side+'_remaining'),r.get(other+'_remaining')
        opponent=r['opponent'].replace('\\','/')
        if 'bvrprogram/' in opponent:opponent=opponent.split('bvrprogram/',1)[1]
        matches.append(dict(opponent=opponent,side=side,outcome=r['outcome'],own_remaining=own,
            enemy_remaining=enemy,sim_time=r.get('sim_time'),
            equal_elo_delta=elo_delta(own,enemy) if r['outcome']!='error' and own is not None and enemy is not None else None))
    data.append(dict(experiment=folder.name,source_fingerprint=manifest['sha256'],matches=matches))
output=ROOT/args.output
output.parent.mkdir(parents=True,exist_ok=True)
output.write_text(json.dumps(dict(note='Fixed scenario. Equal-Elo deltas are comparison values, not predictions of live rating.',experiments=data),indent=2),encoding='utf-8')
print(output)
