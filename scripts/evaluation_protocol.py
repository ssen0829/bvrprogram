"""Prospective, read-only evaluation: freeze candidates before opening holdouts.

Historical opponents are development data, never retrospectively called unseen.
This is an auditable workflow, not an access-control or blind-review system.
"""
import argparse
import collections
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import random
import sys
ROOT=Path(__file__).resolve().parents[1]
STORE=ROOT/'evaluation'


def now():return datetime.now(timezone.utc).isoformat()


def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def read(path):return json.loads(path.read_text(encoding='utf-8'))


def source_hash(folder):
    h=hashlib.sha256()
    for p in sorted(folder.rglob('*')):
        if p.suffix in('.py','.json')and'__pycache__'not in p.parts:
            h.update(p.relative_to(folder).as_posix().encode());h.update(p.read_bytes())
    return h.hexdigest()


def split_for(pid,salt):
    return 'holdout'if int(hashlib.sha256(f'{salt}:{pid}'.encode()).hexdigest()[:8],16)%3==0 else'development'


def snapshot_rows(snapshot):
    raw=read(snapshot/'api_rows_all.json');unique={}
    for r in raw['rows']:
        if r['id']in unique and r!=unique[r['id']]:raise ValueError(f'Conflicting duplicate match {r["id"]}')
        unique[r['id']]=r
    return raw,sorted(unique.values(),key=lambda r:r['id'])


def normalize(row,pid):
    side='red'if row['red_player_id']==pid else'blue';other='blue'if side=='red'else'red'
    own,enemy=row.get(side+'_remaining'),row.get(other+'_remaining')
    state='finished';result=None;reason=None
    if row.get('error_message'):state='error';reason=row['error_message']
    elif row.get('fault_note'):state='error';reason='Platform fault flagged: '+str(row['fault_note'])
    elif row.get('result')not in('red_win','blue_win','draw'):state='unfinished'
    elif any(type(v)is not int or not 0<=v<=2 for v in(own,enemy)):
        state='error';reason='Invalid score'
    else:
        expected='draw'if own==enemy else side+'_win'if own>enemy else other+'_win'
        if expected!=row['result']:state='error';reason='Platform score/result conflict'
        else:result='draw'if own==enemy else'win'if own>enemy else'loss'
    return dict(match_id=row['id'],player_id=pid,side=side,opponent_id=row[other+'_player_id'],
        opponent=row[other+'_player_name'],self_play=row[other+'_player_id']==pid,
        status=state,result=result,score=[own,enemy],reason=reason,fault_note=row.get('fault_note'),
        evaluation_id=row.get('evaluation_id'),created_at=row.get('created_at'),seed=row.get('seed'),
        elo_before=row.get(side+'_elo_before'),elo_after=row.get(side+'_elo_after'))


def latest_cells(rows,pid):
    cells={};records=[]
    for row in sorted(rows,key=lambda r:r['id']):
        if pid not in(row['red_player_id'],row['blue_player_id']):continue
        rec=normalize(row,pid);records.append(rec)
        if not rec['self_play']:cells[(rec['opponent_id'],rec['side'])]=rec
    return cells,records


def counts(records):
    valid=[r for r in records if r['status']=='finished'and not r['self_play']]
    return dict(valid=len(valid),win=sum(r['result']=='win'for r in valid),draw=sum(r['result']=='draw'for r in valid),
        loss=sum(r['result']=='loss'for r in valid),two_zero=sum(r['result']=='win'and r['score']==[2,0]for r in valid),
        error=sum(r['status']=='error'for r in records),unfinished=sum(r['status']=='unfinished'for r in records),
        self_play=sum(r['self_play']for r in records))


def pair_cells(baseline,candidate,allowed):
    pairs=[];incomplete=[]
    for key in sorted(baseline.keys()&candidate.keys()):
        if key[0]not in allowed:continue
        b,a=baseline[key],candidate[key]
        row=dict(opponent_id=key[0],side=key[1],baseline=b,candidate=a)
        (pairs if b['status']==a['status']=='finished'else incomplete).append(row)
    return pairs,incomplete


