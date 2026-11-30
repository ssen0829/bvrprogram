"""Evidence-only review of CR8.4_REVENGE; never infer hits from disappearance."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts/platform_sync'))
from analyze_head_to_head import parse_acmi


def main():
    p = argparse.ArgumentParser()
    p.add_argument('snapshot', type=Path)
    args = p.parse_args()
    snapshot = args.snapshot.resolve()
    rows = json.loads((snapshot/'api_rows_all.json').read_text(encoding='utf-8'))['rows']
    selected = [r for r in rows if 240 in (r['red_player_id'], r['blue_player_id'])]
    records, groups = [], collections.defaultdict(list)
    for row in sorted(selected, key=lambda r: r['id']):
        side = 'red' if row['red_player_id'] == 240 else 'blue'
        enemy = 'blue' if side == 'red' else 'red'
        folder = snapshot/f"match_{row['id']}"
        path = folder/'replay.acmi'
        rec = dict(match_id=row['id'], side=side, opponent=row[enemy+'_player_name'],
                   opponent_id=row[enemy+'_player_id'], self_play=row['red_player_id']==row['blue_player_id'],
                   score=[row[side+'_remaining'], row[enemy+'_remaining']],
                   outcome='draw' if row['result']=='draw' else 'win' if row['result']==side+'_win' else 'loss',
                   platform_elo_before=row[side+'_elo_before'], platform_elo_after=row[side+'_elo_after'],
                   metadata=str((folder/'metadata.json').relative_to(ROOT)), replay_available=path.exists())
        if path.exists():
            air, missiles, end = parse_acmi(path)
            canonical = []
            for kind, entities in [('aircraft', air), ('missile', missiles)]:
                for x in entities.values():
                    canonical.append([kind, x.get('callsign', x.get('launcher')), x.get('target'), x['color'],
                                      [[round(t, 3), round(pos[0], 7), round(pos[1], 7), round(pos[2], 2)]
                                       for t, pos, _ in x['samples']]])
            canonical.sort(key=lambda x: json.dumps(x, sort_keys=True))
            fingerprint = hashlib.sha256(json.dumps(canonical, separators=(',', ':')).encode()).hexdigest()
            groups[fingerprint].append(row['id'])
            # Keep exact replay line references for every launch and final aircraft sample.
            line_map, time = {}, 0
            for n, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
                if line.startswith('#'):
                    time = float(line[1:])
                elif 'CallSign=' in line:
                    fields = dict(part.split('=', 1) for part in line.split(',')[1:] if '=' in part)
                    if 'CallSign' in fields:
                        line_map[(fields['CallSign'], time)] = n
            launches = []
            for x in missiles.values():
                time, _, fields = x['samples'][0]
                launches.append(dict(time=time, launcher=x['launcher'], target=x['target'],
                                     range_m=float(fields.get('MissileToTargetDistance') or 0),
                                     line=line_map.get((fields.get('CallSign'), time))))
            rec.update(trajectory_sha256=fingerprint, replay=str(path.relative_to(ROOT)), end_s=end,
                       launches=sorted(launches, key=lambda x:x['time']),
                       final_samples={name:dict(time=x['samples'][-1][0],
                           ammo=x['samples'][-1][2].get('MissileCount'),
                           line=line_map.get((name, x['samples'][-1][0]))) for name,x in air.items()})
            rec['runtime_logs'] = json.loads((folder/'metadata.json').read_text(encoding='utf-8'))['logs']
        records.append(rec)
    external = [r for r in records if not r['self_play']]
    stats = {side:dict(collections.Counter(r['outcome'] for r in external if r['side']==side))
             for side in ('red','blue')}
    data = dict(snapshot=str(snapshot.relative_to(ROOT)), player_id=240, player_name='CR8.4_REVENGE',
                source_package_identity='Not hash-verified by API; context associates with 3.18.',
                external_records=len(external), self_play=len(records)-len(external), side_stats=stats,
                independent_external_trajectories=len({r.get('trajectory_sha256') for r in external if r.get('trajectory_sha256')}),
                duplicate_groups=[v for v in groups.values() if len(v)>1], records=records)
    (ROOT/'validation/response319_platform.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines = ['# CR8.4_REVENGE 最新复盘', '', f'来源：`{snapshot.relative_to(ROOT)}`。Player ID 240，源码包关联未经过平台哈希核验。', '',
             f'外战 {len(external)} 局，自对局 {len(records)-len(external)} 局。红蓝分别：`{stats}`。',
             f"外战有效独立轨迹 {data['independent_external_trajectories']} 条；全部原记录保留。", '',
             '| 对局 ID | 对手 / ID | 我方 | 比分 | 结果 |', '|---|---|---|---|---|']
    for r in external:
        lines.append(f"| {r['match_id']} | {r['opponent']} / {r['opponent_id']} | {r['side']} | {r['score'][0]}:{r['score'][1]} | {r['outcome']} |")
    lines += ['', '## 败局证据', '']
    for r in external:
        if r['outcome'] != 'loss':continue
        lines.append(f"- 对局 {r['match_id']}，{r['side']}，对手 {r['opponent']}，{r['score']}。")
        for name,x in r.get('final_samples',{}).items():
            lines.append(f"  - {name} 最后轨迹帧 {x['time']}s，剩余弹药 {x['ammo']}；`{r['replay']}:{x['line']}`。轨迹结束不单独证明击毁原因。")
        for x in r.get('launches',[]):
            lines.append(f"  - 帧 {x['time']}s，{x['launcher']}→{x['target']}，{x['range_m']/1000:.2f}km；`{r['replay']}:{x['line']}`。")
    lines += ['', '## 已确认、假设与证据缺失', '',
              '- 已确认：learned.py 的 PASSIVE_ONLY=True 会跳过已观测到发射导弹的敌机；这是当前策略限制，不直接证明败因。',
              '- 待验证：对同时开火与早期规避的目标启用响应学习，可以减少远距无效追射。需本地消融和新版本平台验证。',
              '- 新下载的 evaluation 3104 backend.log 只有评测开始/完成两行；成功42、失败0。它不是逐帧决策日志。',
              '- 对手真实源码、平台种子是否影响轨迹、当前源码包哈希关联及逐帧运行日志仍缺失。',
              '- 不用 ACMI 轨迹消失或最近距离推断导弹命中归属；实际比分采用平台字段。', '', '重复组：', '']
    lines += [f'- {g}' for g in data['duplicate_groups']]
    (ROOT/'reports/RESPONSE319_PLATFORM_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in data.items() if k!='records'},ensure_ascii=False))


if __name__ == '__main__':main()
