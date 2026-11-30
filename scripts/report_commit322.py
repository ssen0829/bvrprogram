"""Paired development comparison; retain every changed outcome and log line."""
import json
from pathlib import Path
from report_initiative320 import read,compare
ROOT=Path(__file__).resolve().parents[1]


def first_difference(pair):
    side=pair['side']
    bpath=ROOT/Path(pair['before_result']).parent/(side+'.jsonl')
    apath=ROOT/Path(pair['after_result']).parent/(side+'.jsonl')
    before={json.loads(l)['time']:(n,json.loads(l)) for n,l in enumerate(bpath.read_text(encoding='utf-8').splitlines(),1)}
    for n,l in enumerate(apath.read_text(encoding='utf-8').splitlines(),1):
        row=json.loads(l);b=before.get(row['time'])
        if b and row['actions']!=b[1]['actions']:
            return dict(time=row['time'],baseline_line=b[0],candidate_line=n,
                        baseline_path=str(bpath.relative_to(ROOT)),candidate_path=str(apath.relative_to(ROOT)),
                        before=b[1]['actions'],after=row['actions'],before_gates=b[1]['weapon_gates'],after_gates=row['weapon_gates'])
    return None


def main():
    before={**read('reply321_baseline_screen'),**read('reply321_baseline_hold')}
    after={**read('commit322_delayed_screen'),**read('commit322_delayed_extended')}
    extra=list((ROOT/'experiments').glob('*_commit322_delayed_extra/summary.json'))
    if extra:
        before.update(read('commit322_baseline_extra'));after.update(read('commit322_delayed_extra'))
    result=compare(before,after)
    for pair in result['pairs']:
        pair['first_action_difference']=first_difference(pair)
    b,a=result['before'],result['after']
    repeat_ready=bool(list((ROOT/'experiments').glob('*_commit322_delayed_repeat/summary.json')))
    repeat=compare(read('commit322_baseline_repeat'),read('commit322_delayed_repeat')) if repeat_ready else None
    if repeat:
        from evaluation_protocol import trajectory
        signatures={}
        for pair in result['pairs']+repeat['pairs']:
            key=[]
            for role in ('before','after'):
                replay=ROOT/Path(pair[role+'_result']).parent/'replays'
                paths=[p for p in replay.glob('*.acmi') if not p.stem.endswith('_diagnostic')]
                assert len(paths)==1,paths
                key.append(trajectory(paths[0]))
            pair['trajectory_pair']=key
            signatures.setdefault(tuple(key),[]).append(dict(opponent=pair['opponent'],side=pair['side'],repeat=pair['repeat']))
        duplicate_groups=[v for v in signatures.values() if len(v)>1]
    else:signatures={};duplicate_groups=[]
    passed=(repeat is not None and not repeat['transitions'].get('regressed',0)
            and repeat['before']['counts']['error']==repeat['after']['counts']['error']==0
            and repeat['after']['counts']['win']>repeat['before']['counts']['win']
            and len(result['pairs'])>=42 and b['counts']['error']==0 and a['counts']['win']>b['counts']['win']
            and a['counts']['error']==0 and a['counts']['loss']<=b['counts']['loss']
            and a['two_zero']>=b['two_zero'] and not result['transitions'].get('regressed',0))
    data=dict(repeat_comparison=repeat,effective_trajectory_pairs=len(signatures),duplicate_trajectory_groups=duplicate_groups,
              parent='3.19 / CR8.1_REVENGE /245',candidate='experiments/commit322/delayed',
              comparison=result,local_gate_passed=passed,platform_strength_verified=False,
              platform_holdout_opened=False,seeds_controlled=False)
    (ROOT/'validation/commit322_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 3.22 敌方发射后延迟反击实验','',
           '以3.19为父版；不继承3.20提前首射。当前局新鲜本机雷达与新敌导弹共同确认发射距离后，',
           '至少等待35秒，再允许该目标迎头后续射程48→54km。35秒沿用现有支援窗口；并不声称敌方一定支援35秒。',
           '首射58km、冷目标30km、已识别规避目标44km、来弹防御及原有发射确认规则保留。',
           '所有档案reset清空；不根据名称、对手ID或阵营切换策略。',
           '',f"条件数：{len(result['pairs'])}。原版：{b}。",f'候选：{a}。',
           f"变化：{result['transitions']}。本地发布筛选通过：{passed}。",'',
           f"重复检查：{({k:v for k,v in repeat.items() if k!='pairs'}) if repeat else '尚未完成'}。",
           f"开发条件与重复检查合计的不同轨迹对数：{len(signatures)}；相同轨迹的重复运行不作为独立胜率样本。",'',
           '新样本包括高/低高度策略、近距逃逸、射后规避，以及冻结历史版本。这些均为本地开发对手，不能代表排行榜真实源码。',
           '未控制随机种子，平台前瞻保留组未打开，未测新版本平台ELO。','',
           '|对手|阵营|原版（我方:对手）|候选（我方:对手）|变化|','|---|---|---|---|---|']
    for pair in result['pairs']:
        side=pair['side'];enemy='blue' if side=='red' else 'red'
        def score(r):return f"{r['outcome']} {r[side+'_remaining']}:{r[enemy+'_remaining']}"
        lines.append(f"|{pair['opponent']}|{side}|{score(pair['before'])}|{score(pair['after'])}|{pair['change']}|")
    lines+=['','## 决策分歧证据','']
    for pair in result['pairs']:
        e=pair['first_action_difference']
        if not e:continue
        lines.append(f"- {pair['opponent']} /{pair['side']}，{pair['change']}；首次动作分歧 {e['time']}s，原版 `{e['baseline_path']}:{e['baseline_line']}`，候选 `{e['candidate_path']}:{e['candidate_line']}`。")
        for event in pair['evidence']:
            if event['role']=='after':lines.append(f"  - {event['time']}s {event['event']}，`{event['path']}:{event['line']}`。")
    lines+=['','## 复现','',
            '`python scripts/build_commit322.py`（仅在目标目录不存在时运行）；`python scripts/test_commit322.py`；',
            '`python scripts/report_commit322.py`。逐局evaluate命令、源码指纹和源代码快照保存在实验manifest.json及agent_source中。',
            '完整逐局结果和所有动作差异见validation/commit322_comparison.json。']
    (ROOT/'reports/COMMIT322_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in data.items() if k not in ('comparison','repeat_comparison','duplicate_trajectory_groups')},ensure_ascii=False))
    print(json.dumps({k:v for k,v in result.items() if k!='pairs'},ensure_ascii=False))


if __name__=='__main__':main()