def trajectory(path):
    sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
    from analyze_head_to_head import parse_acmi
    air,miss,_=parse_acmi(path)
    if not air:raise ValueError(f'No aircraft in {path}')
    canonical=[]
    for kind,entities in(('aircraft',air),('missile',miss)):
        for x in entities.values():
            canonical.append([kind,x.get('callsign',x.get('launcher')),x.get('target'),x['color'],
                [[round(t,3),round(pos[0],7),round(pos[1],7),round(pos[2],2)]for t,pos,_ in x['samples']]])
    canonical.sort(key=lambda x:json.dumps(x,sort_keys=True))
    return hashlib.sha256(json.dumps(canonical,separators=(',',':')).encode()).hexdigest()


def enrich_pairs(pairs):
    paths={int(p.parent.name.split('_')[1]):p for p in(ROOT/'incoming').glob('*/match_*/replay.acmi')}
    cache_path=STORE/'trajectory_cache.json';cache=read(cache_path)if cache_path.exists()else{}
    for pair in pairs:
        for role in('baseline','candidate'):
            r=pair[role];path=paths.get(r['match_id'])
            if not path:continue
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            if digest not in cache:cache[digest]=trajectory(path)
            r.update(trajectory_sha256=cache[digest],replay=str(path.relative_to(ROOT)),replay_sha256=digest)
            meta=path.with_name('metadata.json')
            if meta.exists():
                metadata=read(meta);expected=metadata.get('files',{}).get('replay.acmi',{}).get('sha256')
                if expected and expected!=digest:raise ValueError(f'Replay checksum mismatch: {path}')
                r.update(metadata=str(meta.relative_to(ROOT)),logs_status=(metadata.get('logs')or{}).get('status'))
    write(cache_path,cache)
    return pairs


def cluster_interval(pairs):
    """Descriptive paired-opponent bootstrap, not independent-match confidence."""
    points={'loss':0,'draw':.5,'win':1};groups=collections.defaultdict(list)
    # Merge opponent clusters when a full baseline/candidate trajectory pair
    # repeats under another opponent ID. Such copies are not new evidence.
    parent={p['opponent_id']:p['opponent_id']for p in pairs}
    def find(k):
        while parent[k]!=k:k=parent[k]
        return k
    seen={}
    for p in pairs:
        key=(p['baseline'].get('trajectory_sha256'),p['candidate'].get('trajectory_sha256'))
        if None not in key:
            if key in seen:parent[find(p['opponent_id'])]=find(seen[key])
            else:seen[key]=p['opponent_id']
    for p in pairs:groups[find(p['opponent_id'])].append(points[p['candidate']['result']]-points[p['baseline']['result']])
    means=[sum(v)/len(v)for v in groups.values()]
    if len(means)<2:return dict(opponents=len(means),mean_delta=None,interval95=None)
    rng=random.Random(3202026)
    samples=sorted(sum(rng.choice(means)for _ in means)/len(means)for _ in range(4000))
    return dict(opponent_trajectory_clusters=len(means),mean_delta=sum(means)/len(means),interval95=[samples[100],samples[3899]],
        caveat='Descriptive opponent-cluster bootstrap; repeated trajectories and uncontrolled scenarios limit inference.')


def summarize_pairs(pairs,incomplete):
    rank={'loss':0,'draw':1,'win':2}
    b=[p['baseline']for p in pairs];a=[p['candidate']for p in pairs]
    signatures=collections.defaultdict(list)
    for p in pairs:
        key=(p['baseline'].get('trajectory_sha256'),p['candidate'].get('trajectory_sha256'))
        if None not in key:signatures[key].append([p['baseline']['match_id'],p['candidate']['match_id']])
    return dict(conditions=len(pairs),opponents=len({p['opponent_id']for p in pairs}),
        effective_trajectory_pairs=len(signatures),missing_replay_pairs=sum(not p['baseline'].get('trajectory_sha256')or not p['candidate'].get('trajectory_sha256')for p in pairs),
        repeated_trajectory_pairs=[v for v in signatures.values()if len(v)>1],
        baseline=counts(b),candidate=counts(a),
        sides={s:dict(baseline=counts([r for r in b if r['side']==s]),candidate=counts([r for r in a if r['side']==s]))for s in('red','blue')},
        improved=sum(rank[p['candidate']['result']]>rank[p['baseline']['result']]for p in pairs),
        regressed=sum(rank[p['candidate']['result']]<rank[p['baseline']['result']]for p in pairs),
        incomplete=incomplete,pairs=pairs,score_delta=cluster_interval(pairs))


