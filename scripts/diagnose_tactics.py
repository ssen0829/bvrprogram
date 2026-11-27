"""Summarize decision traces to identify missed attack opportunities."""
import collections
import json
from pathlib import Path
import sys


def summarize(path):
    counts = collections.Counter()
    shots = []
    stale_runs = {}
    longest = collections.defaultdict(float)
    for line in path.read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        now = row.get('time') or 0
        for d in row.get('decisions', []):
            pid = d['pid']
            counts[(pid,d.get('phase'),d.get('maneuver'))] += 1
            if d.get('launch'):
                shots.append({k:d.get(k) for k in ('t','pid','launch_target','range_km','launch_reason')})
            stale = 'keep the active maneuver' in d.get('reason','')
            if stale:
                stale_runs.setdefault(pid,now)
                longest[pid] = max(longest[pid],now-stale_runs[pid])
            else:
                stale_runs.pop(pid,None)
    return {'trace':str(path), 'longest_keep_without_steering_s':dict(longest),
            'decision_counts':[{'pid':k[0],'phase':k[1],'maneuver':k[2],'steps':v} for k,v in counts.items()],
            'launch_requests':shots}


if __name__ == '__main__':
    root = Path(sys.argv[1])
    data = [summarize(p) for p in sorted(root.glob('*/*.jsonl')) if p.name in ('red.jsonl','blue.jsonl')]
    target = root/'tactical_diagnosis.json'
    target.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
    for r in data:
        print(r['trace'], 'longest cached maneuver',r['longest_keep_without_steering_s'], 'requests',len(r['launch_requests']))
