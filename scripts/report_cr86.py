"""Publish full paired results, adverse results and evidence citations."""
import collections
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def run(label):
    folders=list((ROOT/'experiments').glob('*_'+label));assert len(folders)==1,(label,folders)
    folder=folders[0]
    return folder,[dict(r,source=str(folder.relative_to(ROOT)/'matches.json'),local_match_id=next(
        str(p.relative_to(ROOT))for p in folder.glob('[0-9][0-9][0-9]_*')if (p/'result.json').exists()
        and json.loads((p/'result.json').read_text(encoding='utf-8')).get('replay')==r.get('replay')))
        for r in json.loads((folder/'matches.json').read_text(encoding='utf-8'))]


def counts(rows):
    result=dict.fromkeys(('win','draw','loss','error'),0)
    result.update(collections.Counter(r['outcome']for r in rows));return result


def main():
    selection=json.loads((ROOT/'validation/cr86_selection.json').read_text(encoding='utf-8'))
    before=run('cr86_baseline_fresh')[1]+run('cr86_baseline_extra')[1]
    after=[]
    for label in selection['snapshot_labels']:after+=run(label)[1]
    key=lambda r:(r['opponent'],r['side'],r['repeat'])
    assert len(before)==len(after)==22
    assert len({key(r)for r in before})==len({key(r)for r in after})==22
    assert {key(r)for r in before}=={key(r)for r in after}
    score={'win':2,'draw':1,'loss':0,'error':-1}
    pairs=[dict(condition=key(b),before=b,after=next(a for a in after if key(a)==key(b)))for b in before]
    for p in pairs:p['change']=('improved'if score[p['after']['outcome']]>score[p['before']['outcome']]else
        'regressed'if score[p['after']['outcome']]<score[p['before']['outcome']]else'unchanged')
    citations=[]
    for pair in pairs:
        if pair['change']=='unchanged':continue
        r=pair['after'];path=ROOT/r['local_match_id']/(r['side']+'.jsonl')
        shots=[];hits=[]
        for number,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
            row=json.loads(line)
            for event in row.get('events',[]):
                if event['event']=='fox3':shots.append(dict(line=number,time=row['time'],event=event))
            if row.get('hits'):hits.append(dict(line=number,time=row['time'],hits=row['hits']))
        citations.append(dict(condition=pair['condition'],change=pair['change'],file=str(path.relative_to(ROOT)),
            shots=shots,hits=hits,outcomes_file=r['local_match_id']+'/missile_outcomes.json'))
    experiments=[]
    for folder in sorted((ROOT/'experiments').glob('*_cr86_*')):
        if not(folder/'summary.json').exists():continue
        rows=json.loads((folder/'matches.json').read_text(encoding='utf-8'))
        experiments.append(dict(folder=str(folder.relative_to(ROOT)),games=len(rows),counts=counts(rows)))
    evidence_folder=ROOT/'incoming/cr86_review'
    api=json.loads((evidence_folder/'api_rows_all.json').read_text(encoding='utf-8'))
    evidence=[]
    for mid in (9243,9222):
        folder=evidence_folder/f'match_{mid}'
        m=json.loads((folder/'metadata.json').read_text(encoding='utf-8'))
        row=next(r for r in api['rows']if r['id']==mid)
        for field in ('red_player_id','blue_player_id','red_remaining','blue_remaining','result'):
            assert m['platform_row'][field]==row[field]
        replay=folder/'replay.acmi';raw=replay.read_bytes()
        assert len(raw)==m['files']['replay.acmi']['size']
        assert hashlib.sha256(raw).hexdigest()==m['files']['replay.acmi']['sha256']
        shots=[];seen=set();t=0
        for n,line in enumerate(raw.decode('utf-8-sig').splitlines(),1):
            if line.startswith('#'):t=float(line[1:])
            if 'Type='in line and 'Launcher='in line and 'MissileToTargetDistance='in line:
                oid=line.split(',',1)[0]
                if oid in seen:continue
                seen.add(oid)
                shots.append(dict(line=n,time=t,shooter=line.split('Launcher=',1)[1].split(',',1)[0],
                    distance_m=float(line.split('MissileToTargetDistance=',1)[1].split(',',1)[0])))
        evidence.append(dict(match_id=mid,players=m['players'],red_blue_score=m['score'],files=m['files'],logs=m['logs'],shots=shots,
            note='Not a CR8.4 or candidate game; no inference of candidate WDL'))
    audit=json.loads((ROOT/'validation/cr86_release_audit.json').read_text(encoding='utf-8'))
    main_keys={key(r)for r in run('cr86_baseline_fresh')[1]}
    first_after=[r for r in after if key(r)in main_keys]
    data=dict(baseline='SkateGuard 3.10.0 / unsubmitted local candidate',candidate='SkateGuard 3.11.0 / CR8.5 (user-confirmed mapping)',
        selection=selection,same_22_conditions=dict(before=counts(before),after=counts(after),pairs=pairs),
        original_14_conditions=dict(before=counts(run('cr86_baseline_fresh')[1]),after=counts(first_after)),
        transitions=dict(collections.Counter(p['change']for p in pairs)),citations=citations,experiments=experiments,
        final_source_matches=run('cr86_final_source')[1],platform_snapshot_at=api['queried_at'],
        newly_downloaded_context=evidence,package=audit['package'],platform_elo_change=None,
        limitations=['Local scenario and sides comparable; platform seeds unknown.',
            'Parameter selection used this matrix; not independent validation or proof of platform superiority.',
            'Historical own source, supplied/early baselines, synthetic stress policies; no latest opponent source.',
            'All records preserved. Local repeats and platform duplicate trajectories are not independent samples.',
            'Two new contextual replays have HTTP403 logs; no permission bypass.'])
    (ROOT/'validation/cr86_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    (evidence_folder/'manifest.json').write_text(json.dumps(dict(snapshot_at=api['queried_at'],matches=evidence,
        cr84_new_matches=0,read_only=True,no_permission_bypass=True),ensure_ascii=False,indent=2),encoding='utf-8')
    b=counts(before);a=counts(after)
    lines=['# CR8.5 / SkateGuard 3.11.0','',
        '用户确认平台版本对应：CR8.5 = SkateGuard 3.11.0。此前 3.10.0 未发布。提交包：`dist/CR8.5.zip`，本次仅更正外部版本记录，ZIP 未改动。',
        '本地对照基线为未发布的 3.10.0，重新运行完整基线；这些成绩不是平台 8.4 与 8.5 的直接对照。新版平台 ELO 尚未测得。报告文件名 CR86 是内部实验批次名称。', '',
        '## 实测结果','', '| 指标 | 旧版 3.10.0 | 新版 3.11.0 |','|---|---|---|',
        f'| 同组有效局 / 错误局 | {22-b["error"]} / {b["error"]} | {22-a["error"]} / {a["error"]} |',
        f'| 胜 / 平 / 负 | {b["win"]} / {b["draw"]} / {b["loss"]} | {a["win"]} / {a["draw"]} / {a["loss"]} |',
        f'| 原 14 场矩阵 | {data["original_14_conditions"]["before"]} | {data["original_14_conditions"]["after"]} |',
        '| 平台 ELO 变化 | — | 未评测 |','',
        f'逐条件变化：{data["transitions"]}。所有红蓝比分、有效局及错误局逐条保存在 `validation/cr86_comparison.json`。',
        '每个对手红蓝各一场；当前固定本地场景上的参数选择结果，不作为跨场景胜率估计。胜局也可能减少存活飞机或耗时变长，比分全部保留。','',
        '| 对手 | 旧版红 / 蓝 | 新版红 / 蓝 |','|---|---|---|']
    for opponent in dict.fromkeys(r['opponent']for r in before):
        def cell(rows):
            return ' / '.join(r['outcome']+f" ({r['red_remaining']}:{r['blue_remaining']})"for r in rows if r['opponent']==opponent)
        lines.append(f'| {opponent} | {cell(before)} | {cell(after)} |')
    lines+=['','比分按红:蓝；win/loss 按我方视角。3.6.0 是 CR8.1 的真实历史源码。Grind/Wall/Demo 为现有基准；Entry54/Guardian 为早期候选。baitproxy84、offset66proxy 是手写压力策略，未准确复刻平台对手。','',
        '## 策略及选择依据','',
        '将固定侧切支援预算由 35 秒缩短到 18 秒，之后恢复独立接近或当前雷达目标选择；不会将 18 秒当作导弹已经转主动的证据。初期支援仍绑定实际导弹目标。',
        f'开局偏置设置：`{selection["opening"]}`。该参数在当前任务场景上选择，红蓝两侧都纳入对照。小幅航路时序调整对结果敏感，仍存在对固定场景过拟合的风险。',
        '来弹防御保持 60 km / TTC 60 秒；未放宽终端来弹时的开火限制。保留己方雷达发射合法性、空中弹及待确认发射覆盖、跨局清理与 8.5 的矛盾证据修正。',
        '缩小防御门限、64 km 提前首射、扩大防御时开火范围均出现新增败局，没有选用。完全取消开局偏置虽然改善压力对手，却使 Grind 两胜变两平；该退步保存在实验结果中。所有已完成候选检查均列入 JSON，不只展示胜出的候选。','',
        '## 改善与退步的局内证据','']
    for c in citations:
        lines.append(f'- 条件 `{c["condition"]}`：{c["change"]}。局 ID 为日志父目录。')
        for e in c['shots'][-2:]:lines.append(f'  - `{c["file"]}:{e["line"]}`，帧 {e["time"]}，发射事件 `{e["event"]}`。')
        lines.append(f'  - 权威命中/脱靶记录：`{c["outcomes_file"]}`；未记录终结事件的导弹保留 unknown，不用视觉距离断言命中。')
    lines+=['','## 最新平台上下文','',
        f'快照：{api["queried_at"]}。CR8.4 仍为 124 条，未新增；已有 63 胜、17 负、42 平，另 2 自对局，规范化轨迹 56 条（含自对局）。原始复盘见 `reports/CR85_PLATFORM_REVIEW.md`。',
        '额外只读下载最新“第四次提交v4”红蓝两侧与“霹雳战机1.3”的回放。它们不含 CR8.4/本次候选，不计入我方版本的胜平负，也不代表新版本打赢该对手。',
        'match 9243：第四次提交v4 执蓝，红蓝 1:2；match 9222：第四次提交v4 执红，1:1。双方 Player ID 为 186（第四次提交v4）、173（霹雳战机1.3）。',
        '两个运行日志接口均 HTTP 403，记录 unavailable，未绕过权限。回放哈希和缓存 API 身份、比分核对见 `incoming/cr86_review/manifest.json`。','']
    for e in evidence:
        for shot in e['shots'][:2]:lines.append(f'- match {e["match_id"]}，`incoming/cr86_review/match_{e["match_id"]}/replay.acmi:{shot["line"]}`，帧 {shot["time"]}，{shot["shooter"]} 发射距离 {shot["distance_m"]:.1f} m。')
    lines+=['','## 校验和运行','',
        f'通过 {audit["executed_checks"]} 次测试执行（包含继承用例的重复执行，并非同数量独立用例）。行为用例覆盖支援释放后的目标选择、支援初期绑定、己方雷达限制、来弹防御优先和跨局隔离。',
        '旧版在新增战术行为用例上按预期失败：这是有意改变策略的检查，不能据此把旧策略定性为工程 bug。原有开局偏置和来弹防御断言继续保留，新增 34 秒前结束偏置的检查。',
        f'ZIP CRC、源码逐字节一致、冻结实测源码对照及解包导入通过。合成 1500 步 p99 {audit["profile"]["p99_ms"]:.3f} ms，不代替平台超时验证。',
        '```powershell',r'$env:PYTHONDONTWRITEBYTECODE="1"',
        r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_tempo86.py',
        r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_cr86.py',
        r'D:\python312d\python.exe scripts/report_cr86.py','```','',
        f'ZIP：{audit["package"]["bytes"]} 字节；SHA256 `{audit["package"]["sha256"]}`。',
        '源码与参数通过本地实验选择；没有最新平台对手源码，未上传 Player 或创建对局。实际排名变化需要平台评测。']
    (ROOT/'reports/CR86_RELEASE_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(before=b,after=a,transitions=data['transitions']),ensure_ascii=False))


if __name__=='__main__':main()
