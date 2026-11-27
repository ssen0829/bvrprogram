"""Join downloaded public match metadata to observed ACMI tracks."""
import json
import argparse
from pathlib import Path
from analyze_acmi import analyze

ROOT = Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--player',default='CR7.2')
parser.add_argument('--outcomes',nargs='+',default=['draw','loss'])
args=parser.parse_args()
folder = ROOT/'platform_replays'
records = []
for meta in sorted(folder.glob('match_*/metadata.json')):
    replay = meta.parent/'replay.acmi'
    if not replay.is_file():
        continue
    m = json.loads(meta.read_text(encoding='utf-8-sig'))
    r = analyze(replay)
    r.update(match_id=m['match_id'],players=m['players'],our_side=m['our_side'],our_result=m.get('our_result'))
    records.append(r)
out = ROOT/'experiments/platform_match_analysis.json'
out.write_text(json.dumps(records,indent=2,ensure_ascii=False),encoding='utf-8')
for r in records:
    side = r['our_side']
    if side not in ('red','blue'):
        continue
    player = r['players'][side]['name']
    enemy = r['players']['blue' if side == 'red' else 'red']['name']
    if player != args.player or r['our_result'] not in args.outcomes:
        continue
    print('MATCH',r['match_id'],side,enemy)
    for n,a in r['aircraft'].items():
        print(n,'last',a['last'],'ammo',a['ammo_remaining'],a['maneuvers_seconds_approx'])
    print('SHOTS',r['shots'])
print(out)
