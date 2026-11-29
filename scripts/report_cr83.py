"""Report actual completed experiments, matching opponent identities and sides."""
import collections
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def run(label):
    p=next((ROOT/'experiments').glob('*_'+label))
    return p,json.loads((p/'matches.json').read_text(encoding='utf-8'))


def main():
    before=[];after=[]
    for target,labels in [(before,('cr83_baseline_screen','cr83_baseline_holdout')),
                         (after,('cr83_high83','cr83_high_holdout'))]:
        for label in labels:
            folder,rows=run(label)
            target.extend(dict(r,source=str(folder.relative_to(ROOT)/'matches.json')) for r in rows
                          if r['opponent']!='releases/SkateGuard_v3_7_0/player.py')
    key=lambda r:(r['opponent'],r['side'],r['repeat'])
    assert {key(r)for r in before}=={key(r)for r in after}
    pairs=[dict(before=b,after=next(a for a in after if key(a)==key(b)))for b in before]
    counts=lambda rows:dict(collections.Counter(r['outcome']for r in rows))
    experiments=[]
    for folder in sorted((ROOT/'experiments').glob('*_cr83_*')):
        f=folder/'matches.json'
        if f.exists():
            rows=json.loads(f.read_text(encoding='utf-8'))
            experiments.append(dict(folder=str(folder.relative_to(ROOT)),games=len(rows),counts=counts(rows)))
    final_folder,final=run('cr83_final_source')
    audit=json.loads((ROOT/'validation/cr83_release_audit.json').read_text(encoding='utf-8'))
    data=dict(before=counts(before),after=counts(after),effective_comparable_games=len(pairs),pairs=pairs,
        platform_elo_before=None,platform_elo_after=None,
        note='No platform ELO available for CR8.3. Local games do not establish a global ranking gain.',
        final_source_recheck=dict(folder=str(final_folder.relative_to(ROOT)),counts=counts(final),matches=final),
        experiments=experiments,package=audit['package'])
    (ROOT/'validation/cr83_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.3 / SkateGuard 3.8 候选评测','',
      '新包：`dist/UNCONFIRMED_CR8.3_SkateGuard_v3_8_0.zip`。保留 CR8.2 的 58/48 km 发射窗口，'
      '加入二号机开局 35 秒侧移、待发请求覆盖计数、防御转弯早期同参考目标还击。',
      '同组 14 场：CR8.2 为 9 胜 4 平 1 负，新候选为 10 胜 3 平 1 负，均无运行错误。'
      '收益较小，未测得新版平台 ELO，不能宣称已超过榜首。','',
      '## 修改与证据','',
      '- 平台观察：对第四次提交v2 的十条记录只有两条独立轨迹；'
      '对手有开局侧移和 EXTEND 发射。行号、帧和比分见 `reports/CR82_PLATFORM_LATEST.md`。',
      '- 已复现工程问题：已出现导弹之外的待发请求不计入覆盖，可能导致短时间重复投弹。'
      '新增待发预留，确认或 6 秒结算到期后释放；重置清空。',
      '- 战术假设：固定场景高位二号机先侧移可改善首轮几何。只在有己方雷达目标、'
      '未防御、未发射且时间小于 35 秒时使用；一号机保持原策略。',
      '- 防御还击只允许同一可见逃逸参考目标、46 km 内且来弹不进入 20 km/20 秒紧急门限；'
      '保留机头、弹药、间隔、待发和覆盖门控，实际动作继续 EXTEND。',
      '- 缺失：平台 Player 决策日志、真实对手源码。因此不能把上述假设直接当成平台败因。','',
      '## 相同对手与阵营对照','',
      '| 对手 | CR8.2 红 / 蓝 | CR8.3 红 / 蓝 |', '|---|---|---|']
    for opponent in dict.fromkeys(r['opponent']for r in before):
        def cell(rows):
            return ' / '.join(r['outcome']+f" ({r['red_remaining']}:{r['blue_remaining']})"for r in rows if r['opponent']==opponent)
        lines.append(f'| {opponent} | {cell(before)} | {cell(after)} |')
    lines += ['', '比分均按红:蓝显示。最明显收益：Grind 两平变两胜。回退：Guardian 蓝方胜变平。'
      '合成压力对手 offset66proxy 总成绩均为一负一平，只是胜负阵营变化。'
      '它是依据观察构造的压力样例，不是榜首源码或经验证的行为克隆。',
      '额外直面对 CR8.2 两场均平。最终发布源码再跑四场：对 3.6 两平，对 Grind 两胜。',
      '所有对局使用官方本地场景、新容器、红蓝双侧；仅一轮，种子不能保证可复现。'
      '独立任务和自适应选参不等于独立统计验证。','',
      '## 实际检查与复现','',
      f'{audit["executed_checks"]} 项检查通过；三个新增行为用例在 3.7 上确实断言失败、在新版通过。'
      '检查覆盖 reset、合法动作、延迟发射、参考目标、防御优先级、终局规则，'
      '同时验证 ZIP CRC、包内源码、提取导入和冻结评测源码一致。',
      f'合成 1500 步 p99 {audit["profile"]["p99_ms"]:.3f} ms；不视作平台时限保证。','',
      '```powershell',
      r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_cr83.py',
      r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_cr83.py',
      r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/report_cr83.py',
      r'D:\python312d\python.exe scripts/test_sync_redaction.py', '```','',
      f'包字节数：{audit["package"]["bytes"]}；SHA256：`{audit["package"]["sha256"]}`。',
      '完整逐局结果、错误数、路径和候选筛选结果见 `validation/cr83_comparison.json`。'
      '平台下载工具的网络异常输出已去除请求头，新增失败注入用例已通过。']
    (ROOT/'reports/CR83_RELEASE_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:data[k]for k in ('before','after','effective_comparable_games')},indent=2))


if __name__=='__main__':main()
