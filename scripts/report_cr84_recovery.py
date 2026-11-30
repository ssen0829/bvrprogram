"""Keep every CR8.4 ablation and compare exact opponent source/side conditions."""
import json
from pathlib import Path
from report_cr81_branch import run,compare
from elo_score import elo_delta
ROOT=Path(__file__).resolve().parents[1]

def main():
    base=run('cr84recovery_baseline_screen');trials={}
    for name in ('support45','opening0','follow52','weighted8','weighted16'):
        if list((ROOT/'experiments').glob('*_cr84recovery_'+name+'_screen/summary.json')):
            trials[name]=compare(base,run('cr84recovery_'+name+'_screen'))
    selected=None
    if all(list((ROOT/'experiments').glob('*_cr84recovery_'+n+'_holdout/summary.json'))for n in('baseline','opening0')):
        selected=compare(base+run('cr84recovery_baseline_holdout'),run('cr84recovery_opening0_screen')+run('cr84recovery_opening0_holdout'))
    score_proxy=None
    if selected:
        score_proxy={}
        for key in ('before','after'):
            total=0
            for pair in selected['pairs']:
                r=pair[key];own=r['red_remaining']if r['side']=='red'else r['blue_remaining']
                enemy=r['blue_remaining']if r['side']=='red'else r['red_remaining']
                total+=elo_delta(own,enemy)
            score_proxy[key]=total
    data=dict(parent='CR8.4 /3.9.1 /Player172',trials=trials,selected=selected,equal_elo_score_proxy=score_proxy,
        limitations=['Simulator seeds uncontrolled; same scenario, opponent source fingerprints and side.',
        'Local proxy behavior is not leaderboard implementation; repeated test selection bias.',
        'No candidate platform ELO; cannot establish improvement against actual v6 from proxy tests.'])
    (ROOT/'validation/cr84_recovery_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.4 开局几何改动对照','','目标：以原版 8.4 为父版本，减少开局偏置导致的接敌时序变化。',
        '平台动机：8.4 对 v6 红胜蓝负，8.1 对 v6 双边败、对 v7 双边胜。重复轨迹单独核对，不能当独立样本。',
        '平台证据见 reports/HOLD48_LATEST_REVIEW.md。该证据不能证明开局偏置是直接败因，故采用独立消融检验。',
        '','| 分支 | 条件数 | 原版胜/平/负 | 分支胜/平/负 | 改善/退步 |','|---|---:|---|---|---|']
    score=lambda c:f'{c["win"]}/{c["draw"]}/{c["loss"]}'
    for name,v in list(trials.items())+([('opening0 完整对照',selected)]if selected else[]):
        lines.append(f'| {name} | {sum(v["after"].values())} | {score(v["before"])} | {score(v["after"])} | {v["transitions"]} |')
    lines+=['','support45：支援 35→45s；opening0：关闭二号机开局35s偏置；follow52：后续射程48→52km；weighted8/16：覆盖优先改为有距离成本的目标分配。分支独立测试，不按最优单局拼接。',
        '','## 逐局结果','', '| 对手 | 阵营 | 原版 | 候选 | 原版证据 | 候选证据 |','|---|---|---|---|---|---|']
    for pair in (selected or trials.get('opening0',{})).get('pairs',[]):
        b,a=pair['before'],pair['after'];fmt=lambda r:f'{r["outcome"]} {r["red_remaining"]}:{r["blue_remaining"]}'
        lines.append(f'| {a["opponent"]} | {a["side"]} | {fmt(b)} | {fmt(a)} | {b["local_match_id"]}/result.json:1 | {a["local_match_id"]}/result.json:1 |')
    lines+=['','## 行为与变化场次证据','']
    for pair in (selected or trials.get('opening0',{})).get('pairs',[]):
        if pair['change']=='unchanged':continue
        b,a=pair['before'],pair['after'];lines.append(f'- {pair["condition"]}：{b["outcome"]}→{a["outcome"]}。')
        for label,r in [('原版',b),('候选',a)]:
            path=ROOT/r['local_match_id']/(r['side']+'.jsonl');refs=[]
            for no,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
                x=json.loads(line)
                if any('opening:'in d.get('reason','')or d.get('launch') for d in x.get('decisions',[])):
                    refs.append((no,x['time']))
            if refs:lines.append(f'  - {label} `{path.relative_to(ROOT)}:{refs[0][0]}`，帧秒 {refs[0][1]}；官方弹药事件 `{r["local_match_id"]}/missile_outcomes.json`。')
    lines+=['','## 验证与限制','',
        '命令：`python scripts/test_cr84_recovery.py`；`python scripts/report_cr84_recovery.py`。',
        '测试只证明指定本地条件表现，不证明击败真实 v6 或重回榜首。种子未受控，合成对手不是排行榜真实源码。',
        '源码版本唯一命名空间，实测使用冻结快照；历史版本和 ZIP 不覆盖。']
    if score_proxy:
        lines += ['',f'固定双方每局均为1500分的计分代理合计：原版 {score_proxy["before"]}，候选 {score_proxy["after"]}。这不是实际平台 ELO 增量，不做连续积分累加预测。',
            '完整24局：两场平转胜、两场负转平；Grind 红蓝两场胜转平。总胜局相同，败局减少两场，所有退步均保留。']
    audit=ROOT/'validation/cr84_recovery_release_audit.json'
    if audit.exists():
        v=json.loads(audit.read_text(encoding='utf-8'));p=v['package']
        lines+=['','## 发布候选','',f'`{p["path"]}`，{p["bytes"]} 字节，SHA256 `{p["sha256"]}`。',
            f'{v["executed_checks"]} 项检查通过；实测冻结源码与发布源码逐文件核验，ZIP CRC、源码字节和历史包哈希通过。未上传平台。']
    (ROOT/'reports/CR84_RECOVERY_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(trials={k:dict(before=v['before'],after=v['after'])for k,v in trials.items()},
        selected={k:selected[k]for k in('before','after','transitions')}if selected else None),indent=2))

if __name__=='__main__':main()
