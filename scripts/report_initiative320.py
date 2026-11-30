"""Complete comparison with exact opponent-source matching and evidence lines."""
import collections
import json
from pathlib import Path
from report_response319 import summary
ROOT=Path(__file__).resolve().parents[1]


def read(label):
    roots=list((ROOT/'experiments').glob('*_'+label));assert len(roots)==1,(label,roots)
    root=roots[0];assert(root/'summary.json').exists(),f'Incomplete experiment {root}'
    rows=json.loads((root/'matches.json').read_text(encoding='utf-8'))
    manifest=json.loads((root/'manifest.json').read_text(encoding='utf-8'))
    folders=sorted(p for p in root.iterdir()if p.is_dir()and p.name[:3].isdigit())
    assert len(rows)==len(folders)==len(manifest['opponents'])*2*manifest['arguments']['repeats']
    result={}
    for folder,r in zip(folders,rows):
        key=(r['opponent'],r['side'],r['repeat'])
        assert key not in result
        result[key]=dict(row=r,folder=folder,opponent=manifest['opponents'][r['opponent']],root=root)
    return result


def compare(baseline,candidate):
    assert baseline.keys()==candidate.keys(),(baseline.keys(),candidate.keys())
    pairs=[];rank={'error':-1,'loss':0,'draw':1,'win':2}
    for k,b in baseline.items():
        a=candidate[k];assert a['opponent']==b['opponent'],k
        delta=rank[a['row']['outcome']]-rank[b['row']['outcome']]
        evidence=[]
        for role,x in(('before',b),('after',a)):
            path=x['folder']/(k[1]+'.jsonl')
            for n,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
                record=json.loads(line)
                for e in record.get('events',[]):
                    if e.get('event')in('opening_geometry_confirmed','response_learned','reply_profile'):
                        evidence.append(dict(role=role,path=str(path.relative_to(ROOT)),line=n,time=record['time'],event=e))
        pairs.append(dict(opponent=k[0],side=k[1],repeat=k[2],before=b['row'],after=a['row'],
            change='improved'if delta>0 else'regressed'if delta<0 else'unchanged',
            before_result=str((b['folder']/'result.json').relative_to(ROOT)),after_result=str((a['folder']/'result.json').relative_to(ROOT)),evidence=evidence))
    return dict(before=summary(pairs,'before'),after=summary(pairs,'after'),
                transitions=dict(collections.Counter(p['change']for p in pairs)),pairs=pairs)


def main():
    baseline=read('initiative320_baseline_screen')
    screens={name:compare(baseline,read('initiative320_'+name+'_screen'))
             for name in('first62','nearest','first62nearest','headon62','teamheadon')}
    before={**baseline,**read('initiative320_baseline_hold')}
    after={**read('initiative320_teamheadon_screen'),**read('initiative320_teamheadon_holdA'),**read('initiative320_teamheadon_holdB')}
    if list((ROOT/'experiments').glob('*_initiative320_baseline_holdC')):
        before.update(read('initiative320_baseline_holdC'));after.update(read('initiative320_teamheadon_holdC'))
    selected=compare(before,after)
    data=dict(parent='releases/SkateGuard_v3_19_0',candidate='experiments/initiative320/teamheadon',
        screens=screens,selected=selected,
        caveats=['No controlled mission seeds. Exact scenario/side/opponent source comparison only.',
                 'Synthetic pressure opponents are not leaderboard source clones.',
                 'Candidate platform ELO and actual v7c/v7d wins are unmeasured.'])
    (ROOT/'validation/initiative320_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 3.20 编队首发时序候选复盘','','## 平台证据与假设','',
        '三版本平台对照见 THREE_REVENGE_COMPARISON.md。最新3.19对应CR8.1_REVENGE（截图关联，平台包哈希未提供）。',
        '蓝方v7c对局11731首发约55km，v2对局11795首发约59km且胜；对第一组ver6.1.6，3.19对局12027蓝方1:2，v2对局11991蓝方2:1。',
        '这些差异支持检查首发时序，尚不证明它是败因。回放位置、帧、日志行与完整发射列表保存在 validation/three_revenge_comparison.json。',
        '','## 最终行为','',
        '- 首次无发射记录时，仅本机当前雷达目标迎角≤15°的近乎正面迎头几何允许62km首发；其他首发仍58km。',
        '- 只有实际我方导弹确认首次发射后，才共享这次交火几何。若确认是迎头开局，未首发的僚机也可用62km首发。',
        '- 初始斜向交火保持原58km；后续48km、冷目标30km、目标覆盖限制、发射结算、来弹防御和3.19响应学习保留。',
        '- 档案不读取对手名称、排行榜、对方源码或跨局文件；红蓝使用同一逻辑，reset清空。',
        '','## 消融与筛选','','| 分支 | 原版 | 分支 | 改善/退步 |','|---|---|---|---|']
    for name,r in screens.items():
        lines.append(f"| {name} | {r['before']['counts']} | {r['after']['counts']} | {r['transitions']} |")
    lines+=['',f"完整条件 {len(selected['pairs'])}，两侧分别核对。",f"原版 `{selected['before']}`。",f"候选 `{selected['after']}`。",f"变化 `{selected['transitions']}`。",'',
        '| 对手 | 阵营 | 原版 | 候选 | 变化 |','|---|---|---|---|---|']
    for p in selected['pairs']:
        def score(r):return f"{r['outcome']} {r['red_remaining']}:{r['blue_remaining']}"
        lines.append(f"| {p['opponent']} | {p['side']} | {score(p['before'])} | {score(p['after'])} | {p['change']} |")
    lines+=['','## 变化局证据','']
    for p in selected['pairs']:
        b,a=p['before'],p['after']
        if p['change']=='unchanged'and(b['red_remaining'],b['blue_remaining'])==(a['red_remaining'],a['blue_remaining']):continue
        lines.append(f"- {p['opponent']} / {p['side']}：{p['change']}。原版 `{p['before_result']}:1`，候选 `{p['after_result']}:1`。")
        for e in p['evidence']:lines.append(f"  - {e['role']}，帧{e['time']}s，{e['event']}；`{e['path']}:{e['line']}`。")
    lines+=['','## 研究、验证与限制','',
        '已联网读取三篇BVR研究的公开摘要，来源和适用范围见 BVR320_RESEARCH.md。未声称训练神经网络或复现论文结果。',
        '本地实测不能证明击败平台v7c/v7d，也不保证红蓝必胜或2:0。种子未受控；合成压力对手仅检查部分行为。',
        '平台只读，未创建比赛、修改配对调度或上传Agent。新版本平台ELO尚未测量。',
        '动作合法性、导弹确认、跨局状态与退化防御检查：scripts/test_initiative320.py及发布审计。',
        '复现：构建脚本 scripts/build_initiative320.py、scripts/build_headon320.py、scripts/build_teaminitiative320.py；每局运行参数与冻结源码在对应实验manifest。',
        '最终汇总：python scripts/report_initiative320.py。历史发布目录和ZIP不覆盖。']
    (ROOT/'reports/INITIATIVE320_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in selected.items()if k!='pairs'},ensure_ascii=False))


if __name__=='__main__':main()
