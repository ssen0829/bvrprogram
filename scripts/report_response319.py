"""Compare frozen response-learning experiments; retain every regression."""
import collections
import argparse
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def read(label):
    paths=list((ROOT/'experiments').glob('*_'+label))
    assert len(paths)==1,(label,paths)
    root=paths[0]
    rows=json.loads((root/'matches.json').read_text(encoding='utf-8'))
    manifest=json.loads((root/'manifest.json').read_text(encoding='utf-8'))
    # An interrupted screen cannot accidentally count as a complete comparison.
    assert len(rows)==len(manifest['arguments']['opponents'])*2*manifest['arguments']['repeats']
    return root,rows,manifest


def compare(base_label,candidate_label):
    bpath,br,bm=read(base_label);apath,ar,am=read(candidate_label)
    assert bm['opponents']==am['opponents'],'opponent source fingerprints differ'
    paired=[]
    key=lambda r:(r['opponent'],r['side'],r['repeat'])
    before={key(r):r for r in br};after={key(r):r for r in ar}
    assert before.keys()==after.keys()
    rank={'error':-1,'loss':0,'draw':1,'win':2}
    for k,b in before.items():
        a=after[k];index=list(before).index(k)
        bdir=sorted(p for p in bpath.iterdir()if p.is_dir()and p.name[:3].isdigit())[index]
        adir=sorted(p for p in apath.iterdir()if p.is_dir()and p.name[:3].isdigit())[index]
        logs=[]
        for directory,row in ((bdir,b),(adir,a)):
            path=directory/(row['side']+'.jsonl')
            for n,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
                d=json.loads(line)
                for e in d.get('events',[]):
                    if e.get('event')in('response_learned','adaptive_withdrawal'):
                        logs.append(dict(source=str(path.relative_to(ROOT)),line=n,time=d['time'],event=e))
        delta=rank[a['outcome']]-rank[b['outcome']]
        paired.append(dict(opponent=k[0],side=k[1],repeat=k[2],before=b,after=a,
            change='improved'if delta>0 else'regressed'if delta<0 else'unchanged',
            baseline_result=str((bdir/'result.json').relative_to(ROOT)),candidate_result=str((adir/'result.json').relative_to(ROOT)),evidence=logs))
    return dict(baseline_label=base_label,candidate_label=candidate_label,pairs=paired)


