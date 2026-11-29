"""Report only genuinely comparable completed games; retain failed attempts."""
import json
from pathlib import Path
from report_cr81_branch import run,counts,compare

ROOT=Path(__file__).resolve().parents[1]


def main():
    baseline=run('merge8184_reference84')
    candidate=run('merge8184_nearest8184')+run('merge8184_nearest_holdout')
    valid=[r for r in baseline if r['outcome']!='error']
    key=lambda r:(r['opponent'],r['side'],r['repeat'])
    keys=set(map(key,valid))
    paired=compare(valid,[r for r in candidate if key(r)in keys])
    trials={label:dict(counts=counts(run(label)),matches=run(label))for label in (
        'merge8184_balanced8184','merge8184_support','merge8184_support_holdout')}
    audit=json.loads((ROOT/'validation/merge8184_release_audit.json').read_text(encoding='utf-8'))
    data=dict(baseline='Actual CR8.4 / 3.9.1, namespace-only reference copy',
              candidate='SkateGuard 3.15.0 / proposed CR8.7',
              baseline_attempts=dict(counts=counts(baseline),matches=baseline),
              candidate_all_24=dict(counts=counts(candidate),matches=candidate),
              comparable_completed_conditions=paired,
              baseline_missing_conditions=[r for r in baseline if r['outcome']=='error'],
              discarded_trials=trials,package=audit['package'],
              platform_elo=dict(cr81_snapshot=2031.21,cr84_snapshot=1994.37,cr86_snapshot=1594.98,candidate=None),
              limitations=[
                  'Only 15 completed matched conditions; nine baseline attempts errored after Docker engine shutdown.',
                  'Docker log reports not enough space on disk; C drive free space observed about 117 MB.',
                  'Do not treat infrastructure errors as wins/losses or borrow missing baseline outcomes from other tests.',
                  'Same scenario, opponent fingerprint and side; simulator seed is not controlled.',
                  'Candidate selection used these tests; no independent validation or measured platform ELO.',
                  'Local proxies are not the actual leaderboard opponents.',
                  'No common opponent ID plus side across CR8.6 and CR8.1/8.4 in downloaded platform records.'
              ])
    (ROOT/'validation/merge8184_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.1 / CR8.4 合并候选逐局对照','',
        '完整结论与限制见 MERGE8184_RELEASE_REVIEW.md；此表由实际 matches.json 生成。',
        '只比较双方均完成、对手源码指纹与阵营一致的 15 个条件。种子未受控。',
        '', '| 对手 | 阵营 | 原版 8.4 | 合并版 | 变化 | 原版记录 | 候选记录 |',
        '|---|---|---|---|---|---|---|']
    for p in paired['pairs']:
        b,a=p['before'],p['after']
        score=lambda r:f"{r['outcome']} ({r[r['side']+'_remaining']}:{r[('blue'if r['side']=='red'else'red')+'_remaining']})"
        lines.append(f"| {b['opponent']} | {b['side']} | {score(b)} | {score(a)} | {p['change']} | {b['local_match_id']}/result.json:1 | {a['local_match_id']}/result.json:1 |")
    lines+=['','## 原版未完成条件','']
    lines +=[f"- {r['opponent']} / {r['side']}：error；{r['local_match_id']}/console.log。"for r in baseline if r['outcome']=='error']
    (ROOT/'reports/MERGE8184_MATCH_TABLE.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(candidate=counts(candidate),paired_before=paired['before'],paired_after=paired['after'],transitions=paired['transitions']),indent=2))


if __name__=='__main__':main()
