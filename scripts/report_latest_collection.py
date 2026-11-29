"""Verify downloaded evidence and report latest read-only snapshot changes."""
import collections
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
from analyze_head_to_head import parse_acmi


def main():
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else max((ROOT/'incoming').glob('latest_platform_*/collection_summary.json'),key=lambda p:p.stat().st_mtime).parent
    folder=folder.resolve()
    summary=json.loads((folder/'collection_summary.json').read_text(encoding='utf-8'))
    rows=json.loads((folder/'api_rows_all.json').read_text(encoding='utf-8'))
    api={r['id']:r for r in rows['rows']}
    groups=collections.defaultdict(list);records=[];issues=[]
    for mid in summary['selected_match_ids']:
        path=folder/f'match_{mid}/metadata.json'
        if not path.exists():
            issues.append(dict(match_id=mid,issue='metadata_missing'));continue
        meta=json.loads(path.read_text(encoding='utf-8'))
        for key in ('red_player_id','blue_player_id','red_player_name','blue_player_name','red_remaining','blue_remaining','result'):
            assert meta['platform_row'].get(key)==api[mid].get(key),(mid,key)
        replay=path.parent/'replay.acmi'
        record=dict(match_id=mid,metadata=str(path.relative_to(ROOT)),status=meta['status'],logs=meta.get('logs'),files=meta['files'])
        if replay.exists():
            raw=replay.read_bytes();f=meta['files']['replay.acmi']
            assert len(raw)==f['size'] and hashlib.sha256(raw).hexdigest()==f['sha256'],mid
            aircraft,missiles,end=parse_acmi(replay);canonical=[]
            for kind,objects in [('aircraft',aircraft),('missile',missiles)]:
                for obj in objects.values():
                    canonical.append([kind,obj.get('callsign')or obj.get('launcher'),obj.get('target'),obj.get('color'),
                        [[round(t,3),round(x[0],7),round(x[1],7),round(x[2],2)]for t,x,_ in obj['samples']]])
            canonical.sort(key=lambda x:json.dumps(x))
            fp=hashlib.sha256(json.dumps(canonical,separators=(',',':')).encode()).hexdigest()
            groups[fp].append(mid);record.update(trajectory_sha256=fp,duration_s=end)
        else:issues.append(dict(match_id=mid,issue='no_replay',status=meta['status']))
        records.append(record)
    for r in records:
        r['same_trajectory_as']=[i for i in groups.get(r.get('trajectory_sha256'),[])if i!=r['match_id']]
    prior_fingerprints=collections.defaultdict(set)
    prior_path=ROOT/'validation/three_version_platform_review.json'
    if prior_path.exists():
        prior=json.loads(prior_path.read_text(encoding='utf-8'))
        for version in prior['versions'].values():
            for r in version['records']:
                if r.get('trajectory_sha256'):prior_fingerprints[r['trajectory_sha256']].add(r['match_id'])
    for r in records:
        r['same_trajectory_as_previous']=sorted(prior_fingerprints.get(r.get('trajectory_sha256'),set())-{r['match_id']})
    players=json.loads((folder/'players_snapshot.json').read_text(encoding='utf-8'))
    ranked=sorted(players,key=lambda p:p.get('elo_score')or 0,reverse=True)
    manifest=dict(snapshot_at=rows['queried_at'],records=records,issues=issues,
        independent_downloaded_trajectories=len(groups),duplicate_groups=[v for v in groups.values()if len(v)>1],
        matches_repeating_previous_trajectories=[dict(match_id=r['match_id'],previous_ids=r['same_trajectory_as_previous'])for r in records if r['same_trajectory_as_previous']],
        security=dict(read_only=True,no_platform_writes=True,no_permission_bypass=True),
        limitations=['Latest visible API history may omit older records.','Normalized trajectory duplicates are not independent samples.',
            'Evaluation backend logs do not establish Player decision context.'])
    (folder/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 最新平台采集','',f'快照：{rows["queried_at"]}。目录：`{folder.relative_to(ROOT)}`。',
        f'可见 API 对局 {summary["api_records"]} 条；相对历史缓存新增平台记录 {summary["new_platform_records"]} 条；目标版本新增 {len(summary["selected_match_ids"])} 条。','',
        '| 版本 | 本次可见 胜/平/负/自战 | 新增 胜/平/负/自战 |','|---|---|---|']
    for name,d in summary['versions'].items():
        def cell(c):return '/'.join(str(c.get(k,0))for k in ('win','draw','loss','self'))
        lines.append(f'| {name} | {cell(d["counts"])} | {cell(d["new_counts"])} |')
    lines+=['','本次可见数量不等于历史累计，新增按 match ID 对历史缓存去重。平台榜单累计与 API 可见窗口分别保留。','',
        '## 当前账号可见 Player ELO 前十','', '此表仅按 /players/ 返回的可见 Player 排序，不代表全平台排行榜。','', '| Player | ID | ELO | 胜/平/负 | 评测状态 |','|---|---|---|---|---|']
    for p in ranked[:10]:lines.append(f'| {p["name"]} | {p["id"]} | {p.get("elo_score")} | {p.get("wins")}/{p.get("draws")}/{p.get("losses")} | {p.get("evaluation_status")} {p.get("evaluation_completed")}/{p.get("evaluation_total")} |')
    lines+=['','## 目标版本平台累计','']
    for p in ranked:
        if p['name'] in summary['versions']:
            lines.append(f'- {p["name"]} (ID {p["id"]})：ELO {p.get("elo_score")}；胜/平/负 {p.get("wins")}/{p.get("draws")}/{p.get("losses")}；评测 {p.get("evaluation_status")} {p.get("evaluation_completed")}/{p.get("evaluation_total")}。')
    lines+=['','## 新增目标对局','', '| 版本 | 对手 | 阵营 | 我方:对手 | 结果 | match ID |','|---|---|---|---|---|---|']
    for name,d in summary['versions'].items():
        for r in d['records']:
            if r['new']:lines.append(f'| {name} | {r["opponent"]} (ID {r["opponent_id"]}) | {r["side"]} | {r["our_score"]}:{r["opponent_score"]} | {r["result"]} | {r["match_id"]} |')
    lines+=['','## 新增败局的原始回放引用','',
        '下列记录仅提取发射及最后飞机样本，最后样本不自动解释为被击落；没有逐帧决策日志时，不据此断言代码分支或败因。','']
    for name,d in summary['versions'].items():
        for r in d['records']:
            if not r['new'] or r['result']!='loss':continue
            replay=folder/f'match_{r["match_id"]}/replay.acmi'
            if not replay.exists():continue
            time=0;seen=set();shots=[];last={}
            for number,line in enumerate(replay.read_text(encoding='utf-8-sig').splitlines(),1):
                if line.startswith('#'):time=float(line[1:])
                fields=dict(item.split('=',1)for item in line.split(',')[1:]if '='in item)
                oid=line.split(',',1)[0]
                if 'Missile'in fields.get('Type','')and 'Launcher'in fields and oid not in seen:
                    seen.add(oid);shots.append(dict(line=number,frame_s=time,launcher=fields['Launcher'],target=fields.get('Target'),range_m=fields.get('MissileToTargetDistance')))
                if fields.get('CallSign','').startswith(r['side'])and 'MissileCount'in fields:
                    last[fields['CallSign']]=dict(line=number,frame_s=time,missiles=fields['MissileCount'])
            lines.append(f'### {name} match {r["match_id"]} / {r["opponent"]} / {r["side"]} / 我方 {r["our_score"]}:{r["opponent_score"]}')
            lines.append('')
            for shot in shots[:6]:lines.append(f'- `{replay.relative_to(ROOT)}:{shot["line"]}`：帧秒 {shot["frame_s"]}，{shot["launcher"]} → {shot["target"]}，回放距离字段 {shot["range_m"]} m。')
            for aircraft,entry in last.items():lines.append(f'- `{replay.relative_to(ROOT)}:{entry["line"]}`：{aircraft} 最后样本帧秒 {entry["frame_s"]}，余弹 {entry["missiles"]}。')
            lines.append('')
    logs=collections.Counter((r.get('logs')or{}).get('status','missing')for r in records)
    lines+=['','## 校验与缺失','',f'已核对 {len(records)} 份 metadata 的身份、比分与结果，以及已有回放的字节数/SHA256。',
        f'本批已解析独立轨迹 {len(groups)} 条；重复组：`{manifest["duplicate_groups"]}`。日志接口状态：`{dict(logs)}`。',
        f'与上轮三版已解析轨迹重复：`{manifest["matches_repeating_previous_trajectories"]}`。仅比较已有指纹，不代表全部历史回放。',
        f'缺失/异常：`{issues}`。后端评测日志是否含逐帧 Player 决策需另行核对；接口可访问不代表拥有决策日志。',
        '原始 API、Player 快照、metadata 和回放保留。未创建对局、未上传 Player、未绕过日志权限；没有将重复轨迹作为独立样本。']
    (folder/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (ROOT/'reports/LATEST_PLATFORM_COLLECTION.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(folder=str(folder),selected=len(summary['selected_match_ids']),verified=len(records),trajectories=len(groups),logs=dict(logs),issues=issues,top=[{k:p.get(k)for k in ('name','id','elo_score')}for p in ranked[:5]]),ensure_ascii=False))


if __name__=='__main__':main()
