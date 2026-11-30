"""Read-only per-launch evidence, including authoritative terminal events."""
import argparse
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'releases/SkateGuard_v3_16_0'))
from follow316_core.geo import distance_m

def diagnose(folder,side):
    outcomes=json.loads((folder/'missile_outcomes.json').read_text(encoding='utf-8'))
    decisions={r['time']:(i,r)for i,line in enumerate((folder/(side+'.jsonl')).read_text(encoding='utf-8').splitlines(),1)
               for r in [json.loads(line)]}
    seen=set();records=[]
    for number,line in enumerate((folder/'frames.jsonl').read_text(encoding='utf-8').splitlines(),1):
        frame=json.loads(line);time=frame['time'];own=frame.get(side) or {}
        for name,m in own.items():
            if m.get('entity_type')!='missile' or name in seen:continue
            seen.add(name);shooter=m.get('firing_platform');target=m.get('target_platform_name')
            jet=own.get(shooter) or {};pos=jet.get('pos') or {}
            # Use shooter's radar track, not enemy ground truth, for launch geometry.
            track=(jet.get('targets') or {}).get(target) or {}
            distance=None
            if all(v is not None for v in (pos.get('latitude'),pos.get('longitude'),track.get('target_latitude'),track.get('target_longitude'))):
                distance=distance_m(pos['latitude'],pos['longitude'],track['target_latitude'],track['target_longitude'])
            decision=decisions.get(time)
            records.append(dict(missile=name,shooter=shooter,target=target,time=time,
                altitude_m=pos.get('altitude'),speed_mps=jet.get('speed'),radar_range_m=distance,
                launch_evidence=dict(file=str(folder/'frames.jsonl'),line=number),
                decision_evidence=dict(file=str(folder/(side+'.jsonl')),line=decision[0]) if decision else None,
                authoritative_terminal=outcomes.get(name),
                terminal_evidence=dict(file=str(folder/'missile_outcomes.json'),json_key=name),
                diagnosis='unconfirmed: miss event alone does not distinguish energy, guidance or target evasion'))
    return dict(local_match_id=str(folder),side=side,launches=records)

def main():
    p=argparse.ArgumentParser();p.add_argument('match_dir',type=Path)
    p.add_argument('--side',choices=['red','blue'],required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();a.output.write_text(json.dumps(diagnose(a.match_dir,a.side),ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
