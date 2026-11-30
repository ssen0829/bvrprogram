"""Deduplicate repeated new head-to-head results before tactical conclusions."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
from analyze_head_to_head import parse_acmi
from report_platform_refresh import result

def main():
    p=argparse.ArgumentParser();p.add_argument('snapshot',type=Path);a=p.parse_args();live=a.snapshot.resolve()
    rows=json.loads((live/'api_rows_all.json').read_text(encoding='utf-8'))['rows']
    paths={int(p.parent.name.split('_')[1]):p for p in (ROOT/'incoming').glob('*/match_*/replay.acmi')}
    groups={};samples=[]
    for r in rows:
        own=next((n for n in ('CR8.1','CR8.4')if n in(r['red_player_name'],r['blue_player_name'])),None)
        if not own or (r.get('created_at')or'')<'2026-11-29T14:39':continue
        rec=result(r,own)
        if rec['opponent']not in('v6-hold48-veto','v7-hold48-nopressure'):continue
        rec.update(player=own,replay_available=r['id']in paths)
        if r['id']in paths:
            path=paths[r['id']];air,miss,end=parse_acmi(path);canon=[]
            for kind,items in [('aircraft',air),('missile',miss)]:
                for x in items.values():
                    canon.append([kind,x.get('callsign',x.get('launcher')),x.get('target'),x['color'],
                        [[round(t,3),round(pos[0],7),round(pos[1],7),round(pos[2],2)]for t,pos,_ in x['samples']]])
            canon.sort(key=lambda x:json.dumps(x,sort_keys=True))
            fingerprint=hashlib.sha256(json.dumps(canon,separators=(',',':')).encode()).hexdigest()
            rec.update(trajectory_sha256=fingerprint,source=str(path.relative_to(ROOT)),end_s=end,
                last_ammo={n:x['samples'][-1][2].get('MissileCount')for n,x in air.items()},
                launches=[dict(launcher=x['launcher'],target=x['target'],time=x['samples'][0][0],
                    range_km=round(float(x['samples'][0][2].get('MissileToTargetDistance')or 0)/1000,2))for x in miss.values()])
            key=(own,rec['opponent'],rec['side'],fingerprint)
            groups.setdefault(key,[]).append(rec['match_id'])
        samples.append(rec)
    counts={}
    for own in ('CR8.1','CR8.4'):
        for opp in ('v6-hold48-veto','v7-hold48-nopressure'):
            rs=[r for r in samples if r['player']==own and r['opponent']==opp]
            counts[own+' vs '+opp]=dict(records=len(rs),outcomes=dict(collections.Counter(r['outcome']for r in rs)),
                independent_trajectories=len({r.get('trajectory_sha256')for r in rs if r.get('trajectory_sha256')}))
    data=dict(snapshot=str(live.relative_to(ROOT)),cutoff_utc='2026-11-29T14:39',counts=counts,
        groups=[dict(player=k[0],opponent=k[1],side=k[2],sha256=k[3],match_ids=v)for k,v in groups.items()],records=samples)
    (ROOT/'validation/hold48_latest_evidence.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# hold48 最新重复交锋核对','','统计窗口：UTC 2026-11-29 14:39 以后（北京时间 22:39 以后）。',
        '','| 对阵 | 记录数 | 胜负平 | 独立轨迹 |','|---|---:|---|---:|']
    for name,c in counts.items():lines.append(f'| {name} | {c["records"]} | {c["outcomes"]} | {c["independent_trajectories"]} |')
    lines+=['','## 重复组','']
    for g in data['groups']:lines.append(f'- {g["player"]} / {g["opponent"]} / {g["side"]}：{g["match_ids"]}。')
    lines+=['','## 结论边界','',
        '重复轨迹仍会逐场影响平台 ELO，但不能视为同等数量的独立战术样本。',
        '红蓝两侧结果需分别看；特定对手克制不能推广为对全部对手失效。',
        'API seed 不同仍可能得到相同轨迹；以解析后轨迹为重复判断。',
        '完整对局 ID、双方身份、阵营、比分、逐弹发射与回放路径见 validation/hold48_latest_evidence.json。']
    (ROOT/'reports/HOLD48_LATEST_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(counts=counts,groups=data['groups']),ensure_ascii=False))

if __name__=='__main__':main()
