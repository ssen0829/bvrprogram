"""Audit complete CR8.1 evidence, preserving duplicates and original line references."""
import collections
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
from analyze_head_to_head import parse_acmi


def main():
    folder=ROOT/'incoming/cr81_review';records=[];groups=collections.defaultdict(list)
    for path in sorted(folder.glob('match_*/metadata.json')):
        meta=json.loads(path.read_text(encoding='utf-8'));row=meta['platform_row']
        if 'CR8.1'not in (row.get('red_player_name'),row.get('blue_player_name')):continue
        side='red'if row['red_player_name']=='CR8.1'else'blue';other='blue'if side=='red'else'red'
        selfplay=row[other+'_player_name']=='CR8.1'
        record=dict(match_id=meta['match_id'],opponent=row[other+'_player_name'],opponent_id=row[other+'_player_id'],side=side,
            result='self'if selfplay else'draw'if row['result']=='draw'else'win'if row['result']==side+'_win'else'loss',
            score=dict(ours=row[side+'_remaining'],opponent=row[other+'_remaining']),logs=meta.get('logs'),metadata=str(path.relative_to(ROOT)))
        replay=path.parent/'replay.acmi'
        if not replay.exists():record['missing']='no_replay';records.append(record);continue
        raw=replay.read_bytes();entry=meta['files']['replay.acmi']
        assert len(raw)==entry['size']and hashlib.sha256(raw).hexdigest()==entry['sha256'],meta['match_id']
        aircraft,missiles,end=parse_acmi(replay);canonical=[]
        for kind,objects in [('aircraft',aircraft),('missile',missiles)]:
            for obj in objects.values():canonical.append([kind,obj.get('callsign')or obj.get('launcher'),obj.get('target'),obj.get('color'),
                [[round(t,3),round(x[0],7),round(x[1],7),round(x[2],2)]for t,x,_ in obj['samples']]])
        canonical.sort(key=lambda x:json.dumps(x))
        fp=hashlib.sha256(json.dumps(canonical,separators=(',',':')).encode()).hexdigest();groups[fp].append(meta['match_id'])
        time=0;last={};seen=set();shots=[]
        for line_number,line in enumerate(raw.decode('utf-8-sig').splitlines(),1):
            if line.startswith('#'):time=float(line[1:])
            fields=dict(part.split('=',1)for part in line.split(',')[1:]if '='in part)
            name=fields.get('CallSign','')
            if name.startswith(side)and 'MissileCount'in fields:
                last[name]=dict(line=line_number,frame_s=time,ammo=float(fields['MissileCount']))
            oid=line.split(',',1)[0]
            if 'Missile'in fields.get('Type','')and oid not in seen and 'Launcher'in fields:
                seen.add(oid);shots.append(dict(line=line_number,frame_s=time,shooter=fields['Launcher'],target=fields.get('Target'),range_m=fields.get('MissileToTargetDistance')))
        record.update(replay=str(replay.relative_to(ROOT)),replay_sha256=entry['sha256'],trajectory_sha256=fp,duration_s=end,last_aircraft_samples=last,shots=shots)
        records.append(record)
    for r in records:r['same_trajectory_as']=[i for i in groups.get(r.get('trajectory_sha256'),[])if i!=r['match_id']]
    data=dict(records=records,counts=dict(collections.Counter(r['result']for r in records)),
        side_counts={s:dict(collections.Counter(r['result']for r in records if r['side']==s and r['result']!='self'))for s in ('red','blue')},
        downloaded=sum('replay'in r for r in records),independent_trajectories=len(groups),duplicate_groups=[v for v in groups.values()if len(v)>1],
        limitations=['Last aircraft sample does not by itself prove a kill.','No Player decision logs or opponent source; failure mechanisms remain hypotheses.',
            'Records include repeated trajectories; never count them as independent tests.'])
    (ROOT/'validation/cr81_full_evidence.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.1 原版平台完整证据','',f'已收集 {len(records)} 份 metadata，{data["downloaded"]} 份回放；结果 {data["counts"]}；不同轨迹 {len(groups)} 条（含自对局）。',
        f'阵营结果：{data["side_counts"]}。', '', '## 败局与重复','', '| match ID | 对手 | 阵营 | 我方:对手 | 同轨迹 ID |','|---|---|---|---|---|']
    for r in sorted(records,key=lambda r:r['match_id'],reverse=True):
        if r['result']=='loss':lines.append(f'| {r["match_id"]} | {r["opponent"]} | {r["side"]} | {r["score"]["ours"]}:{r["score"]["opponent"]} | {r["same_trajectory_as"]} |')
    lines+=['','## 每条不同败局轨迹的回放引用','', '仅记录可观察事实，最后样本不自动解释成被击落。',''];seen=set()
    for r in records:
        fp=r.get('trajectory_sha256')
        if r['result']!='loss'or not fp or fp in seen:continue
        seen.add(fp);lines+=[f'### Match {r["match_id"]} / {r["opponent"]} / {r["side"]}','']
        for jet,last in r['last_aircraft_samples'].items():
            lines.append(f'- `{r["replay"]}:{last["line"]}`：{jet} 最后样本帧秒 {last["frame_s"]}，余弹 {last["ammo"]}。')
        ownshots=[s for s in r['shots']if s['shooter'].startswith(r['side'])]
        for s in ownshots[:2]+ownshots[-2:]:lines.append(f'- `{r["replay"]}:{s["line"]}`：帧秒 {s["frame_s"]}，{s["shooter"]} → {s["target"]}，距离字段 {s["range_m"]} m。')
        lines.append('')
    lines+=['','全部原始行、哈希、重复组、发射记录和 metadata 路径见 validation/cr81_full_evidence.json。']
    (ROOT/'reports/CR81_BASE_PLATFORM_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in data.items()if k not in ('records','duplicate_groups','limitations')},ensure_ascii=False))


if __name__=='__main__':main()
