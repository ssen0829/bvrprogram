"""Compare all 24 common local conditions and retain rejected ablations."""
import collections
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def run(label):
    folders=list((ROOT/'experiments').glob('*_'+label));assert len(folders)==1,label
    folder=folders[0];assert(folder/'summary.json').exists(),label
    rows=json.loads((folder/'matches.json').read_text(encoding='utf-8'))
    dirs=sorted(folder.glob('[0-9][0-9][0-9]_*'));assert len(rows)==len(dirs)
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    return [dict(r,local_match_id=str(d.relative_to(ROOT)),
        opponent_sha256=manifest['opponents'][r['opponent']]['sha256'])for r,d in zip(rows,dirs)]


def counts(rows):
    c=dict.fromkeys(('win','draw','loss','error'),0);c.update(collections.Counter(r['outcome']for r in rows));return c


def main():
    before=run('reply88_baseline')+run('reply88_baseline_holdout')
    after=run('reply88_opening')+run('reply88_opening_holdout')
    key=lambda r:(r['opponent'],r['side'],r['repeat'])
    bmap={key(r):r for r in before};amap={key(r):r for r in after}
    assert set(bmap)==set(amap) and len(before)==len(after)==len(bmap)==24
    order=dict(loss=0,draw=1,win=2);pairs=[];citations=[]
    for k,b in bmap.items():
        a=amap[k];assert a['opponent_sha256']==b['opponent_sha256'],k
        change='improved'if order[a['outcome']]>order[b['outcome']]else'regressed'if order[a['outcome']]<order[b['outcome']]else'unchanged'
        pairs.append(dict(condition=k,before=b,after=a,change=change))
        if change!='unchanged':
            path=ROOT/a['local_match_id']/(a['side']+'.jsonl');events=[]
            for number,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
                r=json.loads(line)
                for e in r.get('events',[]):
                    if e['event']in ('opponent_launch_profile','fox3'):
                        events.append(dict(line=number,frame_s=r['time'],event=e))
            citations.append(dict(condition=k,path=str(path.relative_to(ROOT)),events=events,
                outcomes=a['local_match_id']+'/missile_outcomes.json'))
    trials=[]
    for folder in sorted((ROOT/'experiments').glob('*_reply88_*')):
        if not(folder/'matches.json').exists():continue
        rows=json.loads((folder/'matches.json').read_text(encoding='utf-8'))
        trials.append(dict(folder=str(folder.relative_to(ROOT)),complete=(folder/'summary.json').exists(),counts=counts(rows),matches=rows))
    audit=json.loads((ROOT/'validation/observed_release_audit.json').read_text(encoding='utf-8'))
    data=dict(baseline='actual CR8.5 / 3.11.0',candidate='3.13.0 / proposed CR8.6, unpublished',
        conditions=24,before=counts(before),after=counts(after),transitions=dict(collections.Counter(p['change']for p in pairs)),
        pairs=pairs,citations=citations,trials=trials,audit=audit['package'],
        platform_elo=dict(before_snapshot=1748.58,after=None,source='incoming/latest_platform_20261129_171108/players_snapshot.json'),
        limitations=['Local seeds not controlled; same scenario, opponent source and side, not a randomized estimate.',
            'Selected and refined on these local conditions; repeated trajectories are not independent validation.',
            'Synthetic pressure policies are not verified platform opponent clones.',
            'Platform v5/first-group sources and Player decision logs unavailable; no claim that those losses are fixed.'])
    (ROOT/'validation/observed_release_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.6 候选 / SkateGuard 3.13.0 复盘与交付','',
        '当前未上传平台。以实际发布的 CR8.5（3.11.0）为对照，使用 8.1 的进攻包线、8.4/8.5 的保护机制和新的开局观测条件分工。','',
        '## 同组本地结果','', '| 版本 | 有效局 | 胜 | 平 | 负 | 错误 |','|---|---:|---:|---:|---:|---:|']
    for name,rows in [('实际 CR8.5',before),('3.13.0 候选',after)]:
        c=counts(rows);lines.append(f'| {name} | {len(rows)-c["error"]} | {c["win"]} | {c["draw"]} | {c["loss"]} | {c["error"]} |')
    lines +=['',f'逐条件变化：`{data["transitions"]}`。每个对手红蓝各一局；对手源码指纹、场景一致，种子未受控。总胜平负之外，比分与时长也保留在 JSON，不表示同为胜局时表现完全相同。',
        '对照版本用于直接对战时只修改了导入包名以避免 Python 模块缓存冲突，审计确认与实际 CR8.5 的所有 Python 源码归一化一致。','',
        '| 对手源码 / 压力样例 | CR8.5 红 / 蓝 | 候选 红 / 蓝 |','|---|---|---|']
    for opponent in dict.fromkeys(r['opponent']for r in before):
        def cell(rows):return ' / '.join(r['outcome']+f' ({r["red_remaining"]}:{r["blue_remaining"]})'for r in rows if r['opponent']==opponent)
        lines.append(f'| {opponent} | {cell(before)} | {cell(after)} |')
    lines+=['','比分为红:蓝，结果为我方视角。8.1、8.4、8.5、7.6 使用真实仓库历史源码；Guardian、Entry54 为固定基准，其余压力样例为手写策略，不能等同平台对手。',
        '平台 ELO：CR8.5 最新快照 1748.58；候选尚未评测，ELO 变化缺失。不能从本地结果推算平台涨分。','',
        '## 新增平台败局与原因边界','',
        '新增 38 局为 24 胜、9 平、5 负，5 负中 4 局执蓝。原始证据见 LATEST_PLATFORM_COLLECTION.md。',
        '- v5：match 9549（红）/9544（蓝）均我方 1:2。对方约 67 km 首射，我方一号机约 56 km 才首射，二号机最后仍余 3 发。',
        '- 原始引用：match_9549/replay.acmi:755（帧 149，对方二号机首射 66734.5 m）；:1064（帧 201，我方一号机首射 56164 m）；:4015（帧 721，我方二号机余弹 3）。完整路径 incoming/latest_platform_20261129_171108/。',
        '- 代码确认远弹防御与防御期间 46 km 还击门槛存在；是否为上述平台败局的主因仍待验证。日志接口 HTTP 403，缺少平台逐帧决策上下文。',
        '- f4v2-ns（9809）与第一组-ver5.2.2（9635）中，我方先首射仍败，说明所有败局不能概括为射程不足。','',
        '## 最终改动','',
        '1. 每局只用新观察到的敌方导弹、本机新鲜雷达航迹，记录对方首次发射时的近似距离；首次看到导弹必须为弹龄 0–3 秒。',
        '2. 画像仅覆盖首次已观察导弹交换后 60 秒内，避免把追击阶段的近距还击误认为开局策略。',
        '3. 有画像且已记录发射距离都在 40–58 km 内时，一号机使用 62/54 km 迎头首射/补射窗口与最近合法目标优先；二号机保持原覆盖分配。无证据或开局出现更远发射则用原 8.5 分工。',
        '4. 保留原防御、近弹禁射、本机雷达约束、发射确认、覆盖限制、导弹实际目标支持和跨局清理。未合入放宽防御还击或推迟逃逸试验。','',
        '这些条件来自本轮调参与回放分析，存在过拟合风险。只确认本地对照收益，不宣称修复 v5 的平台败局。','',
        '## 淘汰与回归','',
        '无条件首轮还击 64/66 km 均对 8.1 新增败局；收窄还击及短时支持方案未得到胜平负收益，未合入。',
        '不限开局时间的画像曾对 baitproxy84 蓝方由胜变平；日志 experiments/20261129_172712_reply88_observed_holdout/005_baitproxy84_blue/blue.jsonl 帧 323 将约 41 km 的迟来还击记录为画像。新增回归 test_late_retaliation_cannot_reclassify_opening 能检出旧候选，修正版不再记录这一晚期画像。',
        f'本轮试验总执行数：{sum(sum(t["counts"].values())for t in trials)}；所有失败/完成状态和逐局结果保留于 validation/observed_release_comparison.json。调参执行数不等于独立样本数。','',
        '## 改善条件的日志引用','']
    for c in citations:
        lines.append(f'- `{c["condition"]}`')
        for e in c['events'][:4]:lines.append(f'  - `{c["path"]}:{e["line"]}`，帧秒 {e["frame_s"]}：`{e["event"]}`。')
        lines.append(f'  - 官方命中/脱靶终结事件：`{c["outcomes"]}`。')
    lines+=['','## 验证与产物','',
        f'{audit["executed_checks"]} 次测试执行通过（包含继承用例重复执行）；覆盖画像时效、本机雷达、矛盾证据、reset、动作合法性、终局规则及官方机动接口。',
        '已验证新回归在旧画像候选上按预期失败；这是本地画像归纳问题，不把旧版战术本身称为工程 bug。',
        f'发布源码与两组冻结仿真源码归一化一致；ZIP CRC 和 Python 源码字节核对通过。1500 步合成观测 p99 {audit["profile"]["p99_ms"]:.3f} ms，不能替代平台超时验证。',
        f'ZIP：`{audit["package"]["path"]}`，{audit["package"]["bytes"]} 字节，SHA256 `{audit["package"]["sha256"]}`。',
        '```powershell',r'$env:PYTHONDONTWRITEBYTECODE="1"',r'$env:PYTHONIOENCODING="utf-8"',
        r'$env:BVR_OBSERVED_AGENT="releases/SkateGuard_v3_13_0/player.py"',
        r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_observed_pressure.py',
        r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_observed_release.py',
        r'D:\python312d\python.exe scripts/report_observed_release.py','```',
        '完整仿真命令、参数、对手源码指纹与冻结源码在各运行目录 manifest.json；复跑 evaluate.py 需 Docker 与官方仿真镜像。']
    (ROOT/'reports/CR86_OBSERVED_RELEASE_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(before=data['before'],after=data['after'],transitions=data['transitions'],trial_executions=sum(sum(t['counts'].values())for t in trials)),ensure_ascii=False))


if __name__=='__main__':main()
