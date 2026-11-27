"""Print recorded outcomes without treating repeated scenes as independent trials."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
for label in sys.argv[1:]:
    for folder in sorted((ROOT/'experiments').glob('*_'+label)):
        p = folder/'matches.json'
        if not p.exists():
            continue
        print(folder.name)
        for r in json.loads(p.read_text(encoding='utf-8')):
            side = r['side']
            own = r.get(side+'_remaining','?')
            enemy = r.get(('blue' if side == 'red' else 'red')+'_remaining','?')
            print(f"  {r['opponent']} {side}: {r['outcome']} {own}:{enemy} {r.get('sim_time')}s")
