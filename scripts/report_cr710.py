"""Preserve every actual trial and clearly separate platform and local evidence."""
from collections import Counter
import json
from pathlib import Path
from elo_score import elo_delta

ROOT=Path(__file__).resolve().parents[1]


def read(path):return json.loads(path.read_text(encoding='utf-8'))


def load(label):
    folders=list((ROOT/'experiments').glob('*_'+label));assert len(folders)==1,(label,folders)
    folder=folders[0];rows=read(folder/'matches.json')
    for i,row in enumerate(rows):
        row['evidence_dir']=str(next(folder.glob(f'{i:03d}_*')).relative_to(ROOT)).replace('\\','/')
    return rows


def summary(rows):
    valid=[r for r in rows if r['outcome']!='error'];counts=Counter(r['outcome'] for r in rows)
    values=[elo_delta(r[r['side']+'_remaining'],r[('blue' if r['side']=='red' else 'red')+'_remaining']) for r in valid]
    return dict(records=len(rows),valid=len(valid),errors=counts['error'],
        win=counts['win'],draw=counts['draw'],loss=counts['loss'],
        equal_rating_proxy_mean_delta=sum(values)/len(values) if values else None)


groups={p.name:read(p/'matches.json') for p in sorted((ROOT/'experiments').glob('*_cr710_*')) if (p/'matches.json').exists()}
selected=load('cr710_focus62')+load('cr710_focus62_broad')
confirmation=load('cr710_release')
baseline=[r for r in load('cr79_reserve')+load('cr79_reserve_broad')
          if r['opponent']!='releases/SkateGuard_v3_4_0/player.py']
comparable=[r for r in selected if r['opponent']!='releases/SkateGuard_v3_5_0/player.py']
assert {(r['opponent'],r['side']) for r in comparable}=={(r['opponent'],r['side']) for r in baseline}
assert len(comparable)==len(baseline)==12
audit=read(ROOT/'validation/cr710_release_audit.json')
platform=read(ROOT/'incoming/cr79_review/api_rows_cr79.json')
external=[r for r in platform['rows'] if r['red_player_name']!=r['blue_player_name']]
counts=Counter('draw' if r['result']=='draw' else 'win' if r['result']==('red_win' if r['red_player_name']=='CR7.9' else 'blue_win') else 'loss' for r in external)
losses=read(ROOT/'validation/cr79_full_losses.json')
close=[]
for r in selected:
    log=ROOT/r['evidence_dir']/(r['side']+'.jsonl');prior={}
    for ln,line in enumerate(log.open(encoding='utf-8'),1):
        frame=json.loads(line)
        for d in frame.get('decisions',[]):
            if not d.get('launch'):continue
            key=(d['pid'],d.get('launch_target'));current=(frame['time'],d.get('range_km'))
            if key in prior and current[0]-prior[key][0]<45:
                close.append(dict(path=str(log.relative_to(ROOT)).replace('\\','/'),line=ln,
                    time_s=current[0],pid=key[0],target=key[1],range_km=current[1],
                    previous_request_s=prior[key][0],interval_s=current[0]-prior[key][0]))
            prior[key]=current
result=dict(selected='focus62 / SkateGuard 3.6 / CR7.10',selected_trials=summary(selected),
    release_confirmation=summary(confirmation),baseline_comparable=summary(baseline),
    candidate_comparable=summary(comparable),all_attempted=summary([r for rows in groups.values() for r in rows]),
    selected_rows=selected,confirmation_rows=confirmation,groups=groups,close_request_evidence=close,
    platform_baseline=dict(player='CR7.9',queried_at=platform['queried_at'],records=len(platform['rows']),
        self_play_records=len(platform['rows'])-len(external),external_results=dict(counts),
        runtime_log_limitation='Only one shared backend startup line; no per-frame Player decisions.'),
    limitations=['CR7.10 has no platform result or Elo yet.',
        'Comparable local win rate and proxy Elo did not improve overall.',
        'Fixed mission and mirrored sides; mission random seeds not guaranteed.',
        'Repeated deterministic trajectories are not independent statistical samples.',
        'Source of actual v14 and other platform opponents is unavailable.'])
(ROOT/'validation/cr710_comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# CR7.10 / SkateGuard 3.6：发布与完整对照', '',
    '交付：`dist/CR8.1.zip`。选中 focus62；已完成代码修改、回归、独立容器对局与提交包校验。',
    '这是针对 7.9 有弹未充分出手问题的实验版本，不宣称已证明平台更强或能进入前三。', '',
    '## 改动与边界', '',
    '- 优先选择本机当前雷达上可射击的目标，取消仅凭队友名义分配而长期保留目标的开火限制。',
    '- 本机未确认发射与未转主动导弹的支援仍保留原目标，不能每帧切目标或重复排队。',
    '- 首轮迎头 62 km、后续迎头 54 km、横向 46 km、背离 30 km；不再强制末弹等到 40 km。',
    '- 全队同目标最多两枚已确认在空弹；待确认窗口 6 s。45 km 内同机同目标间隔 15 s，外侧仍 45 s。',
    '- 官方接口文档建议按目标、余弹与间隔控制延迟请求，没有 45 秒硬性接口冷却；45 秒是原策略限制。',
    '- 完整防御门限保留。更早脱离、远距侧切等候选实测退步，未冒充修复发布。',
    '- 不按对手名、Player ID、阵营分支；未改官方场景、物理、命中、计分或终局，也未上传或创建平台对局。', '',
    '## 平台基线：完整保留整轮', '',
    f"CR7.9 共 {len(platform['rows'])} 条记录，扣除 2 条自对局后为 {dict(counts)}；42 场 ACMI 已下载至 incoming/cr79_review。",
    '12 场败局的末次观测余弹见 `validation/cr79_full_losses.json`。例如 match 7745 只发一枚，两机最后还有 4/3 枚；7732、7754 对 v14 两机都剩 2 枚。',
    '原始行引用见 [首批平台复盘](CR79_PLATFORM_INITIAL_REVIEW.md)。日志接口虽返回 ok，实际只有一行共享 backend 启动信息，不含 Player gate 或雷达决策。',
    '已确认：末弹/覆盖/目标预留限制能在合成检查里挡住合法开火窗口。待验证：它们是否正是平台具体败局的内部触发原因；ACMI 缺少内部观测，不能直接定责。', '',
    '## 所有已跑结果，不混入平台分数', '',
    '| 组别 | 有效 | 错误 | 胜/平/负 | 固定同分 ELO 代理均值 |', '|---|---:|---:|---|---:|']
