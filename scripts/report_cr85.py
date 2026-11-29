"""Produce reproducible paired local comparison and evidence-linked release report."""
import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(label):
    folders = list((ROOT / 'experiments').glob('*_' + label))
    assert len(folders) == 1, (label, folders)
    folder = folders[0]
    rows = json.loads((folder / 'matches.json').read_text(encoding='utf-8'))
    return folder, [dict(r, source=str(folder.relative_to(ROOT) / 'matches.json')) for r in rows]


def counts(rows):
    result = dict.fromkeys(('win', 'draw', 'loss', 'error'), 0)
    result.update(collections.Counter(r['outcome'] for r in rows))
    return result


def main():
    before = run('cr85_baseline')[1] + run('cr85_baseline_holdout')[1]
    after = run('cr85_revision')[1] + run('cr85_revision_holdout')[1]
    key = lambda r: (r['opponent'], r['side'], r['repeat'])
    assert len(before) == len(after) == 14
    assert {key(r) for r in before} == {key(r) for r in after}
    paired = [dict(condition=key(b), before=b, after=next(a for a in after if key(a) == key(b))) for b in before]
    events = []
    for label in ('cr85_revision', 'cr85_revision_holdout'):
        folder, _ = run(label)
        for path in sorted(folder.glob('00*/*.jsonl')):
            for line_number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
                row = json.loads(line)
                for event in row.get('events', []):
                    if event.get('event') in ('response_revised', 'adaptive_withdrawal_revised'):
                        events.append(dict(file=str(path.relative_to(ROOT)), line=line_number, frame_s=row['time'], event=event))
    experiments = []
    for label in ('cr85_revision62', 'cr85_near85', 'cr85_split85', 'cr85_split_holdout', 'cr85_window54'):
        folder, rows = run(label)
        experiments.append(dict(label=label, folder=str(folder.relative_to(ROOT)), counts=counts(rows), matches=rows))
    audit = json.loads((ROOT / 'validation/cr85_release_audit.json').read_text(encoding='utf-8'))
    data = dict(baseline='CR8.4 / SkateGuard 3.9.1', candidate='Proposed CR8.5 / SkateGuard 3.10.0',
                same_14_conditions=dict(before=counts(before), after=counts(after), paired_matches=paired),
                revision_events=events, rejected_experiments=experiments,
                final_source_matches=run('cr85_final_source')[1], platform_elo_change=None,
                package=audit['package'], limitations=[
                    'No measured WDL improvement on 14 local conditions.',
                    'Synthetic opponents are not verified platform opponent clones.',
                    'Same local conditions and sides; no claim of paired platform seeds.',
                    'Candidate selection used these results; no independent platform validation.',
                    'Missing Player decision logs prevent attribution of platform losses to this bug.'])
    (ROOT / 'validation/cr85_comparison.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    lines = ['# CR8.5 候选 / SkateGuard 3.10.0', '',
        '提交包：`dist/UNPUBLISHED_SkateGuard_v3_10_0.zip`。本轮修复局内判断失效问题；没有测得总体胜平负提升，尚无新版平台 ELO。', '',
        '## 最新平台证据', '',
        '已下载 CR8.4 全部 124 条记录：63 胜、17 负、42 平，另 2 场自对局。规范化后只有 56 条独立轨迹（含自对局），重复记录不能作为独立样本。',
        '按相同对手 ID、我方阵营各取最近一场，共 56 格：CR8.1 为 36 胜 13 平 7 负；CR8.4 为 37 胜 14 平 5 负。非随机配对，种子未知，不能推导代码导致的 ELO 变化。',
        'CR8.4 对第一组-5.0.11 红方五平、蓝方五胜；对第一组-ver5.2 红方五负、蓝方五平；对第四次提交v2 红方五胜、蓝方五负；对第四次提交红方五平、蓝方五负。保留重复场次和阵营，不将重复结果当五个独立证据。',
        '逐局 ID、原始 ACMI 行号、发射帧和距离见 `reports/CR85_PLATFORM_REVIEW.md`；原始 metadata 和回放在 `incoming/cr84_review/match_<id>/`，完整下载清单在该目录 manifest.json。',
        '例如 match 8708：ACMI 行 843 / 167 秒我方发射，行 900 / 176 秒对手发射，最终红蓝 1:2。match 8688、8687 是我方蓝方对第四次提交v2、第四次提交的 0:1 败局。',
        '82 场运行日志不可用（HTTP 403）；其余 42 场只有启动等后端内容，均缺少 Player 阶段和门限决策日志。因此平台败局是否由下述问题引起，仍待验证。', '',
        '## 已确认问题与修复', '',
        '旧版先将目标判定为早期避弹目标，后来即使观测到该目标发射导弹，也不会撤销已有分类及对应战术撤离。新版在收到矛盾证据后清除该目标分类、证据和关联撤离，并记录 response_revised / adaptive_withdrawal_revised；其他目标和来弹防御保持原逻辑。',
        '修改位于 `releases/SkateGuard_v3_10_0/revision310_core/revision.py`；不使用对手名称、未来帧或敌机真值。每局 reset 清空记录，同帧重复更新有保护。',
        '回归用例 `scripts/test_revision85.py::RevisionChecks.test_new_enemy_launch_revokes_passive_response_memory` 在旧版 3.9.1 断言失败，新版通过；另测不同目标开火时不误删分类。旧版失败结果保存于 `validation/cr85_release_audit.json`。', '',
        '本地完整对局实际触发的修正事件（路径即局 ID，帧为仿真秒）：']
    for item in events:
        lines.append(f'- `{item["file"]}:{item["line"]}`，帧 {item["frame_s"]}，`{item["event"]["event"]}`。')
    lines += ['', '## 改动前后对照', '',
        '| 指标 | 3.9.1 | 3.10.0 |', '|---|---|---|',
        '| 有效局数 / 错误局数 | 14 / 0 | 14 / 0 |',
        '| 胜 / 平 / 负 | 7 / 6 / 1 | 7 / 6 / 1 |',
        '| 新版本平台 ELO 变化 | — | 未评测 |', '',
        '同组条件涵盖 3.6、3.2、Grind、Guardian、Entry54 以及两种合成压力对手，均含红蓝两侧。合成对手并非平台对手的源码或已验证克隆。最终发布源码额外重跑两场压力用例，1 胜 1 平，与候选一致。完整逐场结果见 `validation/cr85_comparison.json`。', '',
        '| 对手 | 旧版红 / 蓝 | 新版红 / 蓝 |', '|---|---|---|']
    for opponent in dict.fromkeys(r['opponent'] for r in before):
        def cell(rows):
            return ' / '.join(r['outcome'] + f" ({r['red_remaining']}:{r['blue_remaining']})" for r in rows if r['opponent'] == opponent)
        lines.append(f'| {opponent} | {cell(before)} | {cell(after)} |')
    lines += ['', '比分均按红:蓝。新版本修正了可复现的状态错误，但这组对照没有显示更高胜率。', '',
        '## 淘汰的策略', '',
        '- 提前至 62 km 首射、54 km 补射：压力样例原胜局变平，淘汰。',
        '- 无合法目标时优先最近目标：压力样例原胜变平、原平变负，淘汰。',
        '- 将硬覆盖分配改为距离软惩罚：初筛相同，留出检查对 3.2 两胜变两平，淘汰。',
        '- 首射 54 km、补射 50 km：原压力胜局变平，淘汰。', '',
        '## 验证与复现', '',
        f'发布审计通过 {audit["executed_checks"]} 次测试执行（含继承用例的重复执行，并非同数量独立用例）。覆盖跨局清理、同帧保护、观测隔离、合法发射、终局条件及本次回归。',
        f'1500 步合成性能检查 p99 {audit["profile"]["p99_ms"]:.3f} ms；不能代替平台超时评测。ZIP 已做 CRC、逐字节源码一致性、解包导入和标准库依赖检查。', '',
        '```powershell',
        r'$env:PYTHONDONTWRITEBYTECODE="1"',
        r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_revision85.py',
        r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_cr85.py',
        r'D:\python312d\python.exe scripts/review_cr85_platform.py',
        r'D:\python312d\python.exe scripts/report_cr85.py', '```', '',
        f'包大小：{audit["package"]["bytes"]} 字节。SHA256：`{audit["package"]["sha256"]}`。',
        '下载仅使用只读接口；未创建平台对局或上传 Player，未绕过日志权限。提交包不含下载会话、账号凭据或私有配置。']
    (ROOT / 'reports/CR85_RELEASE_REVIEW.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(json.dumps(dict(before=counts(before), after=counts(after), revision_events=len(events)), ensure_ascii=False))


if __name__ == '__main__':
    main()
