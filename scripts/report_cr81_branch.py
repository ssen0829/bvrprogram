"""Retain all CR8.1 branch ablations and compare each common condition."""
import collections
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def run(label):
    folders=list((ROOT/'experiments').glob('*_'+label));assert len(folders)==1,label
    f=folders[0];assert(f/'summary.json').exists(),label
    rows=json.loads((f/'matches.json').read_text(encoding='utf-8'))
    meta=json.loads((f/'manifest.json').read_text(encoding='utf-8'))
    paths=sorted(f.glob('[0-9][0-9][0-9]_*'));assert len(paths)==len(rows)
    return [dict(r,local_match_id=str(p.relative_to(ROOT)),opponent_sha256=meta['opponents'][r['opponent']]['sha256'])for r,p in zip(rows,paths)]


def counts(rows):
    c=dict.fromkeys(('win','draw','loss','error'),0);c.update(collections.Counter(r['outcome']for r in rows));return c


def compare(before,after):
    key=lambda r:(r['opponent'],r['side'],r['repeat']);b={key(r):r for r in before};a={key(r):r for r in after}
    assert len(before)==len(after)==len(b)==len(a)and set(b)==set(a)
    order=dict(loss=0,draw=1,win=2);pairs=[]
    for k in b:
        assert b[k]['opponent_sha256']==a[k]['opponent_sha256'],k
        change='improved'if order[a[k]['outcome']]>order[b[k]['outcome']]else'regressed'if order[a[k]['outcome']]<order[b[k]['outcome']]else'unchanged'
        pairs.append(dict(condition=k,before=b[k],after=a[k],change=change))
    return dict(before=counts(before),after=counts(after),transitions=dict(collections.Counter(p['change']for p in pairs)),pairs=pairs)


