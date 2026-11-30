"""Keep the full result of every reply experiment; no release inference."""
import json
from pathlib import Path
from report_initiative320 import read,compare
ROOT=Path(__file__).resolve().parents[1]


def main():
    base=read('reply321_baseline_screen')
    branches={name:compare(base,read('reply321_'+name+'_screen'))for name in('range','nearest','both','support')}
    for name in branches:
        if list((ROOT/'experiments').glob('*_reply321_'+name+'_hold')):
            before={**base,**read('reply321_baseline_hold')}
            after={**read('reply321_'+name+'_screen'),**read('reply321_'+name+'_hold')}
            branches[name]=compare(before,after)
    frontal_screen=list((ROOT/'experiments').glob('*_reply321_frontal_fixed_screen/summary.json'))
    frontal_hold=list((ROOT/'experiments').glob('*_reply321_frontal_fixed_hold/summary.json'))
    if frontal_screen and frontal_hold:
        branches['frontal']=compare({**base,**read('reply321_baseline_hold')},{**read('reply321_frontal_fixed_screen'),**read('reply321_frontal_fixed_hold')})
    platform=json.loads((ROOT/'evaluation/reports/3.20.json').read_text(encoding='utf-8'))
    launch_evidence=[]
    rank={'loss':0,'draw':1,'win':2}
    for pair in platform['development']['pairs']:
        if rank[pair['candidate']['result']]>=rank[pair['baseline']['result']]:continue
        for role in ('baseline','candidate'):
            match=pair[role];path=ROOT/match['replay'];time=0
            for number,line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1):
                if line.startswith('#'):
                    try:time=float(line[1:])
                    except ValueError:pass
                if 'CallSign='+match['side']+'_' in line and 'fox3' in line:
                    launch_evidence.append(dict(match_id=match['match_id'],role=role,time=time,line=number,path=match['replay']))
                    break
    decisions={}
    for name,r in branches.items():
        decisions[name]=('rejected_regression' if r['transitions'].get('regressed',0) else 'no_demonstrated_win_gain' if r['after']['counts']['win']<=r['before']['counts']['win'] else 'local_gain_only_platform_unmeasured')
    data=dict(decisions=decisions,platform_first_launch_evidence=launch_evidence,parent='3.19',not_parent='Rejected platform3.20',branches=branches,
        evidence='evaluation/reports/3.20.json',holdout_opened=False,
        limitation='Local development opponents only; no platform strength claim. Seeds uncontrolled.')
    (ROOT/'validation/reply321_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 3.20退步后：观察敌方发射再调整的开发实验','',
        '3.20已确认上传CR8.8/255，开发组32个同条件14胜12平6负，3.19为19胜9平4负。退步不是缺失回放造成，全部32对回放已校验。',
        '','## 证据与假设','',
        '六个退步条件均可见首次发射由3.19的162s/约55km，提前到3.20的156s/约59km。这是已确认轨迹差异，不等于单独证明败因。',
        '对应对局：v9.97蓝11758→12232、红11996→12229；airprofly-v3.36蓝11863→12243、红11768→12244；第一组-ver5.0.22红11930→12221；airprofly-v3.38红12156→12217。',
        '原始发射帧在incoming各match目录replay.acmi；平台身份、分数和回放哈希见evaluation/reports/3.20.json的development.pairs。',
        '待验证假设：开局几何不足以判断战术，应保留3.19开局，只在实时本机雷达和年龄≤3s的新敌导弹共同确认发射距离后调整后续行为。',
        '','## 分支','',
        '- range：已确认目标曾在46–52km或60–70km发射时，对该目标后续迎头射程48→54km；学习规避的44km门限和防御门限仍优先。',
        '- nearest：观察到上述发射特征后，目标分配改为优先几何距离。',
        '- both：组合上述两条。所有分支从3.19复制，3.20首发规则不继承。',
        '- 对手名字和红蓝阵营不用于策略选择；跨局清空，缺失/陈旧/仅队友雷达不分类；敌方飞机raw字段不用于推断。',
        '','|分支|条件|原版胜/平/负/错|分支胜/平/负/错|2:0原/后|变化|','|---|---:|---|---|---|---|']
    for name,r in branches.items():
        lines.append(f"|{name}|{len(r['pairs'])}|{r['before']['counts']}|{r['after']['counts']}|{r['before']['two_zero']}/{r['after']['two_zero']}|{r['transitions']}|")
    lines+=['','## 逐局记录','']
    for name,r in branches.items():
        lines+=[f'### {name}','','|对手|阵营|原版|分支|变化|','|---|---|---|---|---|']
        for p in r['pairs']:
            def cell(x):return f"{x['outcome']} {x['red_remaining']}:{x['blue_remaining']}"
            lines.append(f"|{p['opponent']}|{p['side']}|{cell(p['before'])}|{cell(p['after'])}|{p['change']}|")
        lines+=['','证据引用：','']
        for p in r['pairs']:
            if p['change']=='unchanged':continue
            lines.append(f"- {p['opponent']} /{p['side']}，原版 `{p['before_result']}:1`，分支 `{p['after_result']}:1`。")
            for e in p['evidence']:
                lines.append(f"  - 帧{e['time']}s，{e['event']}；`{e['path']}:{e['line']}`。")
    lines+=['','## 结论边界','',
        '仅开发实验。即使本地有净改善也不认证平台提升；出现退步的分支不推荐直接提交。没有开启平台保留组，没有创建平台对局或修改调度。',
        '不因急于交付而把父版重新打包称为升级；没有满足验证标准时明确不发布。',
        '命令：python scripts/build_reply321.py（目标目录须不存在）；项目venv运行scripts/evaluate.py，参数在冻结实验manifest；python scripts/test_reply321.py；python scripts/report_reply321.py。']
    (ROOT/'reports/REPLY321_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({name:{k:v for k,v in r.items()if k!='pairs'}for name,r in branches.items()},ensure_ascii=False))


if __name__=='__main__':main()
