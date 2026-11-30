"""Matched comparisons for a minimal original-CR8.1 branch."""
import json
from pathlib import Path
from report_cr81_branch import run,compare,counts
ROOT=Path(__file__).resolve().parents[1]

def main():
    base=run('cr81refine_baseline_screen')
    comparisons={}
    for name in ('follow58','interval35','support25'):
        if list((ROOT/'experiments').glob('*_cr81refine_'+name+'_screen/summary.json')):
            comparisons[name]=compare(base,run('cr81refine_'+name+'_screen'))
    selected=None
    if list((ROOT/'experiments').glob('*_cr81refine_support25_holdout/summary.json')) and list((ROOT/'experiments').glob('*_cr81refine_baseline_holdout/summary.json')):
        selected=compare(base+run('cr81refine_baseline_holdout'),run('cr81refine_support25_screen')+run('cr81refine_support25_holdout'))
    evidence=[]
    for pair in (selected or comparisons.get('support25',{})).get('pairs',[]):
        if pair['change']=='unchanged':continue
        a=pair['after'];folder=ROOT/a['local_match_id'];path=folder/(a['side']+'.jsonl')
        events=[];released=[]
        for number,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
            r=json.loads(line)
            for d in r.get('decisions',[]):
                if d.get('launch'):
                    events.append(dict(file=str(path.relative_to(ROOT)),line=number,time=r['time'],decision=d))
                if d.get('reason')=='recovered: close to firing opportunity':
                    missiles=[(n,m) for n,m in r.get('own_missiles',{}).items()
                        if m.get('firing_platform')==d['pid'] and not m.get('active_track_count')
                        and 25<=m.get('time_since_creation',-1)<35]
                    if missiles and len(released)<3:
                        released.append(dict(file=str(path.relative_to(ROOT)),line=number,time=r['time'],
                            jet=d['pid'],missiles=[dict(name=n,age=m['time_since_creation'])for n,m in missiles],decision=d))
        evidence.append(dict(condition=pair['condition'],change=pair['change'],launches=events,
            released_support=released,outcomes=str((folder/'missile_outcomes.json').relative_to(ROOT))))
    data=dict(parent='Actual CR8.1 / SkateGuard 3.6.0 / platform Player 162',screens=comparisons,
        selected=selected,changed_match_evidence=evidence,
        limitations=['Fresh simulations, same scenario/opponent source fingerprint/side. Seeds uncontrolled.',
        'Local ablation selection bias. Synthetic opponents are not leaderboard implementations.',
        'Candidate has no measured platform ELO.'])
    (ROOT/'validation/cr81_refine_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 原版 CR8.1 小幅增强对照','','基线直接使用 releases/SkateGuard_v3_6_0。每个消融只改一个战术参数。',
        '','| 分支 | 同组局数 | 原版胜/平/负 | 改动后胜/平/负 | 逐条件变化 |','|---|---:|---|---|---|']
    for name,v in list(comparisons.items())+([('support25 完整对照',selected)] if selected else []):
        score=lambda c:f'{c["win"]}/{c["draw"]}/{c["loss"]}'
        lines.append(f'| {name} | {sum(v["after"].values())} | {score(v["before"])} | {score(v["after"])} | {v["transitions"]} |')
    lines+=['','## 改动范围','',
        'follow58：后续迎头射程 54→58 km；interval35：远距补射最短间隔 45→35 s；support25：本机非主动导引导弹的支援预算 35→25 s。',
        '最终候选若采用 support25，则不混入另外两项或后续版本策略；首发 62 km、后续 54 km、最近合法目标、60 km/60 s 防御和 45 s 远距补射间隔沿用原版。',
        '25 s 不是导弹必然完成自主制导的物理阈值，而是本轮对照测试的支援预算。不能据此断言所有导弹都无需后续更新。',
        '','## 逐局对照','',
        '| 对手 | 阵营 | 原版 | 候选 | 原版证据 | 候选证据 |','|---|---|---|---|---|---|']
    for pair in (selected or comparisons.get('support25',{})).get('pairs',[]):
        b,a=pair['before'],pair['after'];fmt=lambda r:f'{r["outcome"]} {r["red_remaining"]}:{r["blue_remaining"]}'
        lines.append(f'| {a["opponent"]} | {a["side"]} | {fmt(b)} | {fmt(a)} | {b["local_match_id"]}/result.json:1 | {a["local_match_id"]}/result.json:1 |')
    lines+=['','## 变化场次日志引用','']
    for entry in evidence:
        lines.append(f'- `{entry["condition"]}`：{entry["change"]}。官方命中/脱靶事件：`{entry["outcomes"]}`。')
        for e in entry['launches'][:2]:
            lines.append(f'  - `{e["file"]}:{e["line"]}`，帧秒 {e["time"]}，发射目标 {e["decision"].get("launch_target")}。')
        for e in entry['released_support'][:1]:
            lines.append(f'  - `{e["file"]}:{e["line"]}`，帧秒 {e["time"]}：{e["jet"]} 在导弹年龄 {e["missiles"][0]["age"]:.1f} s 时恢复接近。此为行为变化证据，不能单独证明胜因。')
    lines+=['','## 验证与局限','',
        '完整结果与源码哈希在 validation/cr81_refine_comparison.json；每局保留冻结源码、决策日志、原始帧、官方弹药结果和 ACMI。',
        '同场景、同对手源码、同阵营，但仿真种子未受控。合成压力对手只覆盖部分行为。未测候选平台 ELO，不能承诺线上胜率或榜单排名。',
        '```powershell',r'$env:PYTHONDONTWRITEBYTECODE="1"',r'D:\python312d\python.exe scripts/test_cr81_refine.py',r'D:\python312d\python.exe scripts/report_cr81_refine.py','```']
    audit_path=ROOT/'validation/cr81_refine_release_audit.json'
    if audit_path.exists():
        audit=json.loads(audit_path.read_text(encoding='utf-8'));pkg=audit['package']
        lines+=['','## 提交候选','',
            f'包：`dist/{pkg["current_name"]}`，{pkg["bytes"]} 字节；SHA256 `{pkg["sha256"]}`。',
            f'源码：`{pkg["source_directory"]}`。{audit["executed_checks"]} 项测试执行通过；旧版支援行为在对应回归检查中按预期失败。',
            '实测冻结源码与发布源码一致（仅包命名空间变更）；相对原版 8.1 唯一战术差异为 SUPPORT_S 35→25。ZIP CRC、源码字节和全部历史 ZIP 哈希校验通过。',
            '建议平台名称：CR8.1-refined。尚未上传，平台名称/Player ID/ELO 均未建立对应。']
    (ROOT/'reports/CR81_REFINED_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(screens={k:dict(before=v['before'],after=v['after'],transitions=v['transitions'])for k,v in comparisons.items()},
        selected={k:selected[k] for k in ('before','after','transitions')} if selected else None),indent=2))

if __name__=='__main__':main()
