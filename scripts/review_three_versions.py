"""Compare actual platform opponents/sides and observable trajectories across versions."""
import collections
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
from analyze_head_to_head import parse_acmi
NAMES=('CR8.1','CR8.4','CR8.5')


def main():
    newest=json.loads((ROOT/'incoming/cr85_live_review/api_rows_all.json').read_text(encoding='utf-8'))
    # Preserve older cached evidence when platform list retention changes.
    merged={}
    for cache in ('incoming/cr84_review/api_rows_all.json','incoming/cr86_review/api_rows_all.json',
                  'incoming/cr85_live_review/api_rows_all.json'):
        for row in json.loads((ROOT/cache).read_text(encoding='utf-8'))['rows']:merged[row['id']]=row
    versions={};cells={}
    for name in NAMES:
        records=[];groups=collections.defaultdict(list)
        for row in sorted(merged.values(),key=lambda r:(r.get('created_at')or'',r['id']),reverse=True):
            if name not in(row.get('red_player_name'),row.get('blue_player_name')):continue
            side='red'if row['red_player_name']==name else'blue';other='blue'if side=='red'else'red'
            selfplay=row[other+'_player_name']==name
            a,b=row.get(side+'_remaining'),row.get(other+'_remaining')
            result='self'if selfplay else 'draw'if a==b else'win'if a>b else'loss'
            evidence=next((p for folder in ('incoming/cr85_live_review','incoming/cr84_review','incoming/cr82_review','incoming/cr81_review','platform_replays')
                if(p:=ROOT/folder/f"match_{row['id']}/replay.acmi").exists()),None)
            record=dict(match_id=row['id'],evaluation_id=row.get('evaluation_id'),side=side,
                opponent=row[other+'_player_name'],opponent_id=row[other+'_player_id'],own_id=row[side+'_player_id'],
                our_score=a,opponent_score=b,result=result,seed=row.get('seed'),created_at=row.get('created_at'),replay=str(evidence.relative_to(ROOT))if evidence else None)
            if evidence:
                raw=evidence.read_bytes();aircraft,missiles,end=parse_acmi(evidence)
                canonical=[]
                for kind,objects in [('aircraft',aircraft),('missile',missiles)]:
                    for obj in objects.values():canonical.append([kind,obj.get('callsign')or obj.get('launcher'),obj.get('target'),obj.get('color'),
                        [[round(t,3),round(x[0],7),round(x[1],7),round(x[2],2)]for t,x,_ in obj['samples']]])
                canonical.sort(key=lambda x:json.dumps(x))
                fp=hashlib.sha256(json.dumps(canonical,separators=(',',':')).encode()).hexdigest()
                record.update(trajectory_sha256=fp,replay_sha256=hashlib.sha256(raw).hexdigest(),duration_s=end)
                groups[fp].append(row['id'])
            records.append(record)
            if not selfplay:cells.setdefault((record['opponent_id'],side),{}).setdefault(name,record)
        versions[name]=dict(records=records,counts=dict(collections.Counter(r['result']for r in records)),
            downloaded=sum(bool(r['replay'])for r in records),independent_downloaded_trajectories=len(groups),
            duplicate_groups=[v for v in groups.values()if len(v)>1])
    pairs={}
    for left,right in (('CR8.1','CR8.4'),('CR8.1','CR8.5'),('CR8.4','CR8.5')):
        rows=[dict(opponent_id=k[0],side=k[1],versions={left:v[left],right:v[right]})for k,v in cells.items()if left in v and right in v]
        pairs[left+' vs '+right]=dict(cells=len(rows),counts={n:dict(collections.Counter(r['versions'][n]['result']for r in rows))for n in(left,right)},records=rows)
    triple=[dict(opponent_id=k[0],side=k[1],versions=v)for k,v in cells.items()if all(n in v for n in NAMES)]
    data=dict(snapshot_at=newest['queried_at'],versions=versions,pairs=pairs,triple_overlap=triple,
        limitations=['Same opponent Player ID and side, latest recorded cell, recorded seeds retained but not matched; not randomized.',
                    'Older caches retained when latest API does not return historical matches.',
                    'Downloaded trajectories only are fingerprinted; no source reconstruction claimed.'])
    (ROOT/'validation/three_version_platform_review.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.1、CR8.4、CR8.5 平台对照','',f'快照：{newest["queried_at"]}。合并只读缓存，保留原始记录。',
        '按相同对手 Player ID + 我方阵营各取最近记录；保留平台 seed 但未按种子配对，对手池不同，不能用总胜率或 ELO 直接断言策略进步。','',
        '| 版本 | 胜 / 负 / 平 / 自战 | 已下载 / 记录 | 已下载独立轨迹 |','|---|---|---|---|']
    for n,v in versions.items():
        c=v['counts'];lines.append(f'| {n} | {c.get("win",0)} / {c.get("loss",0)} / {c.get("draw",0)} / {c.get("self",0)} | {v["downloaded"]} / {len(v["records"])} | {v["independent_downloaded_trajectories"]} |')
    lines+=['','## 可比对手与阵营','']
    for pair,v in pairs.items():lines.append(f'- {pair}：{v["cells"]} 格，{v["counts"]}。')
    lines +=[f'- 三版共同格：{len(triple)}。','', '## CR8.5 全部外战','',
        '| match ID | 对手 | 阵营 | 我方:对手 | 结果 |','|---|---|---|---|---|']
    for r in versions['CR8.5']['records']:
        if r['result']=='self':continue
        lines.append(f'| {r["match_id"]} | {r["opponent"]} (ID {r["opponent_id"]}) | {r["side"]} | {r["our_score"]}:{r["opponent_score"]} | {r["result"]} |')
    lines+=['','## 调度观察','',
        '玩家快照中 CR8.5 的 evaluation_completed=42、evaluation_total=42、evaluation_status=completed；排行榜只计外战 40 场，与 42 条原始记录中的两场自对局相符。',
        '后端日志 `incoming/cr85_live_review/shared_logs/eval_2956/backend.log:1`：北京时间 13:08:55 开始，42 局，请求/实际并发均 3；第 2 行：13:15:01 收尾，总 42、成功 42、失败 0、缺失 0、状态 completed。',
        '这说明当前首批评测任务已完成，不是 Agent 运行卡住。其他玩家随后评测时可能再与该 Player 配对；仅凭这些数据不能确定下一轮的触发机制或等待时长。日志只有后端启动/收尾，不含 Player 决策。','',
        '## 下一版选择原则','',
        '8.1、8.4、8.5 都作为真实历史源码基线。拆开目标选择、火力时序、支援与开局几何分别做消融，不因版本号更大而优先选用。',
        '8.1/8.4 的旧对手与 8.5 首批新对手缺少完全共同样本时，明确标记，不能把新对手名称当旧对手混补。平台 ACMI 用于提出假设，本地测试用于验证工程和战术变化，最后仍需新版平台实测。']
    (ROOT/'reports/THREE_VERSION_PLATFORM_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(versions={n:dict(counts=v['counts'],downloaded=v['downloaded'],trajectories=v['independent_downloaded_trajectories'])for n,v in versions.items()},pairs={n:{k:v[k]for k in('cells','counts')}for n,v in pairs.items()},triple=len(triple)),ensure_ascii=False,indent=2))


if __name__=='__main__':main()
