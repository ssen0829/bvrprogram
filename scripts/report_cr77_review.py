"""Generate a line-addressable CR7.7 review from the verified evidence export."""
import argparse
from collections import Counter
import json
from pathlib import Path
from review_cr76_handoff import references, parse_acmi, sample_at, dist


def reference(evidence, root):
    return (f"`{root}/{evidence['file']}:{evidence['line']}` "
            f"（帧 {evidence['frame_index']}，t={evidence['sim_time']:g}s）")


def report(data, root):
    lines = ['# CR7.7 新回放复盘', '',
        f"已核验 {data['files_verified']} 个清单文件，8 场对局、8 条不同轨迹。"
        '这是一组按对手和阵营挑选的条件样本，不能作为总胜率。平台比分和 ELO 优先，'
        '不根据回放最后出现时间判存活、不按导弹接近距离归属击杀。', '',
        '## 已确认的对局结果', '',
        '| 对局 ID | 对手 | CR7.7 阵营 | 我方:对手剩余飞机 | 结果 | 平台 ELO 增量 | 我方出弹 |',
        '|---|---|---|---|---|---:|---|']
    for m in data['matches']:
        own = [n for n in m['aircraft'] if n.startswith(m['side'] + '_')]
        counts = Counter(s['launcher'] for s in m['shots'])
        ammo = '、'.join(f"{n}={counts[n]}" for n in own)
        score = m['score']
        other = 'blue' if m['side'] == 'red' else 'red'
        key = data['player'].lower().replace('.', '')
        lines.append(f"| {m['match_id']} | {m['opponent']['name']} | {m['side']} | "
            f"{score[m['side']]}:{score[other]} | {m['result'][key]} | {m['platform_elo_delta']:+.2f} | {ammo} |")
    lines += ['', '8 场合计 2 胜、4 平、2 负，选中记录的 ELO 增量之和 -13.65。'
        '它不是连续区间的积分变化，也不是 CR7.7 的完整平台成绩。无自对局；重复结果逐场保留。'
        '每场比分、阵营和积分来自对应的 `metadata_evidence.json`。', '',
        '## 读取证据 → 提出假设 → 运行检查 → 记录结果', '',
        '### 发现 A：两场红方二号机零出弹、损失前携带四弹（已确认）', '']
    for m in data['matches']:
        if m['match_id'] not in (4022, 4272):
            continue
        j = m['aircraft']['red_2']
        lines.append(f"- match {m['match_id']}：`red_2` 发射 0 枚，最后采样仍有 {float(j['final_missiles_left']):g} 枚；"
            + reference(j['last'], root) + '。平台比分另行确认本方一机损失。')
        for tr in j['transitions'][3:]:
            lines.append(f"  - `{tr['maneuver']}`：" + reference(tr['evidence'], root) + '。')
    lines += ['', '**假设 A1（待验证）**：远距离来袭触发立即 `EXTEND` 与完全禁射，导致防御后重新投入太晚，'
        '被连续攻击压住。源码确实有该组合规则；两场 ACMI 没有本机雷达列表、拒射原因或内部阶段，'
        '因此尚不能确认它就是线上零出弹的唯一原因。', '',
        '**检查 A1**：新增 `test_staged_defense.py`，用可控合法雷达观测与远距离来袭复现门控。'
        '原版在“保留合法反击窗口”断言失败；候选改为先 `CRANK_SUPPORT`，近威胁触发后锁定 `EXTEND`，'
        '验证近威胁禁射、失去本机雷达禁射、脱离锁定、清理与同帧更新幂等。'
        '这是合成机制检查，不是平台闭环回放。真实对照结果另见本轮实验报告。', '',
        '本轮全部候选与未采用原因见 [CR77_EXPERIMENT_RESULTS.md](CR77_EXPERIMENT_RESULTS.md)。', '',
        '**发现 A2（源码与合成样例已确认；线上因果待验证）**：首射前仅因队友有弹且未防御，'
        '就排除队友分配目标，没有检查队友是否具备合法发射窗口。'
        '`test_reachable_coverage.py` 中原版 2 项失败、2 项通过，修正候选 4 项通过。'
        '修正保留队友待确认请求和已经在空的导弹覆盖。', '']
    for mid in (4022, 4272):
        path = Path(root) / f'match_{mid}/replay.acmi'
        aircraft, _, _ = parse_acmi(path)
        refs = references(path)
        ids = {}
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            for name in ('red_1', 'red_2', 'blue_2'):
                if f'CallSign={name},' in line or line.endswith(f'CallSign={name}'):
                    ids[name] = line.split(',', 1)[0]
        target = sample_at(aircraft['blue_2']['samples'], 160, 0)
        ranges = {n: dist(sample_at(aircraft[n]['samples'], 160, 0)[1], target[1])/1000
                  for n in ('red_1', 'red_2')}
        citations = '；'.join(reference(dict(file=f'match_{mid}/replay.acmi', **refs[ids[n], 160]), root)
                             for n in ('red_1', 'red_2', 'blue_2'))
        lines.append(f"- match {mid}，t=160s：`red_2→blue_2` {ranges['red_2']:.1f} km，"
            f"`red_1→blue_2` {ranges['red_1']:.1f} km。位置证据：{citations}。"
            '这说明两机接战条件不同；该帧雷达可见性与真实目标分配仍缺少内部日志验证。')
    lines += ['',
        '### 发现 B：提前首射及打光导弹仍不能保证取胜（已确认）', '']
    for m in data['matches']:
        if m['match_id'] not in (5196, 5211, 5142):
            continue
        own = [s for s in m['shots'] if (s['launcher'] or '').startswith(m['side'] + '_')]
        enemy = [s for s in m['shots'] if s not in own]
        first = min(own, key=lambda s: s['launch']['sim_time'])
        ef = min(enemy, key=lambda s: s['launch']['sim_time'])
        lines.append(f"- match {m['match_id']}：我方 {len(own)} 枚，首射 "
            + reference(first['launch'], root) + f"；对手首射 t={ef['launch']['sim_time']:g}s。")
    lines += ['', '**假设 B1（待验证）**：后续发射时机、目标转向和导弹支援质量不足。'
        '不能把 1 Hz 最小采样距离称为连续脱靶量，也不能据此声称取消支援就会变强。'
        '当前没有修改官方物理或命中判定。', '',
        '## 首射和最近采样证据', '',
        '表中的最近值优先采用 ACMI `MissileToTargetDistance`，仅在存在同秒目标采样时统计。'
        '该值不是命中判定。', '',
        '| 对局 | 我方首射证据 | 我方全部导弹的最小采样距离及证据 |',
        '|---|---|---|']
    for m in data['matches']:
        own = [s for s in m['shots'] if (s['launcher'] or '').startswith(m['side'] + '_')]
        first = min(own, key=lambda s: s['launch']['sim_time'])
        near = min((s['nearest_same_time_sample'] for s in own if s['nearest_same_time_sample']),
                   key=lambda n: n['distance_m'])
        lines.append(f"| {m['match_id']} | {reference(first['launch'], root)} | "
                     f"{near['distance_m']:.1f} m，{reference(near['evidence'], root)} |")
    lines += ['', '## 缺失证据和比较限制', '',
        '- 8 场运行日志均因接口 HTTP 403 不可用；没有绕过权限。缺少逐帧本机雷达、动作请求与内部拒射原因。',
        '- ACMI 的 `ManeuverType` 是实际机动，不能冒充行为树共享阶段。候选本地日志仍保留源码阶段名、节点与原因。',
        '- CR7.6 交接包与本包没有“同一对手 ID/版本 + 同阵营”的匹配组。不能用这两包证明版本胜率改善。',
        '- 未持有这四个对手的源码；本地 guardian、entry54 是已有策略代理，不是平台对手的重建。',
        '- 新候选尚无平台对局与平台 ELO。线上是否改善必须等可比配对记录验证。', '',
        '## 复现', '', '```powershell',
        '.\\bvr-mission-20261126\\.venv\\Scripts\\python.exe scripts/review_cr76_handoff.py --input incoming/cr77_review --player CR7.7 --output validation/cr77_handoff_review.json',
        '.\\bvr-mission-20261126\\.venv\\Scripts\\python.exe scripts/report_cr77_review.py',
        '.\\bvr-mission-20261126\\.venv\\Scripts\\python.exe scripts/test_review_handoff.py',
        '.\\bvr-mission-20261126\\.venv\\Scripts\\python.exe scripts/test_platform_comparison.py',
        '```', '']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', default='validation/cr77_handoff_review.json')
    parser.add_argument('--root', default='incoming/cr77_review')
    parser.add_argument('--output', default='reports/CR77_HANDOFF_REVIEW.md')
    args = parser.parse_args()
    data = json.loads(Path(args.input).read_text(encoding='utf-8'))
    Path(args.output).write_text(report(data, args.root), encoding='utf-8')
    print(args.output)


if __name__ == '__main__':
    main()
