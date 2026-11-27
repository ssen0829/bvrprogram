"""Summarize stored experiments without rerunning matches."""
import argparse
from collections import Counter
import json
from pathlib import Path
from elo_score import elo_delta

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser();p.add_argument('experiment');args=p.parse_args()
    folder=Path(args.experiment)
    rows=json.loads((folder/'matches.json').read_text(encoding='utf-8'))
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    lines=['# Local evaluation report','',f"Code SHA256: `{manifest['sha256']}`",'',
           '| Opponent | Side | Result | Remaining (agent/opponent) | Sim seconds | Equal-Elo delta |',
           '|---|---|---|---|---|---|']
    scores=[]
    for row in rows:
        side=row['side'];other='blue' if side=='red' else 'red'
        mine,theirs=row.get(side+'_remaining'),row.get(other+'_remaining')
        delta=elo_delta(mine,theirs) if isinstance(mine,int) and isinstance(theirs,int) and row['outcome']!='error' else None
        if delta is not None:scores.append(delta)
        lines.append(f"| {row['opponent']} | {side} | {row['outcome']} | {mine}/{theirs} | {row.get('sim_time','?')} | {delta if delta is not None else 'error'} |")
    if scores:
        lines+=['',f'Equal-Elo mean delta: {sum(scores)/len(scores):.2f} across {len(scores)} valid games. This is a fixed-rating comparison, not a predicted live Elo change.']
    lines+=['','## Decision evidence','']
    for match in sorted(folder.glob('[0-9]*')):
        index=int(match.name.split('_')[0]);row=rows[index]
        trace=match/(row['side']+'.jsonl')
        if not trace.exists(): continue
        events=Counter();requests=0;missiles=set();defense=[];has_missile_trace=False
        for line in trace.read_text(encoding='utf-8').splitlines():
            record=json.loads(line)
            has_missile_trace |= 'own_missiles' in record
            requests+=sum(a.get('launch_select')==1 for a in record['actions'].values())
            missiles.update(record.get('own_missiles',{}))
            for e in record['events']:
                events[e.get('event','unknown')]+=1
                if e.get('event')=='defense_enter': defense.append(round(e['t'],1))
        count=len(missiles) if has_missile_trace else 'not recorded by this older trace version'
        lines.append(f"- {match.name}: launch requests={requests}, observed own missile names={count}, events={dict(events)}, defense entry times={defense}.")
    lines+=['','Fresh mission container per game. Fixed supplied scenario; repeated identical outcomes do not establish generalization.',
            'Radial missile TTC is an estimate, not a guaranteed intercept time. Local results do not guarantee online ranking.','']
    (folder/'REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
    print(folder/'REPORT.md')


if __name__=='__main__':main()
