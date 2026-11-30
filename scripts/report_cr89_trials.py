"""Compare complete tactical trials, retaining failures and exact conditions."""
import json
from pathlib import Path
from report_cr81_branch import run,counts,compare
ROOT=Path(__file__).resolve().parents[1]

def main():
    base=run('cr88_follow62_screen')+run('cr88_follow62_holdout')
    trials={}
    for name in ['boundary','terminal','split','notch','contact','press_boundary','energy']:
        screen=list((ROOT/'experiments').glob('*_cr89_'+name+'_screen/summary.json'))
        if not screen:continue
        after=run('cr89_'+name+'_screen')
        hold=list((ROOT/'experiments').glob('*_cr89_'+name+'_holdout/summary.json'))
        before=base[:8]
        if hold:after+=run('cr89_'+name+'_holdout');before=base
        trials[name]=compare(before,after)
    evidence=[]
    for name,v in trials.items():
        for pair in v['pairs']:
            a=pair['after'];path=ROOT/a['local_match_id']/(a['side']+'.jsonl')
            selected=[]
            for line,text in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
                r=json.loads(text)
                ds=[d for d in r.get('decisions',[]) if 'boundary escape' in d.get('reason','')]
                if ds:selected.append(dict(line=line,time=r['time'],decisions=ds))
            if selected:evidence.append(dict(trial=name,match=a['local_match_id'],log=str(path.relative_to(ROOT)),
                frames=len(selected),first=selected[0],last=selected[-1]))
    data=dict(baseline='CR8.8 / 3.16.0',trials=trials,boundary_execution=evidence,
        limitations=['Simulator seeds uncontrolled; same scenario, side and fingerprinted opponent source.',
        'Local sample reuse and strategy selection bias; no candidate platform ELO.',
        'Handwritten pressure opponents are not leaderboard implementations.'])
    (ROOT/'validation/cr89_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.9 战术实验记录','','所有分支保留，无平台强度承诺。胜平负按被测方视角。',
        '','| 分支 | 有效局数 | 8.8 胜/平/负 | 分支胜/平/负 | 改善/退步 |','|---|---:|---|---|---|']
    for name,v in trials.items():
        score=lambda c:f'{c["win"]}/{c["draw"]}/{c["loss"]}'
        lines.append(f'| {name} | {sum(v["after"].values())-v["after"]["error"]} | {score(v["before"])} | {score(v["after"])} | {v["transitions"]} |')
    lines+=['','## 解释与限制','',
        'boundary 将独立决策中的 EXTEND 接到侧向边界避让；25 km/25 s 内的逼近威胁仍优先直接逃逸。',
        'terminal 按己方导弹位置与已见目标距离控制支援；split 协调两机目标；notch 远距侧切、近距后撤；contact 延长首接敌侧向接近；press_boundary 将边界修复与 48 km/48 s 防御触发组合。',
        '导弹配置 uplink_required=false 只能说明不强制上行链路；配置仍有上行接收器，不能据此断言持续更新无用。',
        '同场景、同对手源码哈希和阵营可比，但种子未受控。合成对手只覆盖部分行为。没有平台 ELO 变化记录。',
        '','## 实际边界决策引用','']
    for e in evidence:
        lines.append(f'- {e["trial"]}，局 `{e["match"]}`：`{e["log"]}:{e["first"]["line"]}`，帧秒 {e["first"]["time"]}，共 {e["frames"]} 帧。')
    lines+=['','## 测试命令','','```powershell',
        r'$env:PYTHONDONTWRITEBYTECODE="1"',r'D:\python312d\python.exe scripts/test_cr89_tactical.py',
        r'D:\python312d\python.exe scripts/report_cr89_trials.py','```','',
        '完整逐局原版/候选结果和文件引用见 validation/cr89_comparison.json。所有实验目录保留源码快照、metadata、决策、原始帧和回放。']
    lines+=['','## 本轮结论','',
        '本轮没有达到用户要求的明显增强；不生成新的 CR8.9 发布包，不覆盖 CR8.8。',
        'boundary 的完整 24 局胜平负逐条件均与 CR8.8 相同，不能把已有胜局算作新收益。',
        'terminal 虽改变了部分交战轨迹，却净减少三胜；notch/contact 也出现退步。',
        'press_boundary 需按完整结果判定，已经观察到对原版 CR8.1 的红蓝新败局，因此不推荐提交。',
        'energy 用发射高度/速度收紧远射门槛，在本轮对原版 CR8.4 红方出现新败局；未作为发布策略。',
        '边界实验 commit 会先记录基类选择再记录覆盖后的选择；日志可能同帧同机出现两条，最后一条才是最终选择。未将该实验作为生产版本。',
        '','## 下一步应解决的证据缺口','',
        '对原版 8.1 红方基线中八枚己方导弹全部为 missed：',
        '`experiments/20261129_202442_cr88_follow62_screen/002_SkateGuard_v3_6_0_red/missile_outcomes.json:2` 起逐弹保留官方 missed 事件，最近脱靶距离仍约 4.7 km。',
        '这支持检查射击几何/目标回避后再入时机；无法单凭脱靶距离确定制导丢失或能量不足。下一轮应结合每弹速度、目标转向、支援状态逐帧诊断，再提出新机制。']
    lines+=['','逐弹结构化证据：`validation/cr89_launch_evidence.json`。重建命令：','',
        '```powershell',
        r'D:\python312d\python.exe scripts/diagnose_launch_energy.py experiments/20261129_202442_cr88_follow62_screen/002_SkateGuard_v3_6_0_red --side red --output validation/cr89_launch_evidence.json',
        '```','',
        '测试：scripts/test_cr89_tactical.py 共 10 项通过；边界分支另跑 test_agent.py 的 6 项接口/状态用例通过。',
        '实验源码生成器：scripts/build_cr89_trials.py、build_cr89_notch.py、build_cr89_contact.py、build_cr89_pressure.py、build_cr89_energy.py。']
    (ROOT/'reports/CR89_TACTICAL_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:dict(before=v['before'],after=v['after'],transitions=v['transitions'])for k,v in trials.items()},indent=2))

if __name__=='__main__':main()
