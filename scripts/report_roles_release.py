"""Report the chosen hybrid, all adverse cells and platform evidence limits."""
import collections
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def run(label):
    folders=list((ROOT/'experiments').glob('*_'+label));assert len(folders)==1,(label,folders)
    folder=folders[0];rows=json.loads((folder/'matches.json').read_text(encoding='utf-8'))
    assert (folder/'summary.json').exists(),label
    paths=sorted(folder.glob('[0-9][0-9][0-9]_*'));assert len(rows)==len(paths)
    return [dict(r,source=str(folder.relative_to(ROOT)/'matches.json'),local_match_id=str(p.relative_to(ROOT)))for r,p in zip(rows,paths)]


def counts(rows):
    result=dict.fromkeys(('win','draw','loss','error'),0)
    result.update(collections.Counter(r['outcome']for r in rows));return result


def main():
    before=run('cr86_balanced')+run('cr86_balanced_extra')
    after=run('hybrid87_lead_pressure')+run('hybrid87_lead_validation')
    key=lambda r:(r['opponent'],r['side'],r['repeat'])
    after_keys={key(r)for r in after};before=[r for r in before if key(r)in after_keys]
    assert len(before)==len(after)==len(after_keys)==20
    assert {key(r)for r in before}==after_keys
    score=dict(win=2,draw=1,loss=0,error=-1)
    pairs=[];citations=[]
    for b in before:
        a=next(r for r in after if key(r)==key(b))
        change='improved'if score[a['outcome']]>score[b['outcome']]else'regressed'if score[a['outcome']]<score[b['outcome']]else'unchanged'
        pairs.append(dict(condition=key(b),before=b,after=a,change=change))
        if change!='unchanged':
            path=ROOT/a['local_match_id']/(a['side']+'.jsonl');events=[]
            for number,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
                row=json.loads(line)
                for event in row.get('events',[]):
                    if event['event']=='fox3':events.append(dict(line=number,time=row['time'],event=event))
            citations.append(dict(condition=key(b),change=change,file=str(path.relative_to(ROOT)),shots=events,
                authoritative_outcomes=a['local_match_id']+'/missile_outcomes.json'))
    reference={n:run(label)for n,label in [('CR8.1','hybrid87_cr81_reference'),('CR8.4','hybrid87_cr84_reference'),('CR8.5','hybrid87_cr85_reference')]}
    refkeys={key(r)for r in reference['CR8.5']}
    assert all({key(r)for r in rows}==refkeys for rows in reference.values())
    selected_ref=[r for r in after if key(r)in refkeys];assert len(selected_ref)==8
    audit=json.loads((ROOT/'validation/roles_release_audit.json').read_text(encoding='utf-8'))
    trials=json.loads((ROOT/'validation/hybrid_trials.json').read_text(encoding='utf-8'))
    final=run('hybrid87_final_source')
    data=dict(baseline='Actual CR8.5 / SkateGuard 3.11.0',candidate='Experimental roles62 / SkateGuard 3.12.0, regression observed; not recommended upgrade',
        same_20_conditions=dict(before=counts(before),after=counts(after),paired_matches=pairs),
        transitions=dict(collections.Counter(p['change']for p in pairs)),
        same_8_reference_conditions={**{n:dict(counts=counts(rows),matches=rows)for n,rows in reference.items()},
            'candidate':dict(counts=counts(selected_ref),matches=selected_ref)},
        final_source_vs_actual_cr85=dict(counts=counts(final),matches=final),
        citations=citations,package=audit['package'],platform_elo_change=None,
        trials_finished=sum(r['complete']for r in trials['runs']),trials_total=len(trials['runs']),
        limitations=['Baseline uses frozen CR8.5 run from this session, same local scenario and opponent sources/sides.',
            'Local seeds not controlled; mission repeatability not guaranteed. Historical platform seeds stored but not paired.',
            'Candidate selected on these trials: overfitting and adversarial cycles remain possible.',
            'No actual latest platform opponent source; synthetic pressure policy is not a verified clone.',
            'Two prior win conditions became draws. No claim of universal dominance or measured platform ELO improvement.'])
    (ROOT/'validation/hybrid_release_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    b=counts(before);a=counts(after)
    lines=['# 三版互补分工实验 / SkateGuard 3.12.0：出现退步，不作为正式升级','',
        f'实验包：`{audit["package"]["path"]}`；源码：`releases/SkateGuard_v3_12_0/`。原拟 CR8.6，因对旧版 7.6 出现新败局，改为实验标记，不推荐替代当前正式版。当前实际 CR8.5 仍是 3.11.0，未混用此前未发布的 3.10.0。','',
        '## 结果与实际取舍','', '| 同组本地条件 | 实际 CR8.5 | 新候选 |','|---|---|---|',
        f'| 有效局 / 错误局 | {20-b["error"]} / {b["error"]} | {20-a["error"]} / {a["error"]} |',
        f'| 胜 / 平 / 负 | {b["win"]} / {b["draw"]} / {b["loss"]} | {a["win"]} / {a["draw"]} / {a["loss"]} |',
        '| 平台 ELO 改善 | — | 未评测 |','',
        f'条件转移：{data["transitions"]}。改善和退步均保留。对真实 8.4 红蓝两胜；对真实 8.1 一胜一平。最终发布源码对真实 8.5 另跑红蓝两场：{counts(final)}。',
        '旧版基线来自本轮已冻结的实际 8.5 对照（cr86_balanced / cr86_balanced_extra）；对手源码、场景、阵营一致，种子未受控。当前 20 条来自原 22 条中去掉未在本轮候选复测的 3.7 两场，未按结果选择删除。','',
        '| 对手源码 | CR8.5 红 / 蓝 | 候选红 / 蓝 |','|---|---|---|']
    for opponent in dict.fromkeys(r['opponent']for r in before):
        def cell(rows):return ' / '.join(r['outcome']+f" ({r['red_remaining']}:{r['blue_remaining']})"for r in rows if r['opponent']==opponent)
        lines.append(f'| {opponent} | {cell(before)} | {cell(after)} |')
    lines+=['','比分按红:蓝，结果按我方视角。三版均为本仓库真实历史源码；压力样例是手写策略，不是平台对手克隆。',
        '退步项：对 8.1 红方原胜变平；对 baitproxy84 蓝方原胜变平；对 7.6 红方原胜变负。改善项：对 8.4 红蓝原平变胜；对 offset66proxy 红方原平变胜。部分仍获胜的条件也可能损失飞机或更慢，比分和时长在 JSON 中完整保留。','',
        '## 合并了什么','',
        '- 一号机恢复 8.1 的迎头首射/补射 62/54 km 窗口，以及合法目标中近目标优先、在空弹覆盖次之。',
        '- 二号机保留 8.5 的 58/48 km 窗口及覆盖优先目标分配；不把两架都改成一种激进打法。',
        '- 继承 8.4 的待确认发射覆盖和可观测局内反应识别，保留 8.5 的矛盾证据修正、18 秒固定支援预算与开局时序。',
        '- 60 km / TTC 60 秒来弹防御、终端威胁禁射、己方雷达约束、实际导弹目标初期支援和 reset 隔离不变。',
        '机号来自己方编号；不读取对手版本名、平台身份、未来观测或敌机真值。修改主要位于 roles312_core/focus.py。角色分工来自本地试验选择，不能视为跨场景最优。','',
        '## 三版平台证据与规律','',
        '已下载 CR8.5 首批 42 条，28 胜 4 负 8 平，另 2 自对局；32 条独立轨迹（含自对局）。共同 8 格中 8.1 为 8 胜，8.5 为 6 胜 1 平 1 负，不能以总体 70% 胜率认定 8.5 全面更强。',
        'airprofly-v3.28：8.1 两胜、8.4 两平、8.5 红负蓝平。8.1 首轮约 59–60 km，后续多次约 51 km；8.4/8.5 首轮约 55 km，后续多次约 45 km。仅确认发射时序差异，尚未证明败因。',
        '重点原始引用：match 8244 / 8216（8.1），8491 / 8473（8.4），9374 / 9399（8.5）。ACMI 逐行引用见 THREE_VERSION_TRAJECTORY_EVIDENCE.md；元数据、Player ID 与种子见 validation/three_version_platform_review.json。',
        '具体规律与未验证假设见 STRATEGY_LESSONS.md。任务 eval2956 日志第 1–2 行说明 42 局并发 3、42 成功、0 失败、completed；首批已完成而非 Agent 卡住，下一批调度时间不能由此确定。','',
        '## 同一组八场重新对照三版','', '| 真实源码版本 | 胜 / 平 / 负 / 错误 |','|---|---|']
    for name,rows in reference.items():lines.append(f'| {name} | {counts(rows)} |')
    lines.append(f'| 新候选 | {counts(selected_ref)} |')
    lines+=['','八场包含两种压力样例、Guardian、Grind 的红蓝两侧；这组中候选与 8.5 总胜平负相同，改善主要来自对真实旧版的直接交战，不宣称所有对手类型均提升。',
        '所有完成与失败候选结果见 HYBRID_TRIALS.md / validation/hybrid_trials.json，未只展示选中版本。','',
        '## 变化条件的日志引用','']
    for c in citations:
        lines.append(f'- `{c["condition"]}`：{c["change"]}，本地局 ID 为日志父目录。')
        for shot in c['shots'][-2:]:lines.append(f'  - `{c["file"]}:{shot["line"]}`，帧 {shot["time"]}，`{shot["event"]}`。')
        lines.append(f'  - 官方命中/脱靶事件：`{c["authoritative_outcomes"]}`；没有终结事件的导弹保留 unknown。')
    lines+=['','## 验证与复现','',
        f'{audit["executed_checks"]} 次测试执行通过（含继承用例重复执行，不是同数量独立用例）；验证红蓝双方角色包线差异、己方雷达、终端防御、reset、发射确认、覆盖和旧回归。',
        '旧版在新增角色行为断言上按预期失败，这是战术改变的检查，不把旧策略称为工程 bug。原 8.5 的“支援到期必须切到未覆盖远目标”用例针对一号机有意替换为“支援到期可选择当前合法近目标”；支援期目标绑定和雷达限制保留。',
        f'发布 ZIP 与两个冻结实测快照归一包名后源码完全一致；CRC、逐字节源码及解包导入通过。1500 步合成 p99 {audit["profile"]["p99_ms"]:.3f} ms，不代替平台超时评测。',
        '```powershell',r'$env:PYTHONDONTWRITEBYTECODE="1"',
        r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_roles.py',
        r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_roles_release.py',
        r'D:\python312d\python.exe scripts/review_three_versions.py',
        r'D:\python312d\python.exe scripts/review_three_trajectories.py',
        r'D:\python312d\python.exe scripts/report_hybrid_trials.py',
        r'D:\python312d\python.exe scripts/report_roles_release.py','```','',
        f'包大小 {audit["package"]["bytes"]} 字节；SHA256 `{audit["package"]["sha256"]}`。',
        '未上传、未创建平台对局、未绕过日志权限。此候选存在局部取舍且新增败局，未通过升级标准；尚无实际平台 ELO 或最新强敌对战验证。']
    (ROOT/'reports/CR86_HYBRID_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(before=b,after=a,changes=data['transitions'],direct_vs_cr85=counts(final)),ensure_ascii=False))


if __name__=='__main__':main()
