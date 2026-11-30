"""Read-only, side-matched comparison of three actual platform Player IDs."""
import collections
import hashlib
import itertools
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
from analyze_head_to_head import parse_acmi

IDS=(245,240,237)


def counts(records):
    return {k:sum(r['result']==k for r in records)for k in('win','draw','loss','error','unfinished')}


def main():
    snapshot=Path(sys.argv[1]).resolve()
    cache=json.loads((snapshot/'api_rows_all.json').read_text(encoding='utf-8'))
    rows=list({r['id']:r for r in cache['rows']}.values())
    players={r['id']:r for r in json.loads((snapshot/'players_snapshot.json').read_text(encoding='utf-8'))}
    paths={int(p.parent.name.split('_')[1]):p for p in (ROOT/'incoming').glob('*/match_*/replay.acmi')}
    by_player={};groups=collections.defaultdict(list)
    evidence_cache={}
    for pid in IDS:
        records=[]
        for r in sorted(rows,key=lambda x:x['id']):
            if pid not in(r['red_player_id'],r['blue_player_id']):continue
            side='red'if r['red_player_id']==pid else'blue';other='blue'if side=='red'else'red'
            result=('error'if r.get('error_message')else'draw'if r['result']=='draw'else
                'win'if r['result']==side+'_win'else'loss'if r['result']in('red_win','blue_win')else'unfinished')
            rec=dict(match_id=r['id'],evaluation_id=r['evaluation_id'],side=side,opponent_id=r[other+'_player_id'],
                opponent=r[other+'_player_name'],self_play=r['red_player_id']==r['blue_player_id'],
                score=[r[side+'_remaining'],r[other+'_remaining']],result=result,
                platform_elo_before=r[side+'_elo_before'],platform_elo_after=r[side+'_elo_after'],
                time=r['created_at'],duration=r['duration'],fault_note=r.get('fault_note'),error_message=r.get('error_message'))
            path=paths.get(r['id'])
            rec['replay_available']=path is not None
            if path:
                if r['id']not in evidence_cache:
                    air,miss,end=parse_acmi(path);canonical=[]
                    for kind,entities in(('aircraft',air),('missile',miss)):
                        for x in entities.values():
                            canonical.append([kind,x.get('callsign',x.get('launcher')),x.get('target'),x['color'],
                                [[round(t,3),round(pos[0],7),round(pos[1],7),round(pos[2],2)]for t,pos,_ in x['samples']]])
                    canonical.sort(key=lambda x:json.dumps(x,sort_keys=True))
                    fingerprint=hashlib.sha256(json.dumps(canonical,separators=(',',':')).encode()).hexdigest()
                    line_map={};time=0
                    for n,line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1):
                        if line.startswith('#'):time=float(line[1:])
                        elif 'CallSign='in line:
                            fields=dict(part.split('=',1)for part in line.split(',')[1:]if'='in part)
                            line_map[(fields['CallSign'],time)]=n
                    shots=[]
                    for m in miss.values():
                        time,_,fields=m['samples'][0]
                        shots.append(dict(time=time,launcher=m['launcher'],target=m['target'],
                            range_m=float(fields.get('MissileToTargetDistance')or 0),line=line_map.get((fields.get('CallSign'),time))))
                    metadata=json.loads(path.with_name('metadata.json').read_text(encoding='utf-8'))
                    evidence_cache[r['id']]=dict(replay=str(path.relative_to(ROOT)),metadata=str(path.with_name('metadata.json').relative_to(ROOT)),
                        trajectory_sha256=fingerprint,shots=sorted(shots,key=lambda x:x['time']),logs=metadata.get('logs'),
                        final_samples={name:dict(time=x['samples'][-1][0],ammo=x['samples'][-1][2].get('MissileCount'),
                            line=line_map.get((name,x['samples'][-1][0])))for name,x in air.items()})
                rec.update(evidence_cache[r['id']])
                groups[(pid,rec['trajectory_sha256'])].append(r['id'])
            records.append(rec)
        external=[r for r in records if not r['self_play']]
        initial=[r for r in external if r['evaluation_id']==players[pid]['evaluation_id']]
        by_player[pid]=dict(player=players[pid],records=records,external=counts(external),
            sides={side:counts([r for r in external if r['side']==side])for side in('red','blue')},
            two_zero=sum(r['result']=='win'and r['score']==[2,0]for r in external),
            initial_batch=counts(initial),subsequent=counts([r for r in external if r not in initial]),
            self_play=sum(r['self_play']for r in records),
            effective_trajectories=len({r['trajectory_sha256']for r in external if r.get('trajectory_sha256')}),
            missing_replays=[r['match_id']for r in records if not r['replay_available']])
        assert len(external)==players[pid]['total_matches'],(pid,len(external),players[pid]['total_matches'])
        for key,field in(('win','wins'),('draw','draws'),('loss','losses')):
            assert by_player[pid]['external'][key]==players[pid][field]
    latest={pid:{(r['opponent_id'],r['side']):r for r in by_player[pid]['records']if not r['self_play']}for pid in IDS}
    comparisons=[];rank={'error':-1,'unfinished':-1,'loss':0,'draw':1,'win':2}
    for a,b in itertools.combinations(IDS,2):
        keys=sorted(latest[a].keys()&latest[b].keys())
        pairs=[dict(opponent_id=k[0],side=k[1],a=latest[a][k],b=latest[b][k],
                    change='a_better'if rank[latest[a][k]['result']]>rank[latest[b][k]['result']]else
                           'b_better'if rank[latest[a][k]['result']]<rank[latest[b][k]['result']]else'equal')for k in keys]
        comparisons.append(dict(a=a,b=b,conditions=len(keys),a_results=counts([p['a']for p in pairs]),b_results=counts([p['b']for p in pairs]),
            changes=dict(collections.Counter(p['change']for p in pairs)),pairs=pairs))
    common=sorted(set.intersection(*(set(latest[pid])for pid in IDS)))
    common_stats={pid:dict(results=counts([latest[pid][k]for k in common]),
        two_zero=sum(latest[pid][k]['result']=='win'and latest[pid][k]['score']==[2,0]for k in common),
        sides={s:counts([latest[pid][k]for k in common if k[1]==s])for s in('red','blue')})for pid in IDS}
    data=dict(snapshot=str(snapshot.relative_to(ROOT)),queried_at=cache.get('queried_at'),
        note='Latest match by ID for each exact opponent ID and side. Historical cached rows not revalidated. Not randomized controlled trials.',
        players=by_player,pairwise=comparisons,three_way=dict(conditions=len(common),stats=common_stats,
        records=[dict(opponent_id=k[0],opponent=latest[245][k]['opponent'],side=k[1],matches={pid:latest[pid][k]for pid in IDS})for k in common]),
        duplicate_groups=[dict(player_id=k[0],sha256=k[1],match_ids=v)for k,v in groups.items()if len(v)>1],
        package_mapping={'245':'Screenshot links CR8.4_REVENGE_adaptive_candidate.zip / 3.19 to CR8.1_REVENGE; API upload hash unavailable.',
                         '240':'Context and screenshot associate CR8.4_recovery_candidate.zip /3.18; API hash unavailable.',
                         '237':'Screenshot associates CR8.1.zip; historical mapping identifies 3.6.0. API hash unavailable.'})
    (ROOT/'validation/three_revenge_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    names={pid:players[pid]['name']for pid in IDS}
    lines=['# 三个实际平台版本对比','',f'北京时间 2026-11-30，快照 `{snapshot.relative_to(ROOT)}`；查询时间UTC `{cache.get("queried_at")}`。',
        '新增对局可能继续改变数字，本文仅对应此快照。胜/平/负均为我方视角。', '',
        '| Player / ID | 外战 | 胜/平/负 | 红方胜/平/负 | 蓝方胜/平/负 | 2:0 | 平台 ELO |',
        '|---|---:|---|---|---|---:|---:|']
    fmt=lambda c:f"{c['win']}/{c['draw']}/{c['loss']}"
    for pid,d in by_player.items():
        lines.append(f"| {names[pid]} / {pid} | {players[pid]['total_matches']} | {fmt(d['external'])} | {fmt(d['sides']['red'])} | {fmt(d['sides']['blue'])} | {d['two_zero']} | {players[pid]['elo_score']} |")
    lines+=['','## 同条件比较','',f'三者共有 {len(common)} 个对手ID＋阵营条件，每个条件取该版本最新一场，保留原场次ID。',
            '同名不同ID不合并；不同评测时间、随机种子和对手可变配置仍是混杂因素。','','| 版本 | 胜/平/负 | 2:0 |','|---|---|---:|']
    for pid,stats in common_stats.items():lines.append(f"| {names[pid]} | {fmt(stats['results'])} | {stats['two_zero']} |")
    for c in comparisons:
        lines.append(f"\n- {names[c['a']]} vs {names[c['b']]}：共有{c['conditions']}条件，分别{fmt(c['a_results'])}与{fmt(c['b_results'])}；{c['changes']}。")
    lines+=['','## 关键交锋（最新版本败局、以及v2独有胜局）','',
        '| 对手 / ID | 我方阵营 | CR8.1_REVENGE | CR8.4_REVENGE | 我已出舱感觉良好v2 |','|---|---|---|---|---|']
    def cell(r):return f"{r['result']} {r['score'][0]}:{r['score'][1]} / #{r['match_id']}"
    focus=[]
    for k in common:
        rs=[latest[pid][k]for pid in IDS]
        if rs[0]['result']=='loss'or(rs[2]['result']=='win'and rs[0]['result']!='win'):
            focus.append(k);lines.append(f"| {rs[0]['opponent']} / {k[0]} | {k[1]} | "+' | '.join(cell(r)for r in rs)+' |')
    lines+=['','## 回放证据与边界','']
    for k in focus:
        for pid in IDS:
            r=latest[pid][k]
            lines.append(f"- {names[pid]} / #{r['match_id']} / {r['side']} / {r['opponent']}：{r['score']}，平台记录 `{r.get('metadata','缺失')}:1`。")
            for name,x in r.get('final_samples',{}).items():
                if name.startswith(r['side']+'_'):
                    lines.append(f"  - {name}最后轨迹帧{x['time']}s，弹药{x['ammo']}：`{r['replay']}:{x['line']}`。不将轨迹消失直接当作击毁因果。")
    for pid,d in by_player.items():
        logs=collections.Counter((r.get('logs')or{}).get('status','missing')for r in d['records'])
        lines.append(f"- {names[pid]}：外战{players[pid]['total_matches']}记录，{d['effective_trajectories']}条独立轨迹，自对局{d['self_play']}；日志状态{dict(logs)}；缺失回放{d['missing_replays']}。")
    lines+=['','## 结论','',
        '- CR8.1_REVENGE相对CR8.4_REVENGE在匹配条件中改善，但最新版本仍有蓝方集中败局，不能称为红蓝无差别必胜。',
        '- v2整体胜率较高，同时败局较多；它在部分对手上独有优势，也在多类对手上明显退步，不能简单整体替换。',
        '- 优先分析蓝方对v7c、v7d和第一组ver6.1.6的失败；v2对其中一些同条件能胜，具备对照价值。',
        '- 下一轮需要从观测中的交火距离、规避响应与导弹消耗寻找可验证的局内切换条件，不按不可观测对手名字硬编码。',
        '- 平台ELO受对手分数和时间顺序影响；本文不把累计ELO差直接当策略增益，不编造候选平台ELO。',
        '- 日志403记为unavailable，不绕过。可下载backend日志不等于逐帧决策日志。',
        '- 包对应以截图与历史记录为证，尚无平台上传包哈希核验；CR8.1_REVENGE名字不代表源码基于原CR8.1。',
        '', '复现：`D:\\python312d\\python.exe scripts/compare_three_revenge.py '+str(snapshot.relative_to(ROOT))+'`。']
    (ROOT/'reports/THREE_REVENGE_COMPARISON.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(players={pid:{k:v for k,v in d.items()if k not in('records','player')}for pid,d in by_player.items()},
        common_conditions=len(common),common_stats=common_stats,pairwise=[{k:v for k,v in c.items()if k!='pairs'}for c in comparisons]),ensure_ascii=False))


if __name__=='__main__':main()
