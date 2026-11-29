"""Collect actual comparable local results and line-cited platform evidence."""
import collections
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def read_run(label):
    folder=next((ROOT/'experiments').glob('*_'+label))
    return folder, json.loads((folder/'matches.json').read_text(encoding='utf-8'))
def main():
    runs={label:read_run(label) for label in ('cr82_close','cr82_baseline',
        'cr82_close_broad','cr82_baseline_broad','cr82_pressure')}
    comparable={}
    for name,labels in [('before',('cr82_baseline','cr82_baseline_broad')),
                        ('after',('cr82_close','cr82_close_broad'))]:
        rows=[dict(r,source=str(runs[label][0].relative_to(ROOT)/'matches.json'))
              for label in labels for r in runs[label][1]
              if r['opponent']!='releases/SkateGuard_v3_6_0/player.py']
        comparable[name]=dict(effective_games=sum(r['outcome']!='error' for r in rows),
            counts=dict(collections.Counter(r['outcome'] for r in rows)),matches=rows,
            platform_elo_delta=None)
    comparable['excluded_errors']=[r for r in runs['cr82_baseline'][1] if r['outcome']=='error']
    comparable['candidate_head_to_head']=[r for r in runs['cr82_close'][1]
                                         if r['opponent']=='releases/SkateGuard_v3_6_0/player.py']
    comparable['limitations']=['Same official local scenario, both sides, one repeat per opponent.',
        'Fresh containers; mission seed reproducibility is not guaranteed.',
        'No platform evaluation of the new release, so no measured platform ELO gain.',
        'Two self-baseline import collisions excluded; not Agent runtime failures.',
        'Aggregate comparable wins unchanged: 3.2 gains offset Grind regressions.']
    (ROOT/'validation/cr82_comparison.json').write_text(json.dumps(comparable,indent=2),encoding='utf-8')
    snapshot=json.loads((ROOT/'validation/cr81_platform_snapshot.json').read_text(encoding='utf-8'))
    lines=['# CR8.1 复盘与 CR8.2 候选版', '',
      '已下载 31 场原始回放；排除 2 场自对局，对外为 19 胜、4 负、6 平。',
      '3.7 候选：首发/补射窗口 58/48 km，优先选择在空导弹较少的合法目标。',
      '相同 8 场本地对照：修改前后均为 5 胜、3 平、0 负。对 3.2 两平变两胜，'
      '对 Grind 两胜变两平；对当前 3.6 的额外两场直面对战均平。'
      '因此不能宣称整体变强，建议作为候选评测；平台 ELO 尚未测得。',
      '包：dist/CR8.2.zip；校验：validation/cr82_release_audit.json。', '',
      'CR8.1 = SkateGuard 3.6.0, confirmed by the user. Snapshot: 31 records, '
      '2 self games, 19 external wins / 4 losses / 6 draws. These are unfinished-evaluation snapshot counts.',
      '31 replays passed metadata SHA256 and byte-size checks; 27 distinct normalized trajectories including self games.',
      'Duplicate groups: '+repr(snapshot['duplicate_groups']), '',
      '## Evidence and hypotheses', '',
      'Confirmed shot timings and remaining ammunition below are ACMI observations. '
      'A last sample does not alone prove the cause of aircraft loss. '
      'Missing: Player runtime phase/weapon-gate logs and exact own-radar availability. '
      'Available backend logs are startup notices only; one logs endpoint returned 403.', '']
    for mid,side in [(7895,'red'),(7933,'red'),(7941,'red'),(7943,'blue')]:
        path=ROOT/f'incoming/cr81_review/match_{mid}/replay.acmi'
        entries=path.read_text(encoding='utf-8-sig').splitlines();time=0;first={};last={}
        for number,line in enumerate(entries,1):
            if line.startswith('#'):time=float(line[1:])
            if 'Type=' in line and 'Missile' in line and 'Launcher='+side in line:
                oid=line.split(',',1)[0];first.setdefault(oid,(number,time))
            if 'CallSign='+side in line and 'MissileCount=' in line:
                name=line.split('CallSign=',1)[1].split(',',1)[0]
                last[name]=(number,time,line.split('MissileCount=',1)[1].split(',',1)[0])
        lines.append(f'- Match {mid}, {side}: first missile appearances (line, frame seconds) '
                     f'{list(first.values())}; last aircraft samples (line, frame, ammo) {last}. '
                     f'Source: `incoming/cr81_review/match_{mid}/replay.acmi`.')
    lines += ['', 'Hypothesis: repeated roughly 51–52 km follow-ups and target concentration can waste '
        'missiles against evasive opponents. Not established as the cause of a particular platform defeat. '
        'Candidate changes: first/follow-up 58/48 km; among legal targets prioritize fewer airborne missiles '
        'before distance. Own-radar, pending-request and incoming-defense safeguards retained.', '',
        '## Actual before/after results', '',
        '| Opponent | 3.6 red / blue | 3.7 red / blue |',
        '|---|---|---|']
    before=comparable['before']['matches'];after=comparable['after']['matches']
    for opponent in dict.fromkeys(r['opponent'] for r in before):
        def cell(rows):
            return ' / '.join(r['outcome']+f" ({r['red_remaining']}:{r['blue_remaining']} red:blue)"
                for r in rows if r['opponent']==opponent)
        lines.append(f'| {opponent} | {cell(before)} | {cell(after)} |')
    lines += ['', 'Comparable eight games: before 5W/3D/0L; after 5W/3D/0L. '
        'The candidate improved against 3.2, regressed against Grind, and changed the winning side against Guardian. '
        'Separate direct versus 3.6: two draws. No measured overall win-rate increase or platform ELO gain.', '',
        'The rejected 62/48 km and 60/48 km candidates each lost both games against 3.2. '
        'The 60/48 candidate also drew both Grind games. See immutable snapshots and matches.json '
        'in the experiment folders listed in validation/cr82_comparison.json.', '',
        '## Reproduction', '', '```powershell',
        r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/review_cr81.py',
        r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_cr82.py',
        r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_cr82.py',
        r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/report_cr82.py',
        '```', '', 'The two new behavioral regressions fail on 3.6 and pass on the candidate. '
        'Audit also runs reset/action, maneuver-contract and terminal-condition checks, '
        'and verifies ZIP CRC, exact source bytes, extracted import and tested snapshot equivalence.']
    (ROOT/'reports/CR82_RELEASE_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:comparable[k]['counts'] for k in ('before','after')},indent=2))
if __name__=='__main__':main()
