"""Local diagnostics. Preserve simulator positions and authoritative outcomes."""
import json


def install(output):
    from bvr_env.re2v2.re2v2_v1 import re2v2_v1
    original_step = re2v2_v1.step
    stream = open(output/'frames.jsonl','w',encoding='utf-8')
    def step(env, actions):
        result = original_step(env, actions)
        stream.write(json.dumps(env.data,ensure_ascii=True,default=str)+'\n')
        stream.flush()
        return result
    re2v2_v1.step = step
    return stream


def analyze(output, replay):
    from pathlib import Path
    missiles = {}
    events = {}
    annotations = []
    for line in (output/'frames.jsonl').read_text(encoding='utf-8').splitlines():
        frame=json.loads(line)
        now=frame.get('time')
        for side in ('red','blue'):
            for name,m in (frame.get(side) or {}).items():
                if m.get('entity_type')=='missile':
                    missiles.setdefault(name,{'first_seen':now}).update(last_seen=now,last_speed=m.get('speed'),age=m.get('time_since_creation'))
        for kind in ('hits','missed'):
            for name,e in (frame.get(kind) or {}).items():
                key=(name,e.get('time'),kind)
                if key in events:continue
                events[key]=True
                missiles.setdefault(name,{}).update(outcome=kind,event=e)
                text=f"{kind}: {name}; target={e.get('target_name')}; miss_distance_m={e.get('miss_distance')}; end_speed_mps={e.get('end_velocity')}"
                annotations.append((float(now),text))
    for m in missiles.values():
        m.setdefault('outcome','unknown: no authoritative terminal event recorded')
    (output/'missile_outcomes.json').write_text(json.dumps(missiles,indent=2),encoding='utf-8')
    if replay and Path(replay).is_file():
        src=Path(replay)
        lines=src.read_text(encoding='utf-8').splitlines()
        bytime={}
        for time,text in annotations:bytime.setdefault(time,[]).append(text)
        enriched=[]
        for line in lines:
            enriched.append(line)
            if line.startswith('#'):
                for text in bytime.get(float(line[1:]),[]):
                    enriched.append('0,Event=Message|'+text.replace(',',';'))
        # Preserve original; add text events only, never interpolate fabricated tracks.
        src.with_name(src.stem+'_diagnostic.acmi').write_text('\n'.join(enriched)+'\n',encoding='utf-8')
