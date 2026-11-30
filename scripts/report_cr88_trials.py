"""Record every tested branch; compare only complete common conditions."""
import json
from pathlib import Path
from report_cr81_branch import run,counts,compare
ROOT=Path(__file__).resolve().parents[1]


def main():
    baseline8=run('cr87_discipline_baseline')
    baseline24=baseline8+run('cr88_baseline_holdout')
    screens={name:compare(baseline8,run('cr88_'+name+'_screen'))for name in(
        'sustain48','steady48','close_skate','reference314','single_cover')}
    comparisons={name:compare(baseline24,run('cr88_'+name+'_screen')+run('cr88_'+name+'_holdout'))for name in(
        'defense48','defense54','follow62')}
    additional=compare(run('cr88_baseline_additional'),run('cr88_follow62_additional'))
    chosen=compare(baseline24+run('cr88_baseline_additional'),
                   run('cr88_follow62_screen')+run('cr88_follow62_holdout')+run('cr88_follow62_additional'))
    trials=[]
    for folder in sorted((ROOT/'experiments').glob('*_cr88_*')):
        if not(folder/'matches.json').exists():continue
        rows=json.loads((folder/'matches.json').read_text(encoding='utf-8'))
        trials.append(dict(path=str(folder.relative_to(ROOT)),complete=(folder/'summary.json').exists(),counts=counts(rows)))
    data=dict(baseline='CR8.7 expected local source /3.15.0',screens_8=screens,comparisons_24=comparisons,
        additional_4=additional,selected_28=chosen,trials=trials,
        limitations=['Same supplied scenario, opponent fingerprints, side and repeat index; simulator seeds not controlled.',
        'Multiple tested variants and reused local conditions introduce selection bias.',
        'Extra four conditions were evaluated after selection direction; not independent platform proof.',
        'Synthetic proxies are not actual leaderboard opponents. Candidate ELO unmeasured.'])
    (ROOT/'validation/cr88_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.8 本地逐条件比较','',
        '全部已完成测试保留；比分为红:蓝，胜平负按被测 Agent 阵营计算。种子未受控。','',
        '| 分支 | 条件数 | 胜 | 平 | 负 | 错误 | 变化 |','|---|---:|---:|---:|---:|---:|---|']
    for name,v in [('baseline28',dict(after=chosen['before'],transitions={})),*screens.items(),*comparisons.items(),('selected28',chosen)]:
        c=v['after'];lines.append(f'| {name} | {sum(c.values())} | {c["win"]} | {c["draw"]} | {c["loss"]} | {c["error"]} | {v["transitions"]} |')
    lines+=['','## 最终分支逐局','', '| 对手 | 阵营 | 原版 | 候选 | 变化 | 原版证据 | 候选证据 |','|---|---|---|---|---|---|---|']
    for p in chosen['pairs']:
        b,a=p['before'],p['after']
        score=lambda r:f'{r["outcome"]} {r["red_remaining"]}:{r["blue_remaining"]}'
        lines.append(f'| {b["opponent"]} | {b["side"]} | {score(b)} | {score(a)} | {p["change"]} | {b["local_match_id"]}/result.json:1 | {a["local_match_id"]}/result.json:1 |')
    (ROOT/'reports/CR88_MATCH_TABLE.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(before=chosen['before'],after=chosen['after'],transitions=chosen['transitions'],additional=additional['after']),indent=2))


if __name__=='__main__':main()
