"""Evidence-only CR8.7 review: official outcomes, raw sample citations, matched pools."""
import collections
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
from analyze_head_to_head import parse_acmi
LIVE=ROOT/'incoming/latest_platform_20261129_200200'


def main():
    summary=json.loads((LIVE/'collection_summary.json').read_text(encoding='utf-8'))
    api=json.loads((LIVE/'api_rows_all.json').read_text(encoding='utf-8'))['rows']
    api_by_id={r['id']:r for r in api}
    manifest=json.loads((LIVE/'manifest.json').read_text(encoding='utf-8'))
    own=[r for r in summary['versions']['CR8.7']['records']if r['result']!='self']
    observations=[]
    for record in own:
        mid=record['match_id'];path=LIVE/f'match_{mid}/replay.acmi'
        row=dict(record,platform_fault=api_by_id[mid].get('fault_note'),launches=[],aircraft={},replay_available=path.exists())
        if path.exists():
            aircraft,missiles,end=parse_acmi(path);row['end_s']=end
            # Cite exact source line and frame time without treating disappearance as a kill.
            time=0;first={};zero={}
            for line_no,line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1):
                if line.startswith('#'):
                    time=float(line[1:]);continue
                if ',Type=Missile+'in line:
                    first.setdefault(line.split(',',1)[0],(line_no,time))
                if ',Type=Aircraft+'in line and ',MissileCount=0.0' in line:
                    fields=dict(x.split('=',1)for x in line.split(',')[1:]if'='in x)
                    zero.setdefault(fields.get('CallSign'),dict(time=time,line=line_no))
            rel=path.relative_to(ROOT).as_posix()
            for oid,m in missiles.items():
                t,_,f=m['samples'][0]
                row['launches'].append(dict(launcher=m['launcher'],target=m['target'],side=m['color'].lower(),
                    time=t,range_km=round(float(f.get('MissileToTargetDistance')or 0)/1000,2),
                    last_observed_s=m['samples'][-1][0],source=f'{rel}:{first[oid][0]}'))
            for name,a in aircraft.items():
                t,_,f=a['samples'][-1]
                row['aircraft'][name]=dict(side=a['color'].lower(),last_observed_s=t,
                    last_observed_ammo=f.get('MissileCount'),first_observed_zero_ammo=zero.get(name),
                    maneuvers=dict(collections.Counter(f.get('ManeuverType')for _,_,f in a['samples'])))
        observations.append(row)
    cells=collections.defaultdict(dict)
    for name in ('CR8.1','CR8.4','CR8.6','CR8.7'):
        for r in sorted(api,key=lambda r:(r.get('created_at')or'',r['id']),reverse=True):
            if name not in(r['red_player_name'],r['blue_player_name']):continue
            side='red'if r['red_player_name']==name else'blue';other='blue'if side=='red'else'red'
            if r[other+'_player_name']==name or r.get('result')not in('draw','red_win','blue_win'):continue
            cells[(r[other+'_player_id'],side)].setdefault(name,dict(match_id=r['id'],side=side,opponent=r[other+'_player_name'],
                result='draw'if r['result']=='draw'else'win'if r['result']==side+'_win'else'loss',seed=r.get('seed')))
    comparisons={}
    for name in ('CR8.1','CR8.4','CR8.6'):
        pairs=[dict(before=v[name],after=v['CR8.7'])for v in cells.values()if name in v and'CR8.7'in v]
        comparisons[name]=dict(conditions=len(pairs),before=dict(collections.Counter(p['before']['result']for p in pairs)),
            after=dict(collections.Counter(p['after']['result']for p in pairs)),pairs=pairs)
    counts=dict(collections.Counter(r['result']for r in own));faults=[r for r in observations if r['platform_fault']]
    data=dict(snapshot=str(LIVE.relative_to(ROOT)),platform_player_id=225,elo_snapshot=1583.86,
        counts=counts,side_counts={s:dict(collections.Counter(r['result']for r in own if r['side']==s))for s in('red','blue')},
        self_play=2,faults=faults,observations=observations,matched_pool_comparisons=comparisons,
        trajectory_note='Collection manifest groups include CR8.6 downloads and self-play; not a CR8.7 external-only independent count.',
        hypotheses=['Scarce follow-up rounds at >50km may leave no ammunition for the late exchange.',
            'Boundary recovery and cached escape references may affect unarmed survival; not yet isolated.'],
        limitations=['ACMI disappearance alone does not prove a kill or identify which missile hit.',
            'Backend log is not Player decision log. No inference of branch misexecution from maneuver alone.',
            'Matched pools use opponent ID plus side, not controlled seeds. Earlier good ELO came from different opponents.',
            'Screenshot establishes online CR8.7, but uploaded ZIP content hash is not exposed by this API.'])
    (ROOT/'validation/cr87_platform_evidence.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.7 实战失败复盘','',
        '截图与新采集记录一致：Player 225，平台 ELO 1583.86，外战 17 胜 6 负 17 平，另两条自对局。',
        '此前本地改善没有建立线上提升。不要继续用旧代理上的无败成绩代表线上强度。','',
        '## 阵营与样本','',f'阵营统计：`{data["side_counts"]}`。',
        '本批共下载 44 条记录，含两条新增 CR8.6；42 份回放共 39 条规范化轨迹，含自对局和 CR8.6，不能直接称为 CR8.7 外战独立样本数。',
        '两场无回放 10873、10867 为对手进程退出获胜。平台原战绩保留；扣除此类故障记录后是 15 胜 6 负 17 平。',
        '六场败局 API fault_note 均为空，不能归因于本机 Docker 或平台异常判负。后端 eval_2991/backend.log 第 2—3 行是两次选手退出，第 4 行是任务完成统计，不是无故障证明。','',
        '## 全部败局','', '| 对局 | 对手 | 阵营 | 我方:对手 | 首次观察到零弹时刻 |','|---|---|---|---|---|']
    for r in observations:
        if r['result']!='loss':continue
        zeros={n:a['first_observed_zero_ammo']for n,a in r['aircraft'].items()if a['side']==r['side']}
        lines.append(f'| {r["match_id"]} | {r["opponent"]} | {r["side"]} | {r["our_score"]}:{r["opponent_score"]} | {zeros} |')
    loss=next(r for r in observations if r['match_id']==10888)
    lines+=['','## 10888：已确认现象与待验证原因','',
        'CR8.7 执蓝 0:2。下表只记录回放可见的发射与导弹存续，不推断具体命中归属。','',
        '| 发射机 | 目标 | 帧/秒 | 距离 km | 原始日志行 |','|---|---|---:|---:|---|']
    for s in loss['launches']:
        lines.append(f'| {s["launcher"]} | {s["target"]} | {s["time"]} | {s["range_km"]} | {s["source"]} |')
    lines+=['',
        '已确认：我方 8 次发射均在第 395 秒之前；对手有后续发射发生在 598、616、651、669 秒。我方两架飞机末段样本为零弹，机动包含持续 EXTEND 与转向。',
        '假设：约 51 km 的后续弹消耗使对手能保留弹药进入末段。不能据此声称所有败局由耗弹导致；10856 等场次还存在未打完弹即失去飞机样本的情况。',
        '检查：独立实验分支只限制已发两枚、余弹不超过两枚时的 >45 km 发射；不改变首轮、支持、防御或开局。新建延迟发射/48 秒支持压力代理用于诊断，明确不是线上对手源码或等价复刻。',
        '结果：本地对照尚在运行，不能提前称为升级或发布新提交包。','',
        '## 与旧版本的相同对手 ID + 阵营条件','']
    for name,c in comparisons.items():lines.append(f'- {name} → CR8.7：{c["conditions"]} 个共同条件；旧版 {c["before"]}，CR8.7 {c["after"]}。种子未控制。')
    lines+=['','完整逐帧引用、全部胜平负和比较明细见 validation/cr87_platform_evidence.json；原始 metadata 保持不变。']
    (ROOT/'reports/CR87_PLATFORM_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(counts=counts,side_counts=data['side_counts'],fault_ids=[r['match_id']for r in faults],comparisons={k:{x:v[x]for x in('conditions','before','after')}for k,v in comparisons.items()}),ensure_ascii=False))


if __name__=='__main__':main()
