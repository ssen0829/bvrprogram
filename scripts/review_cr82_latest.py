"""Verify incremental CR8.2 downloads and report the newly leading player."""
import collections
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
from analyze_head_to_head import parse_acmi


def main(folder_name='cr82_latest_review',report_name='CR82_LATEST_CHAMPION_REVIEW.md',
         validation_name='cr82_latest_platform.json'):
    root=ROOT/'incoming'/folder_name
    snapshot=json.loads((root/'api_rows_all.json').read_text(encoding='utf-8'))
    rows=[r for r in snapshot['rows']if 167 in (r.get('red_player_id'),r.get('blue_player_id'))]
    manifest=[];groups=collections.defaultdict(list);new_groups=collections.defaultdict(list)
    counts=collections.Counter();latest=None;new_count=0;champ=[]
    for r in rows:
        mid=r['id'];folder=root/f'match_{mid}';is_new=folder.exists()
        if not is_new:
            folder=next(ROOT/'incoming'/name/f'match_{mid}' for name in
                        ('cr82_latest_review','cr82_review')
                        if (ROOT/'incoming'/name/f'match_{mid}/metadata.json').exists())
        m=json.loads((folder/'metadata.json').read_text(encoding='utf-8'))
        side='red' if r['red_player_id']==167 else 'blue';other='blue' if side=='red' else 'red'
        for key in ('red_player_id','blue_player_id','red_remaining','blue_remaining','result'):
            assert m['platform_row'][key]==r[key],(mid,key)
        replay=folder/'replay.acmi';raw=replay.read_bytes()
        assert len(raw)==m['files']['replay.acmi']['size']
        assert hashlib.sha256(raw).hexdigest()==m['files']['replay.acmi']['sha256']
        a,miss,end=parse_acmi(replay);canonical=[]
        for kind,objects in [('aircraft',a),('missile',miss)]:
            for o in objects.values():
                canonical.append([kind,o.get('callsign')or o.get('launcher'),o.get('target'),o.get('color'),
                    [[round(t,3),round(p[0],7),round(p[1],7),round(p[2],2)]for t,p,f in o['samples']]])
        canonical.sort(key=lambda v:json.dumps(v))
        fingerprint=hashlib.sha256(json.dumps(canonical,separators=(',',':')).encode()).hexdigest()
        groups[fingerprint].append(mid)
        if is_new:new_groups[fingerprint].append(mid);new_count+=1
        result='self' if r[other+'_player_id']==167 else 'draw' if r['result']=='draw' else 'win' if r['result']==side+'_win' else 'loss'
        counts[result]+=1
        item=dict(match_id=mid,opponent_id=r[other+'_player_id'],opponent=r[other+'_player_name'],
            our_side=side,score_our_opponent=[r[side+'_remaining'],r[other+'_remaining']],
            score_red_blue=[r['red_remaining'],r['blue_remaining']],result=result,self_play=result=='self',
            created_at=r['created_at'],evaluation_id=r.get('evaluation_id'),players=m['players'],
            elo=m['elo'],download_status='replay_verified',platform_logs=m['logs'],
            runtime_logs='unavailable: no Player decisions; backend startup notices insufficient',
            replay_path=str(replay.relative_to(ROOT)),replay_bytes=len(raw),
            replay_sha256=hashlib.sha256(raw).hexdigest(),trajectory_sha256=fingerprint,
            raw_metadata_path=str((folder/'metadata.json').relative_to(ROOT)),new_download=is_new)
        if latest is None or item['created_at']>latest['created_at']:latest=item
        if item['opponent_id']==140:champ.append(item)
        manifest.append(item)
    assert new_count==len(json.loads((root/'selected_ids.json').read_text(encoding='utf-8')))
    duplicate_groups=[g for g in groups.values()if len(g)>1]
    for m in manifest:
        m['same_trajectory_as']=[mid for mid in groups[m['trajectory_sha256']]if mid!=m['match_id']]
    result=dict(snapshot_queried_at=snapshot['queried_at'],counts=counts,total_records=len(rows),
        new_downloads=new_count,effective_independent_trajectories=len(groups),
        new_download_independent_trajectories=len(new_groups),duplicate_groups=duplicate_groups,
        champion=dict(player_id=140,player_name=champ[0]['opponent']if champ else None,matches=champ,
                      independent_trajectories=len({m['trajectory_sha256']for m in champ})),
        latest_platform_elo=dict(match_id=latest['match_id'],side=latest['our_side'],elo=latest['elo']),
        matches=manifest,security=dict(read_only=True,no_platform_writes=True,no_403_bypass=True),
        missing_fields=['Player runtime decisions','own radar lists at launch','opponent source code',
                        'Other teams head-to-head not present in accessible match inventory'])
    (root/'manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'validation'/validation_name).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.2 最新对抗与新榜首复盘','',f'查询快照时间：{snapshot["queried_at"]}。',
      f'累计 {len(rows)} 条 CR8.2 记录：{dict(counts)}；新增下载 {new_count} 场，全部原始回放通过字节数和 SHA256 校验。',
      f'累计只有 {len(groups)} 条独立规范化轨迹（含自对局），新增下载自身只有 {len(new_groups)} 条独立轨迹。',
      '截图中的排名和 ELO 是另一时间点的快照，不与本次接口统计混合。','',
      '## 对第一组-5.0.11（Player ID 140）','',
      '| Match ID | 我方阵营 | 我方:对手 | 结果 | 相同轨迹 |','|---|---|---|---|---|']
    for m in sorted(champ,key=lambda m:m['match_id'],reverse=True):
        lines.append(f'| {m["match_id"]} | {m["our_side"]} | {m["score_our_opponent"][0]}:{m["score_our_opponent"][1]} | {m["result"]} | {m["same_trajectory_as"]} |')
    lines += ['',f'以上 {len(champ)} 条记录只有 {result["champion"]["independent_trajectories"]} 条独立轨迹，重复场次不能当作独立样本。','',
      '## 逐帧证据（ACMI 记录行）','']
    for mid in [8342,8339]:
        m=next(m for m in champ if m['match_id']==mid);path=ROOT/m['replay_path']
        time=0;shots={};last={};transitions=[];previous={}
        for number,line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1):
            if line.startswith('#'):time=float(line[1:])
            if 'Type=' in line and 'Missile' in line and 'Launcher=' in line:
                oid=line.split(',',1)[0]
                if oid not in shots:
                    shots[oid]=(number,time,line.split('Launcher=',1)[1].split(',',1)[0],
                        line.split('Target=',1)[1].split(',',1)[0],
                        float(line.split('MissileToTargetDistance=',1)[1].split(',',1)[0]))
            if 'CallSign=' in line and 'ManeuverType=' in line:
                name=line.split('CallSign=',1)[1].split(',',1)[0]
                maneuver=line.split('ManeuverType=',1)[1].split(',',1)[0]
                if previous.get(name)!=maneuver:transitions.append((number,time,name,maneuver));previous[name]=maneuver
                if name.startswith(m['our_side']+'_') and 'MissileCount=' in line:
                    last[name]=(number,time,line.split('MissileCount=',1)[1].split(',',1)[0])
        lines += [f'### Match {mid}，我方 {m["our_side"]}','',f'原始文件：`{m["replay_path"]}`。',
                  f'我方最后飞机样本（行号，帧秒，余弹）：`{last}`。','',
                  '| 行号 | 帧秒 | 发射机 | 目标 | 首次样本距离 km |','|---|---|---|---|---|']
        for line,t,launcher,target,distance in shots.values():lines.append(f'| {line} | {t} | {launcher} | {target} | {distance/1000:.2f} |')
        lines += ['','机动切换（行号，帧秒，飞机，沿用源码阶段/机动名）：',f'`{transitions}`','']
    lines += ['## 事实与待验证假设','',
      '- 已确认：对方首轮对我方导弹使用 EXTEND，在后续接近中于约 41–45 km 出现导弹；我方部分飞机仍有余弹时轨迹结束。',
      '- 待验证：对方是否使用协同诱导/轮换进攻；我方过长支援、对退却目标的发射或防御还击门控是否降低了反击机会。仅凭机动切换不能证明内部策略。',
      '- 未确认：具体雷达锁定丢失、命中判定异常、超时或异常退出。原始 ACMI 和 HTTP 403 无法提供这些证据。',
      '- 3.8 候选本地 14 场为 10 胜 3 平 1 负，基线 9 胜 4 平 1 负；尚未在平台与此榜首交战，不能声称已解决。',
      '- 日志接口权限不足如实保留 unavailable，不做绕过。可访问列表缺少其他队伍互相对战记录，未混用其他版本或虚构补齐。','',
      '## 文件与复现','',
      f'新增原始文件：`incoming/{folder_name}/match_<id>/`。此前文件分布在 `incoming/cr82_review/` 与 `incoming/cr82_latest_review/`。',
      f'逐场身份、比分、平台 ELO、原始文件路径、SHA256、重复关系和日志缺失：`incoming/{folder_name}/manifest.json`。',
      '```powershell',r'D:\python312d\python.exe scripts/'+('review_cr84_evidence.py' if folder_name=='cr83_iteration' else 'review_cr82_latest.py'),'```']
    (ROOT/'reports'/report_name).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (root/'README.md').write_text('\n'.join(lines[:14])+f'\n\nSee reports/{report_name} and manifest.json.\n',encoding='utf-8')
    print(json.dumps({k:result[k]for k in ('total_records','new_downloads','counts','effective_independent_trajectories','new_download_independent_trajectories','latest_platform_elo')},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
