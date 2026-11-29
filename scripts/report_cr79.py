"""Summarize all actual CR7.9 trials, including rejected candidates and regressions."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from elo_score import elo_delta

ROOT = Path(__file__).resolve().parents[1]


def trials(label):
    folders = sorted((ROOT/'experiments').glob('*_'+label))
    assert len(folders) == 1, (label, folders)
    folder = folders[0]
    rows = json.loads((folder/'matches.json').read_text(encoding='utf-8'))
    for i, row in enumerate(rows):
        row['evidence_folder'] = str(sorted(p for p in folder.iterdir()
            if p.is_dir() and p.name.startswith(f'{i:03d}_'))[0].relative_to(ROOT)).replace('\\','/')
    return rows


def summary(rows):
    counts = Counter(r['outcome'] for r in rows)
    valid = [r for r in rows if r['outcome'] != 'error']
    delta = [elo_delta(r[r['side']+'_remaining'], r[('blue' if r['side']=='red' else 'red')+'_remaining']) for r in valid]
    return dict(total=len(rows), valid=len(valid), errors=counts['error'],
                win=counts['win'], draw=counts['draw'], loss=counts['loss'],
                equal_rating_proxy_mean_delta=sum(delta)/len(delta) if delta else None)


groups = {label: trials(label) for label in (
    'cr79_balanced', 'cr79_hybrid', 'cr79_reserve', 'cr79_reserve_broad',
    'cr79_baseline', 'cr79_baseline_broad', 'cr79_release', 'cr79_terminal')}
chosen = groups['cr79_reserve']+groups['cr79_reserve_broad']
baseline = groups['cr79_baseline']+groups['cr79_baseline_broad']
comparable = [r for r in chosen if r['opponent'] != 'releases/SkateGuard_v3_4_0/player.py']
assert {(r['opponent'],r['side']) for r in baseline} == {(r['opponent'],r['side']) for r in comparable}
assert len(baseline) == len(comparable) == 12
evidence = []
for mid in (7458, 6654, 6645, 6630):
    path = ROOT/f'incoming/cr78_review/match_{mid}/replay.acmi'
    seen=set(); t=0
    for line_number, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1):
        if line.startswith('#'): t=float(line[1:])
        if 'Type=Missile' not in line: continue
        oid, rest = line.split(',',1)
        if oid in seen: continue
        seen.add(oid)
        fields = dict(part.split('=',1) for part in rest.split(',') if '=' in part)
        evidence.append(dict(match_id=mid, time_s=t, line=line_number,
            path=str(path.relative_to(ROOT)).replace('\\','/'),
            missile=fields.get('CallSign'), launcher=fields.get('Launcher'),
            target=fields.get('Target'), distance_m=float(fields['MissileToTargetDistance'])))

audit=json.loads((ROOT/'validation/cr79_release_audit.json').read_text(encoding='utf-8'))
result=dict(baseline_platform=dict(player='CR7.8',rank=19,elo=1691,
    win=37,loss=13,draw=24,source='User leaderboard screenshot 2026-11-28'),
    chosen_policy='reserve66', chosen_trials=summary(chosen),
    baseline_comparable=summary(baseline), candidate_comparable=summary(comparable),
    release_confirmation=summary(groups['cr79_release']),
    all_attempted=summary([r for rows in groups.values() for r in rows]),
    groups=groups, platform_shot_evidence=evidence,
    limitations=['No platform Elo for CR7.9 yet.', 'No platform opponent source available.',
        'Fresh containers, same scenario/opponent versions/sides; mission seed is not guaranteed.',
        'ACMI sampled near-pass distances do not confirm missile hits.',
        'Selected policy retains two guardian draws and some worse victory margins.'])
(ROOT/'validation/cr79_comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# CR7.9 / SkateGuard 3.5 评测与复盘', '',
    '用户最新榜单：CR7.8 第 19 名，ELO 1691，37 胜 / 13 负 / 24 平。新版本尚无平台成绩。', '',
    '## 交付及策略', '',
    '`dist/CR7.9.zip`，建议命名 CR7.9。来源为冻结的 CR7.8，选中 reserve66。',
    '保留 66 km 首轮迎头压制；补射迎头/横向/背离距离为 48/44/28 km，最后一枚机载弹最多 40 km。',
    '同目标全队最多一枚已确认在空弹；保留 45 s 同目标间隔、待确认窗口、本机雷达约束和完整防御。',
    '未改官方物理、观测权限、击中判定、计分或终局规则。未上传 Player 或创建平台对局。', '',
    '## 同条件比较与适用范围', '',
    '双方均采用相同场景、同一对手源码、红蓝各一场，每场新建容器；不保证 mission 随机种子相同。',
    '| 组别 | 有效局 | 错误 | 胜/平/负 | 固定同分 ELO 代理均值 |',
    '|---|---:|---:|---|---:|']
for name,rows in [('7.8 可比组',baseline),('7.9 可比组',comparable),('选中候选全部筛选',chosen),('最终目录复核',groups['cr79_release'])]:
    s=summary(rows);lines.append(f"| {name} | {s['valid']} | {s['errors']} | {s['win']}/{s['draw']}/{s['loss']} | {s['equal_rating_proxy_mean_delta']:.2f} |")
lines += ['',
    '可比组两版均为 10 胜 2 平，本轮没有证明对全部对手的胜率提高；代理积分也不等于平台 ELO。',
    '选择依据是对 7.8 的直接红蓝对抗均 2:0，并在正式目录复测重现；对慢开火压力对手获胜更快。',
    '代价：entry54 执红从 2:0 变为 1:0，Wall 执红也从 2:0 变为 1:0；guardian 仍两平。',
    '因此这是针对弹药空耗的候选改进，不能据此承诺前三或第一。', '',
    '## 完整比分', '', '| 对手 | 阵营 | 7.8 | 7.9 | 7.9 证据目录 |', '|---|---|---|---|---|']
old={(r['opponent'],r['side']):r for r in baseline}
for r in chosen:
    side=r['side'];enemy='blue' if side=='red' else 'red'; b=old.get((r['opponent'],side))
    before=f"{b[side+'_remaining']}:{b[enemy+'_remaining']}" if b else '直接对抗'
    lines.append(f"| {r['opponent']} | {side} | {before} | {r[side+'_remaining']}:{r[enemy+'_remaining']} | `{r['evidence_folder']}` |")
lines += ['', '## 平台证据：事实与假设', '',
    '原始证据包记录 70 场（64 条不同轨迹）、40 场日志可用、30 场日志 403；同名不同 ID 的 v10 没有混入。',
    '已确认：以下原始 ACMI 行显示多轮较远距离开火，及对手后段较近距离开火。',
    '待验证：收紧补射是否能在真实平台减少后段失利；没有用本地代理冒充平台对手。',
    'ACMI 不包含逐帧本机雷达及内部武器门控，不能把轨迹接近或消失直接当作命中原因。', '',
    '| 对局 | 时间/帧(s) | 发射方 | 目标 | 距离(km) | 原始行 |', '|---|---:|---|---|---:|---|']
for e in evidence:
    if e['time_s'] in (152,180,195,414,429,535,446,151,199,514,584,587,590,178,407,441,173,503,525):
        lines.append(f"| {e['match_id']} | {e['time_s']:.0f} | {e['launcher']} | {e['target']} | {e['distance_m']/1000:.1f} | [{e['line']}](../{e['path']}#L{e['line']}) |")
lines += ['', '## 所有尝试，包括未选方案', '', '| 实验 | 有效 | 错误 | 胜/平/负 |', '|---|---:|---:|---|']
for label,rows in groups.items():
    s=summary(rows);lines.append(f"| {label} | {s['valid']} | {s['errors']} | {s['win']}/{s['draw']}/{s['loss']} |")
lines += ['', 'balanced60、hybrid66 放宽防御后均输给 7.8，未进入发布。terminal66 的较宽近距覆盖也保留完整结果，未进入发布。', '',
    '## 回归与包验证', '',
    '32 项通过、1 项旧策略专用检查跳过。新回归中的 51 km 补射、末弹 46 km 使用、远距重复覆盖三项在 7.8 上均产生预期断言失败。',
    'ZIP CRC 正常，包中全部 Python 文件逐字节等于发布源码；解压到独立目录后验证了导入及红蓝动作契约。',
    '1500 步双机合成观测性能：'+json.dumps(audit['synthetic_profile'],ensure_ascii=False)+'。',
    '包校验：'+json.dumps(audit['archive'],ensure_ascii=False), '', '复跑命令（项目 venv）:', '', '```powershell',
    '$python = ".\\bvr-mission-20261126\\.venv\\Scripts\\python.exe"',
    '& $python scripts/audit_cr79.py',
    '& $python scripts/evaluate.py --agent releases/SkateGuard_v3_5_0/player.py --opponents releases/SkateGuard_v3_4_0/player.py releases/SkateGuard_v3_2_0/player.py benchmarks/cr77_guardian/player.py benchmarks/cr77_entry54/player.py grind wall --repeats 1 --port 19977 --label cr79_recheck',
    '```', '', '逐场 JSON：`validation/cr79_comparison.json`；原始回放、帧日志和 hits/missed 事件保存在对应 experiments 目录。']
(ROOT/'reports/CR79_RELEASE_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({k:result[k] for k in ('chosen_trials','baseline_comparable','candidate_comparable','release_confirmation','all_attempted')},indent=2))