def main():
    before=run('cr81branch_reference')+run('cr81branch_reference_holdout')
    comparisons={}
    for name,label in [('economy','cr81branch_economy'),('learning_economy','cr81branch_learning'),('selective','cr81branch_selective')]:
        after=run(label)+run(label+'_holdout');comparisons[name]=compare(before,after)
    guard=compare(run('cr81branch_reference'),run('cr81branch_guard'))
    selection=json.loads((ROOT/'validation/cr81_branch_selection.json').read_text(encoding='utf-8'))
    chosen=comparisons[selection['comparison_key']];audit=json.loads((ROOT/'validation/cr81_branch_audit.json').read_text(encoding='utf-8'))
    evidence=json.loads((ROOT/'validation/cr81_full_evidence.json').read_text(encoding='utf-8'))
    trials=[]
    for f in sorted((ROOT/'experiments').glob('*_cr81branch_*')):
        if not(f/'matches.json').exists():continue
        rows=json.loads((f/'matches.json').read_text(encoding='utf-8'))
        trials.append(dict(path=str(f.relative_to(ROOT)),complete=(f/'summary.json').exists(),counts=counts(rows),matches=rows))
    data=dict(baseline='actual CR8.1 / SkateGuard 3.6.0',selection=selection,comparisons=comparisons,guard_only_8_conditions=guard,
        trials=trials,package=audit['package'],platform_elo=dict(baseline_snapshot=2031.21,candidate=None),
        platform_evidence=dict(counts=evidence['counts'],side_counts=evidence['side_counts'],downloaded=evidence['downloaded'],independent_trajectories=evidence['independent_trajectories']),
        limitations=['Same local scenario, source fingerprints and side; seeds not controlled.',
            'Candidate selected on these local tests; not independent strength or platform ELO validation.',
            'Actual CR8.5 and 3.13.0 source included, not reconstructed ranking opponents.',
            'Platform failure causes cannot be confirmed from replay alone; no Player decision logs.'])
    (ROOT/'validation/cr81_branch_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.1 独立支线 / SkateGuard 3.14.0','',
        '用户要求直接以榜首 CR8.1 为基础。基线为 releases/SkateGuard_v3_6_0，已与 dist/CR8.1.zip 的 Python 源码逐字节核对；原包、原源码及线上 Player 未修改。','',
        '## 同组 24 个本地条件','', '| 分支 | 胜 | 平 | 负 | 错误 |','|---|---:|---:|---:|---:|']
    for name,c in [('原版 CR8.1',chosen['before']),('仅全局节弹',comparisons['economy']['after']),('节弹加反应识别',comparisons['learning_economy']['after']),('仅目标反应识别',comparisons['selective']['after'])]:
        lines.append(f'| {name} | {c["win"]} | {c["draw"]} | {c["loss"]} | {c["error"]} |')
    lines+=['',f'最终选择：`{selection["comparison_key"]}`；逐条件变化 `{chosen["transitions"]}`。胜平负之外的飞机数和时长也保留，不能把总数改善解释为所有条件改善。',
        '12 个固定对手红蓝各一场，官方仿真容器按局隔离。对手源码指纹、场景、阵营相同，随机种子未受控；本轮筛选存在过拟合风险。',
        '对手包括真实 8.1、8.4、8.5、3.13.0 历史源码，以及 Guardian、Entry54、Grind、Wall、Demo 和三种手写压力策略。手写样例不能等同平台对手。','',
        '| 对手 | 原版红 / 蓝 | 选中候选红 / 蓝 |','|---|---|---|']
    for opponent in dict.fromkeys(p['before']['opponent']for p in chosen['pairs']):
        def cell(which):return ' / '.join(p[which]['outcome']+f' ({p[which]["red_remaining"]}:{p[which]["blue_remaining"]})'for p in chosen['pairs']if p[which]['opponent']==opponent)
        lines.append(f'| {opponent} | {cell("before")} | {cell("after")} |')
    lines+=['','比分为红:蓝，胜平负为我方视角。原版当前平台 ELO 快照 2031.21，候选尚未评测，ELO 变化缺失。不能根据这些本地结果宣称已超过榜首或已解决某个线上对手。','',
        '## 平台完整证据','',f'本次增量补下 82 份回放，8.1 共 {evidence["downloaded"]} 份回放及 metadata，全体结果 {evidence["counts"]}，只有 {evidence["independent_trajectories"]} 条不同轨迹（含两场自战）。',
        f'红蓝分布：{evidence["side_counts"]}。25 负中，20 条来自四组轨迹、每组重复五次，其余五场各为不同轨迹。',
        '重复败局组：第一组-ver5.2 蓝方、第四次提交v2 蓝方、第二次提交V2测试复测红方、第一组-5.0.11 蓝方。不能把这 20 条记录视为 20 次独立失败。',
        '完整逐行证据见 CR81_BASE_PLATFORM_REVIEW.md。代表性事实：',
        '- match 8529：蓝方两个飞机最后记录均余弹 0；最后一次 blue_1 发射帧 605、约 51.2 km。',
        '- match 8519：红方两个飞机最后记录均余弹 0。',
        '- match 8475：blue_1 最后记录帧 574 尚余 2 发，另一机用完；说明不能把所有败局都归结为过早用完弹。',
        '以上只能支持需要验证的假设；缺少平台逐帧门槛/雷达/决策日志，未断言平台败因已确认。','',
        '## 改动与消融','',
        '以原版 8.1 的 nearest-first、62/54 km、35 秒支持预算和防御为主体；未加入后续版本的开局偏置、角色分工或防御还击。',
        '工程修复：把尚未由观测确认的发射请求计入每目标在空覆盖数，确认后解除预留，失败超时后释放；reset 清空。可构造“1 枚在空 + 1 枚待确认”的场景，原版可能再申请第三枚；回归用例检出旧问题。尚未证明该问题在平台败局中实际发生。',
        '目标反应识别：只有实际确认本机发射、当前新鲜本机雷达看到目标从迎头转为冷向，才记录回避反应；对已观察发射的目标不做被动回避分类，出现反证时撤销标签/撤退。继承的战术是对已识别目标收近到 44 km，再短时撤退，按局清理。',
        f'全局最后两发门槛是否保留：{selection["global_ammo_gate"]}。所有消融结果都在 JSON 中保留；没有按结果删除退步局。','',
        '## 变化条件的本地日志','']
    for p in chosen['pairs']:
        if p['change']=='unchanged':continue
        a=p['after'];path=ROOT/a['local_match_id']/(a['side']+'.jsonl');events=[]
        for number,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
            r=json.loads(line)
            for e in r.get('events',[]):
                if e['event']in ('response_learned','response_revised','fox3'):events.append(dict(line=number,time=r['time'],event=e))
        lines.append(f'- `{p["condition"]}`：{p["before"]["outcome"]} → {a["outcome"]}（{p["change"]}）。')
        for e in events[:3]:lines.append(f'  - `{path.relative_to(ROOT)}:{e["line"]}`，帧秒 {e["time"]}：`{e["event"]}`。')
        lines.append(f'  - 官方命中/脱靶事件：`{a["local_match_id"]}/missile_outcomes.json`。')
    lines+=['','## 交付与校验','',f'{audit["executed_checks"]} 次测试执行通过（含继承用例重复）；原版覆盖数回归按预期失败；发布源码与冻结实测源码一致，ZIP CRC 与源码字节校验通过。',
        f'候选：`{audit["package"]["path"]}`；{audit["package"]["bytes"]} 字节；SHA256 `{audit["package"]["sha256"]}`。',
        '建议单独评测名 CR8.1-plus，不能替换或覆盖原有 CR8.1 的名字/记录。未上传、未创建平台对局。',
        '```powershell',r'$env:PYTHONDONTWRITEBYTECODE="1"',r'$env:PYTHONIOENCODING="utf-8"',
        r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_cr81_branch.py',
        r'D:\python312d\python.exe scripts/review_cr81_full.py',r'D:\python312d\python.exe scripts/report_cr81_branch.py','```']
    (ROOT/'reports/CR81_BRANCH_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(selected=selection['comparison_key'],before=chosen['before'],after=chosen['after'],transitions=chosen['transitions'],runs=len(trials),games=sum(sum(r['counts'].values())for r in trials)),ensure_ascii=False))


if __name__=='__main__':main()