for title,rows in [('7.9 可比组',baseline),('7.10 可比组',comparable),('选中候选全部筛选',selected),('正式目录复核',confirmation)]:
    s=summary(rows);lines.append(f"| {title} | {s['valid']} | {s['errors']} | {s['win']}/{s['draw']}/{s['loss']} | {s['equal_rating_proxy_mean_delta']:.2f} |")
lines += ['',
    '重要限制：相同 12 个可比条件下，7.9 为 10 胜 2 平，7.10 为 8 胜 4 平；代理积分均值也没有提高。',
    '发布依据是覆盖与末弹限制的实际行为更改、所有选中条件零负及若干对手改善，不能把它说成总体实力已经提高。',
    '变化：entry54 执红与 Wall 红蓝从 1:0 提高到 2:0，guardian 执红从 2:2 变为 2:1；但对 7.6 的两胜变成两平，late48 执红也从赢变平。',
    '对 7.9 本身两场均 2:2，正式目录重复一致；没有宣称赢过 7.9。',
    '所有本地对手都只有同一任务场景下的红蓝各一局；重复轨迹不能当独立样本。不具备 v14 等平台对手源码，未伪称复现或战胜它们。', '',
    '## 选中版本逐场比分', '', '| 对手 | 阵营 | 7.9 对照 | 7.10 | 证据目录 |', '|---|---|---|---|---|']
old={(r['opponent'],r['side']):r for r in baseline}
for r in selected:
    s=r['side'];e='blue' if s=='red' else 'red';b=old.get((r['opponent'],s))
    before=f"{b[s+'_remaining']}:{b[e+'_remaining']}" if b else '直接对抗'
    lines.append(f"| {r['opponent']} | {s} | {before} | {r[s+'_remaining']}:{r[e+'_remaining']} | `{r['evidence_dir']}` |")
lines += ['', '## 近距补射实际请求证据', '',
    '下表引用的是已实际执行的本地逐帧日志中的发射请求，不将请求当作命中；命中/未命中仅由同目录 missile_outcomes.json 中官方事件确认。',
    '| 时间(s) | 飞机→目标 | 距离(km) | 与前次请求间隔(s) | JSONL 原始行 |', '|---:|---|---:|---:|---|']
for e in close:
    lines.append(f"| {e['time_s']} | {e['pid']}→{e['target']} | {e['range_km']} | {e['interval_s']} | [{e['line']}](../{e['path']}#L{e['line']}) |")
lines += ['', '## 全部尝试', '', '| 实验 | 有效 | 错误 | 胜/平/负 |', '|---|---:|---:|---|']
for label,rows in groups.items():
    s=summary(rows);lines.append(f"| {label} | {s['valid']} | {s['errors']} | {s['win']}/{s['draw']}/{s['loss']} |")
lines += ['', 'split20/split40 的早期实现仅在无航迹时盘旋，实测约第 5 秒即退出，两者行为轨迹重复；保留记录但不视为独立证据。',
    '提前脱离、侧切及部分机会等待实验表现退步，未进入提交包。所有失败保存在上述 JSON 与原实验目录。', '',
    '## 检查与复跑', '',
    '27 项通过；四项行为差异检查在 7.9 上均产生预期断言失败：名义预留、近距间隔、单弹覆盖、末弹 46 km 窗口。',
    'ZIP CRC 正常，全部 Python 文件与发布源码逐字节相同；与实测冻结源码在包名替换后相同。已在独立解压目录验证导入与红蓝动作契约。',
    '包：'+json.dumps(audit['package'],ensure_ascii=False),
    '1500 步双机合成观测性能：'+json.dumps(audit['synthetic_profile'],ensure_ascii=False), '', '```powershell',
    '$python = ".\\bvr-mission-20261126\\.venv\\Scripts\\python.exe"',
    '& $python scripts/audit_cr710.py',
    '& $python scripts/evaluate.py --agent releases/SkateGuard_v3_6_0/player.py --opponents releases/SkateGuard_v3_5_0/player.py releases/SkateGuard_v3_2_0/player.py benchmarks/cr77_guardian/player.py benchmarks/cr77_entry54/player.py grind wall --repeats 1 --port 19997 --label cr710_recheck',
    '```', '', '汇总及逐场数据：`validation/cr710_comparison.json`；实际运行检查输出：`validation/cr710_release_audit.json`。']
(ROOT/'reports/CR710_RELEASE_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({k:result[k] for k in ['selected_trials','release_confirmation','baseline_comparable','candidate_comparable','all_attempted']},indent=2))