def gate(summary,minimum,minimum_opponents):
    b,a=summary['baseline'],summary['candidate'];reasons=[]
    if summary['conditions']<minimum:reasons.append('insufficient_matched_conditions')
    if summary['opponents']<minimum_opponents:reasons.append('insufficient_distinct_opponents')
    if summary['effective_trajectory_pairs']<minimum//2:reasons.append('insufficient_independent_trajectory_pairs')
    if summary['missing_replay_pairs']:reasons.append('missing_replay_evidence')
    if summary['incomplete']:reasons.append('errors_or_unfinished_in_matched_cells')
    for side,d in summary['sides'].items():
        if d['baseline']['valid']<minimum//2:reasons.append(side+'_insufficient_conditions')
        if d['candidate']['loss']>d['baseline']['loss']:reasons.append(side+'_more_losses')
        if d['candidate']['win']<d['baseline']['win']:reasons.append(side+'_fewer_wins')
    if a['win']<=b['win']:reasons.append('no_win_increase')
    if a['two_zero']<b['two_zero']:reasons.append('fewer_two_zero_wins')
    if summary['regressed']:reasons.append('outcome_regressions_present')
    return dict(passed=not reasons,reasons=reasons)


def init_protocol(snapshot):
    path=STORE/'protocol_v1.json'
    if path.exists():raise ValueError('Protocol already frozen; never overwrite it.')
    raw,rows=snapshot_rows(snapshot)
    players=read(snapshot/'players_snapshot.json');own_ids={p['id']for p in players}
    opponents={r[s+'_player_id']:dict(id=r[s+'_player_id'],name=r[s+'_player_name'],team=r.get(s+'_team_name'))for r in rows for s in('red','blue')if r[s+'_player_id']not in own_ids}
    data=dict(schema=1,created_at=now(),snapshot=str(snapshot.relative_to(ROOT)),max_match_id=max(r['id']for r in rows),
        baseline_player_id=245,salt='bvr-prospective-v1-20261130',own_player_ids=sorted(own_ids),
        historical_opponents={str(pid):dict(**value,split='development',reason='Already observed before protocol freeze')for pid,value in opponents.items()},
        thresholds=dict(development=dict(conditions=24,opponents=12),holdout=dict(conditions=12,opponents=6)),
        local_role='Engineering regression and candidate screening only; cannot certify platform strength.',
        holdout_policy='Future opponent IDs only, hash split before reading outcomes; once opened, contaminated for subsequent candidates.',
        unmatched_policy='No cross-version, cross-ID, cross-side or old-match fallback to fill missing cells.')
    write(path,data);return data


def ingest(snapshot):
    protocol=read(STORE/'protocol_v1.json');raw,rows=snapshot_rows(snapshot)
    state_path=STORE/'prospective_opponents.json';state=read(state_path)if state_path.exists()else dict(opponents={})
    own={p['id']for p in read(snapshot/'players_snapshot.json')}
    # Register identities before using any outcome in a report. Existing historical
    # or already opened holdouts never become clean holdouts again.
    for r in rows:
        for side in('red','blue'):
            pid=r[side+'_player_id'];key=str(pid)
            if pid in own or key in protocol['historical_opponents']or key in state['opponents']:continue
            state['opponents'][key]=dict(id=pid,name=r[side+'_player_name'],first_seen_match_id=r['id'],
                registered_at=now(),split=split_for(pid,protocol['salt'])if r['id']>protocol['max_match_id']else'development',opened_by=None)
    state.update(snapshot=str(snapshot.relative_to(ROOT)),ingested_at=now(),queried_at=raw.get('queried_at'))
    write(state_path,state);return state