def summary(pairs,field):
    rows=[p[field]for p in pairs]
    return dict(counts={k:sum(r['outcome']==k for r in rows)for k in('win','draw','loss','error')},
        side_counts={s:dict(collections.Counter(r['outcome']for r in rows if r['side']==s))for s in('red','blue')},
        two_zero=sum(r['outcome']=='win'and r[r['side']+'_remaining']==2 and
                     r[('blue'if r['side']=='red'else'red')+'_remaining']==0 for r in rows))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--variant',choices=('broad','oblique','profile'),default='broad');args=parser.parse_args()
    screens=[compare('response319_baseline','response319_'+n)for n in('active','active60','active60nowithdraw')]
    if args.variant in ('oblique','profile'):screens.append(compare('response319_baseline','response319_oblique_screen'))
    if args.variant=='profile':screens.append(compare('response319_baseline','response319_profile_screen'))
    chosen='response319_'+args.variant+'_'if args.variant!='broad'else'response319_selected_'
    holds=[compare('response319_baseline_hold'+s,chosen+'hold'+s)for s in('A','B')]
    extra=list((ROOT/'experiments').glob('*_response319_baseline_holdC'))
    if extra:holds.append(compare('response319_baseline_holdC',chosen+'holdC'))
    pairs=screens[-1]['pairs']+[p for h in holds for p in h['pairs']]
    data=dict(variant=args.variant,screens=screens,holdouts=holds,selected=dict(before=summary(pairs,'before'),after=summary(pairs,'after'),
        transitions=dict(collections.Counter(p['change']for p in pairs)),pairs=pairs),
        limitations=['Mission seeds not controlled; same scenario, side and opponent fingerprints only.',
                      'Synthetic opponents are not leaderboard source clones.',
                      'No platform ELO measurement for new candidate.'])
    if args.variant=='profile':
        data['rejected_variants']={}
        for name in('response319','oblique319'):
            previous=json.loads((ROOT/f'validation/{name}_comparison.json').read_text(encoding='utf-8'))
            data['rejected_variants'][name]={k:v for k,v in previous['selected'].items()if k!='pairs'}
    stem=args.variant+'319'if args.variant!='broad'else'response319'
    (ROOT/f'validation/{stem}_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 3.19 响应学习候选对照','','父版本：3.18（CR8.4 recovery）。平台证据：RESPONSE319_PLATFORM_REVIEW.md。',
        '','## 假设与检查','','已开火且迅速转冷的对手也应被记录；有效发射后4–35s、同机实时雷达可见、初始迎角≤60°、后续≥110°才识别。',
        '识别后对该目标将后续射击限制在44km以内；其他目标维持原策略。取消学习模块附加的35s固定脱离，来弹防御与正常导弹支援仍生效。',
        '每个目标只用当前局合法观测，不读取对手名称、排行或源码，不跨局保存学习。',
        '','| 分支 | 原版胜/平/负/错 | 候选胜/平/负/错 | 变化 |','|---|---|---|---|']
    if args.variant=='oblique':
        lines[6]='最终分支只对首次已确认发射、初始迎角15–60°的已开火敌机启用新响应识别。4–35s内本机实时雷达观察到迎角转至≥110°才记录。正面主动对射、后续主动交火保留3.18策略。'
        lines[7]='已确认的主动斜向规避目标使用44km后续射程、免除学习模块附加固定脱离；原被动目标的35s脱离保持不变。来弹防御与正常导弹支援始终保留。'
    elif args.variant=='profile':
        lines[6]='最终分支记录每个目标首次已确认发射时的交火迎角。首次为15–60°的斜向主动目标，才允许根据后续4–35s内本机实时雷达看到的转冷（≥110°）启用新策略；首次正面对射维持3.18策略。'
        lines[7]='主动斜向规避目标使用44km后续射程、免除学习模块附加固定脱离；原被动目标的35s脱离保持不变。来弹防御与正常导弹支援始终保留。首次档案按目标维护，队友或后续齐射可补充证据，重置时清空。'
    for s in screens:
        lines.append(f"| {s['candidate_label']} | {summary(s['pairs'],'before')['counts']} | {summary(s['pairs'],'after')['counts']} | {dict(collections.Counter(p['change']for p in s['pairs']))} |")
    lines+=['',f"完整可比条件数：{len(pairs)}。",f"原版：`{data['selected']['before']}`。",f"候选：`{data['selected']['after']}`。",f"变化：`{data['selected']['transitions']}`。",'',
        '| 对手 | 阵营 | 原版 | 候选 | 变化 |','|---|---|---|---|---|']
    for p in pairs:
        def score(r):return f"{r['outcome']} {r['red_remaining']}:{r['blue_remaining']}"
        lines.append(f"| {p['opponent']} | {p['side']} | {score(p['before'])} | {score(p['after'])} | {p['change']} |")
    lines+=['','## 变化局与学习日志引用','']
    for p in pairs:
        if p['change']=='unchanged' and p['before'].get('red_remaining')==p['after'].get('red_remaining')and p['before'].get('blue_remaining')==p['after'].get('blue_remaining'):continue
        lines.append(f"- {p['opponent']} / {p['side']}：{p['change']}；原版 `{p['baseline_result']}:1`，候选 `{p['candidate_result']}:1`。")
        for e in p['evidence']:
            lines.append(f"  - 帧 {e['time']}s：{e['event']}；`{e['source']}:{e['line']}`。")
    lines+=['','## 结论边界','','以上为本地实测，尚未测得候选平台 ELO，不能推断全部对手红蓝必胜或保证2:0。',
        '双方场景/阵营/对手源码指纹一致，但仿真种子未受控。只记录条件级改善，不声称统计显著。',
        '复现：运行 scripts/build_response319.py（仅在目标目录不存在时），scripts/evaluate.py（参数保存在各实验manifest），scripts/report_response319.py。']
    if args.variant=='profile':
        lines+=['','被拒绝分支的完整28条件结果（不能只看初筛）：']
        for name,r in data['rejected_variants'].items():
            lines.append(f"- {name}：{r['before']['counts']} → {r['after']['counts']}，变化 {r['transitions']}；完整证据 `validation/{name}_comparison.json`。")
        lines+=['','最终构建：依次 scripts/build_response319.py、scripts/build_oblique319.py、scripts/build_profile319.py（目标目录须不存在）；报告 scripts/report_response319.py --variant profile。',
                '每个分支都从历史父版本复制，旧版本保持不变。新候选是否发布取决于 scripts/release_profile319.py 的完整条件检查。']
    (ROOT/f'reports/{stem.upper()}_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in data['selected'].items()if k!='pairs'},ensure_ascii=False))


if __name__=='__main__':main()
