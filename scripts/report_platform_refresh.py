"""Summarize newly observed opponents and exact-ID/side platform comparisons."""
import argparse
import collections
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
NAMES=('CR8.1','CR8.4','我已出舱感觉良好','v7-hold48-nopressure')

def result(row,name):
    side='red'if row['red_player_name']==name else'blue';other='blue'if side=='red'else'red'
    outcome='self'if row[other+'_player_name']==name else 'draw'if row.get('result')=='draw'else'win'if row.get('result')==side+'_win'else'loss'if row.get('result')in('red_win','blue_win')else'unfinished'
    return dict(match_id=row['id'],side=side,opponent=row[other+'_player_name'],opponent_id=row[other+'_player_id'],
        outcome=outcome,our_score=row.get(side+'_remaining'),opponent_score=row.get(other+'_remaining'),created_at=row.get('created_at'))

def main():
    p=argparse.ArgumentParser();p.add_argument('snapshot',type=Path);a=p.parse_args();live=a.snapshot.resolve()
    raw=json.loads((live/'api_rows_all.json').read_text(encoding='utf-8'));rows=raw['rows']
    prev=ROOT/'incoming/latest_platform_20261129_223904'
    old=json.loads((prev/'api_rows_all.json').read_text(encoding='utf-8'))['rows'];oldids={r['id']for r in old}
    prior=ROOT/'incoming/latest_platform_20261129_200200'
    earlier=json.loads((prior/'api_rows_all.json').read_text(encoding='utf-8'))['rows']
    def participants(rs):
        return {r[s+'_player_id']:dict(id=r[s+'_player_id'],name=r[s+'_player_name'],team=r.get(s+'_team_name'))for r in rs for s in('red','blue')}
    ps=participants(rows);oldps=participants(old);earlierps=participants(earlier)
    newly=[v for k,v in ps.items()if k not in oldps]
    since20=[v for k,v in ps.items()if k not in earlierps]
    players=json.loads((live/'players_snapshot.json').read_text(encoding='utf-8'))
    versions={}
    for name in NAMES:
        rs=[result(r,name)for r in rows if name in(r['red_player_name'],r['blue_player_name'])]
        ext=[r for r in rs if r['outcome']!='self'];new=[r for r in rs if r['match_id']not in oldids]
        versions[name]=dict(counts=dict(collections.Counter(r['outcome']for r in ext)),
            side_counts={s:dict(collections.Counter(r['outcome']for r in ext if r['side']==s))for s in('red','blue')},
            player_snapshot=next((p for p in players if p['name']==name),None),
            new_records=new,records=rs)
    pairs={}
    for name in ('CR8.1','CR8.4'):
        cell={}
        for label in (name,'我已出舱感觉良好'):
            for r in sorted(versions[label]['records'],key=lambda r:(r['created_at']or'',r['match_id']),reverse=True):
                if r['outcome']in('self','unfinished'):continue
                cell.setdefault((r['opponent_id'],r['side']),{}).setdefault(label,r)
        pair=[dict(original=v[name],refined=v['我已出舱感觉良好'])for v in cell.values()if name in v and'我已出舱感觉良好'in v]
        pairs[name]=dict(conditions=len(pair),original=dict(collections.Counter(r['original']['outcome']for r in pair)),
            refined=dict(collections.Counter(r['refined']['outcome']for r in pair)),pairs=pair)
    data=dict(snapshot=str(live.relative_to(ROOT)),queried_at=raw.get('queried_at'),
        new_match_count=sum(r['id']not in oldids for r in rows),
        newly_observed_participants=newly,new_since_20_snapshot=since20,versions=versions,matched_id_side=pairs,
        limitation='Players snapshot may be team-scoped. All-player identity from match rows; newly observed means new to cached evidence, not necessarily newly uploaded. Seeds uncontrolled.')
    (ROOT/'validation/latest_platform_refresh.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 最新平台状态与新对手','','采集时间 UTC：'+str(data['queried_at']),
        f'相比上一快照新增 {data["new_match_count"]} 条对局。',
        '当前 /players/ 返回本队记录，不能据此输出全平台排名；跨队身份从合法可见的对局记录核对。',
        f'相比 22:39 快照新出现的参与者：`{newly}`。',
        f'相比 20:02 快照新出现的参与者：`{since20}`。',
        '“新出现”仅表示本地缓存中首次见到，不等于刚上传。',
        '','## 本队版本','', '| 名称 | ELO | 胜/负/平 | 本轮进度 |','|---|---:|---|---|']
    for name,v in versions.items():
        q=v['player_snapshot']
        if q:lines.append(f'| {name} | {q["elo_score"]} | {q["wins"]}/{q["losses"]}/{q["draws"]} | {q["evaluation_completed"]}/{q["evaluation_total"]} |')
    for name,v in versions.items():
        lines+=['',f'## {name}：新增对局','', '| ID | 阵营 | 对手 / Player ID | 我方:对手 | 结果 |','|---|---|---|---|---|']
        for r in v['new_records']:
            lines.append(f'| {r["match_id"]} | {r["side"]} | {r["opponent"]} / {r["opponent_id"]} | {r["our_score"]}:{r["opponent_score"]} | {r["outcome"]} |')
    lines+=['','## 同一对手 ID 与阵营核对','']
    for name,v in pairs.items():lines.append(f'- {name} 对比小改版：{v["conditions"]} 个可比条件，原版 {v["original"]}，小改版 {v["refined"]}。种子与评测批次未配对。')
    lines+=['','完整逐条平台行、最新同条件对照见 validation/latest_platform_refresh.json。',
        '回放沿用 platform_sync 只读下载，原始 metadata 未修改。重复记录需按轨迹去重后再判断样本强度。']
    (ROOT/'reports/LATEST_PLATFORM_REFRESH.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(new_matches=data['new_match_count'],new_participants=newly,new_since20=since20,
        versions={k:dict(counts=v['counts'],new=len(v['new_records']))for k,v in versions.items()},
        comparisons={k:{s:v[s]for s in('conditions','original','refined')}for k,v in pairs.items()}),ensure_ascii=False))

if __name__=='__main__':main()