def register(label,folder,archive):
    if not label.replace('_','').replace('-','').replace('.','').isalnum():raise ValueError('Invalid candidate label')
    path=STORE/'candidates'/(label+'.json')
    if path.exists():raise ValueError('Candidate already frozen; do not overwrite.')
    protocol=read(STORE/'protocol_v1.json')
    source=folder.resolve();archive=archive.resolve()
    data=dict(label=label,frozen_at=now(),source=str(source.relative_to(ROOT)),source_sha256=source_hash(source),
        archive=str(archive.relative_to(ROOT)),archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
        baseline_player_id=protocol['baseline_player_id'],platform_player_id=None,mapping_basis=None,
        previously_seen_opponent_ids=sorted(set(protocol['historical_opponents'])|set(read(STORE/'prospective_opponents.json')['opponents'])),
        holdout_opened_at=None,status='local_candidate_platform_unverified')
    write(path,data);return data


def report(label,snapshot,open_holdout=False,comparison_player=None):
    protocol=read(STORE/'protocol_v1.json');state=ingest(snapshot);raw,rows=snapshot_rows(snapshot)
    candidate=read(STORE/'candidates'/(label+'.json'))
    if source_hash(ROOT/candidate['source'])!=candidate['source_sha256']:raise ValueError('Frozen candidate source changed')
    if hashlib.sha256((ROOT/candidate['archive']).read_bytes()).hexdigest()!=candidate['archive_sha256']:raise ValueError('Frozen archive changed')
    baseline,_=latest_cells(rows,candidate['baseline_player_id'])
    if comparison_player is not None and open_holdout:raise ValueError('Diagnostic comparisons cannot open holdouts')
    pid=comparison_player if comparison_player is not None else candidate['platform_player_id']
    development=set(map(int,protocol['historical_opponents']))
    development.update(int(k)for k,v in state['opponents'].items()if v['split']=='development')
    holdout={int(k)for k,v in state['opponents'].items()if v['split']=='holdout'and
             k not in candidate['previously_seen_opponent_ids']and v.get('opened_by')in(None,label)}
    data=dict(label=label,created_at=now(),snapshot=str(snapshot.relative_to(ROOT)),platform_player_id=pid,
        candidate=candidate,holdout=dict(status='sealed',eligible_opponent_count=len(holdout)),
        verdict='awaiting_platform_mapping',limitations=['Platform upload identity is user-confirmed, not API hash-verified.',
            'Uncontrolled seeds/scenarios; exact opponent ID and side do not prove causal equivalence.',
            'Opening holdouts consumes them for subsequent candidates; no automatic strategy changes.'])
    if pid is not None:
        newer,records=latest_cells(rows,pid)
        pairs,incomplete=pair_cells(baseline,newer,development)
        stats=summarize_pairs(enrich_pairs(pairs),incomplete);t=protocol['thresholds']['development']
        # Aggregate W/D/L and Elo may leak sealed holdout results too. Keep the
        # full platform snapshot in raw evidence, not the sealed normal report.
        player=next((p for p in read(snapshot/'players_snapshot.json')if p['id']==pid),{})
        data.update(development=stats,development_gate=gate(stats,t['conditions'],t['opponents']),
            observed_record_count=len(records),runtime_error_count=sum(r['status']=='error'and not r['self_play']for r in records),
            platform_metadata={k:player.get(k)for k in('id','name','evaluation_id','evaluation_status','evaluation_completed','evaluation_total')})
        if any(r['status']=='error'and not r['self_play']for r in records):
            data['development_gate']['passed']=False;data['development_gate']['reasons'].append('candidate_runtime_or_data_errors_present')
        data['verdict']=('diagnostic_only'if comparison_player is not None else
                         'development_screen_failed'if not data['development_gate']['passed']else'development_passed_holdout_unverified')
        if open_holdout:
            if not data['development_gate']['passed']:raise ValueError('Development gate failed; holdout remains sealed')
            pairs,incomplete=pair_cells(baseline,newer,holdout)
            hs=summarize_pairs(enrich_pairs(pairs),incomplete);t=protocol['thresholds']['holdout'];hg=gate(hs,t['conditions'],t['opponents'])
            used_development={r.get('trajectory_sha256')for p in stats['pairs']for r in(p['baseline'],p['candidate'])if r.get('trajectory_sha256')}
            contaminated=[p['opponent_id']for p in pairs if any(p[role].get('trajectory_sha256')in used_development for role in('baseline','candidate'))]
            if contaminated:hg['passed']=False;hg['reasons'].append('holdout_trajectories_repeat_development')
            if any(s.endswith('insufficient_conditions')or s.startswith('insufficient_')for s in hg['reasons']):
                data['holdout']=dict(status='insufficient_coverage_still_sealed',eligible_opponent_count=len(holdout),
                    matched_condition_count=len(pairs),matched_opponent_count=hs['opponents'])
            else:
                data['holdout']=dict(status='opened',summary=hs,gate=hg)
                for p in pairs:state['opponents'][str(p['opponent_id'])]['opened_by']=label
                write(STORE/'prospective_opponents.json',state)
                interval=hs['score_delta']['interval95']
                data['verdict']='positive_platform_signal'if hg['passed']and interval and interval[0]>0 else'not_established'
                candidate['holdout_opened_at']=candidate.get('holdout_opened_at')or now()
                write(STORE/'candidates'/(label+'.json'),candidate)
    output=STORE/'reports'/((label+'_diagnostic_'+str(pid)if comparison_player is not None else label)+'.json')
    write(output,data)
    lines=['# 评测协议执行结果','',f"候选：{label}；结论：`{data['verdict']}`。",f"平台 Player ID：{pid}。",f"快照：`{snapshot.relative_to(ROOT)}`。",'',
        f"保留组：`{data['holdout'] if data['holdout']['status']!='opened' else '已开启，详见JSON'}`。",'']
    if'development'in data:
        d=data['development'];lines+=[f"开发组：{d['conditions']}个匹配条件、{d['opponents']}个对手。",f"基线：`{d['baseline']}`。",f"比较版本：`{d['candidate']}`。",f"筛选：`{data['development_gate']}`。"]
    lines+=['','本地结果仅作工程回归，历史数据只作开发诊断。尚未获得新对手保留组证据时，不宣称平台升级已证实。',
        '平台ELO使用快照原值，不能把选取对局的ELO变化求和当策略收益。',
        '诊断模式只比较指定已知Player，不能绑定候选身份或开启保留组。完整逐局ID、红蓝和比分见同名JSON。']
    output.with_suffix('.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return {k:v for k,v in data.items()if k in('label','verdict','holdout','development_gate','platform_player_id')}


def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='command',required=True)
    s=sub.add_parser('init');s.add_argument('--snapshot',type=Path,required=True)
    s=sub.add_parser('ingest');s.add_argument('--snapshot',type=Path,required=True)
    s=sub.add_parser('register');s.add_argument('--label',required=True);s.add_argument('--source',type=Path,required=True);s.add_argument('--archive',type=Path,required=True)
    s=sub.add_parser('bind');s.add_argument('--label',required=True);s.add_argument('--player-id',type=int,required=True);s.add_argument('--basis',required=True)
    s=sub.add_parser('report');s.add_argument('--label',required=True);s.add_argument('--snapshot',type=Path,required=True);s.add_argument('--open-holdout',action='store_true');s.add_argument('--diagnostic-player-id',type=int)
    a=p.parse_args()
    if a.command=='init':d=init_protocol(a.snapshot.resolve());print('Protocol frozen; historical development opponents:',len(d['historical_opponents']))
    elif a.command=='ingest':d=ingest(a.snapshot.resolve());print('Registered prospective opponents:',len(d['opponents']))
    elif a.command=='register':d=register(a.label,a.source,a.archive);print(json.dumps(dict(label=d['label'],status=d['status'])))
    elif a.command=='bind':
        path=STORE/'candidates'/(a.label+'.json');d=read(path)
        if d['platform_player_id']not in(None,a.player_id):raise ValueError('Cannot rebind frozen candidate to a different Player')
        d.update(platform_player_id=a.player_id,mapping_basis=a.basis,bound_at=now());write(path,d);print('Mapping registered; not a claim of API hash verification.')
    else:print(json.dumps(report(a.label,a.snapshot.resolve(),a.open_holdout,a.diagnostic_player_id),ensure_ascii=False))


if __name__=='__main__':main()
