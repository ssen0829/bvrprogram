"""Review Player 235 using original API rows and line-cited ACMI samples."""
import collections
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
from analyze_head_to_head import parse_acmi
LIVE=ROOT/'incoming/latest_platform_20261129_223904'
NAME='我已出舱感觉良好'

def main():
    api=json.loads((LIVE/'api_rows_all.json').read_text(encoding='utf-8'))['rows']
    summary=json.loads((LIVE/'collection_summary.json').read_text(encoding='utf-8'))['versions'][NAME]
    observations=[];fingerprints=collections.defaultdict(list)
    for r in summary['records']:
        mid=r['match_id'];p=LIVE/f'match_{mid}/replay.acmi';meta=json.loads(p.with_name('metadata.json').read_text(encoding='utf-8'))
        row=next(x for x in api if x['id']==mid)
        assert NAME==row[r['side']+'_player_name']
        a,m,end=parse_acmi(p);refs={};time=0
        for no,line in enumerate(p.read_text(encoding='utf-8-sig').splitlines(),1):
            if line.startswith('#'):time=float(line[1:])
            if ',Type=Missile+'in line:refs.setdefault(line.split(',',1)[0],dict(line=no,time=time))
        shots=[]
        for oid,x in m.items():
            first=x['samples'][0];last=x['samples'][-1]
            shots.append(dict(launcher=x['launcher'],target=x['target'],side=x['color'].lower(),time=first[0],
                range_km=round(float(first[2].get('MissileToTargetDistance')or 0)/1000,2),
                last_seen_s=last[0],source=str(p.relative_to(ROOT))+':'+str(refs[oid]['line'])))
        aircraft={}
        for n,x in a.items():
            zero=next((t for t,_,f in x['samples']if f.get('MissileCount') in ('0','0.0')),None)
            aircraft[n]=dict(last_seen_s=x['samples'][-1][0],last_ammo=x['samples'][-1][2].get('MissileCount'),
                first_zero_ammo_s=zero,maneuvers=dict(collections.Counter(f.get('ManeuverType')for _,_,f in x['samples'])))
        canon=[]
        for kind,items in [('aircraft',a),('missile',m)]:
            for _,x in items.items():
                canon.append([kind,x.get('callsign',x.get('launcher')),x['color'],
                    [[round(t,3),round(pos[0],7),round(pos[1],7),round(pos[2],2)] for t,pos,_ in x['samples']]])
        canon.sort(key=lambda x:json.dumps(x,sort_keys=True))
        fp=hashlib.sha256(json.dumps(canon,separators=(',',':')).encode()).hexdigest();fingerprints[fp].append(mid)
        observations.append(dict(r,end_s=end,fault_note=row.get('fault_note'),shots=shots,aircraft=aircraft,
            trajectory_sha256=fp,logs=meta.get('logs'),api_row=row))
    external=[r for r in observations if r['result']!='self']
    players=json.loads((LIVE/'players_snapshot.json').read_text(encoding='utf-8'))
    player=next(p for p in players if p['id']==235)
    data=dict(snapshot=str(LIVE.relative_to(ROOT)),player_name=NAME,player_id=235,
        upload_hash_verified=False,counts=dict(collections.Counter(r['result']for r in external)),
        side_counts={s:dict(collections.Counter(r['result']for r in external if r['side']==s))for s in('red','blue')},
        elo=player['elo_score'],evaluation_completed=player['evaluation_completed'],evaluation_total=player['evaluation_total'],
        duplicate_groups=[v for v in fingerprints.values()if len(v)>1],independent_trajectories=len(fingerprints),observations=observations)
    (ROOT/'validation/cr81_refined_platform.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 8.1 小改版上线复盘','','快照：'+str(LIVE.relative_to(ROOT)),
        f'Player 235「{NAME}」，ELO {data["elo"]}，评测进度 {data["evaluation_completed"]}/{data["evaluation_total"]}。',
        f'外战 {data["counts"]}；阵营 {data["side_counts"]}；另有两条自对局。',
        '截图及上下文将其关联到小改版，但平台 API 未暴露上传包哈希，因此不将源码身份标为字节核验通过。',
        '','## 全部败局','', '| 对局 | 对手 | 阵营 | 我方:对手 | 故障说明 |','|---|---|---|---|---|']
    for r in external:
        if r['result']=='loss':lines.append(f'| {r["match_id"]} | {r["opponent"]} | {r["side"]} | {r["our_score"]}:{r["opponent_score"]} | {r["fault_note"]} |')
    for r in external:
        if r['result']!='loss':continue
        lines+=['',f'## 对局 {r["match_id"]}：{r["opponent"]}','',
            '| 发射机 | 目标 | 帧秒 | 雷达记录距离 km | 原始日志行 |','|---|---|---:|---:|---|']
        for s in r['shots']:lines.append(f'| {s["launcher"]} | {s["target"]} | {s["time"]} | {s["range_km"]} | {s["source"]} |')
        lines+=['',f'飞机末次记录与剩余弹药：`{r["aircraft"]}`。']
    lines+=['','## 证据边界','',
        f'16 份回放解析后 {data["independent_trajectories"]} 条不同轨迹（含自对局），重复组 {data["duplicate_groups"]}。',
        '下载日志接口可用不代表拿到了 Player 逐帧决策。ACMI 消失不能直接判定命中或具体杀伤归属。',
        '当前首轮未完成；红蓝成绩差异支持检查交战几何，但不能证明阵营代码存在错误。',
        '本地 24 局的收益没有建立平台收益；后续候选仍需同组对照，并保留退步场次。']
    (ROOT/'reports/CR81_REFINED_PLATFORM_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in data.items()if k!='observations'},ensure_ascii=False))
    for r in external:
        if r['result']=='loss':print(json.dumps({k:r[k]for k in('match_id','opponent','aircraft','shots')},ensure_ascii=False))

if __name__=='__main__':main()
