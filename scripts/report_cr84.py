"""Publish paired local results, episode learning evidence and known limitations."""
import collections
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def run(label):
    folder=next((ROOT/'experiments').glob('*_'+label))
    rows=json.loads((folder/'matches.json').read_text(encoding='utf-8'))
    return folder,[dict(r,source=str(folder.relative_to(ROOT)/'matches.json'))for r in rows]


def count(rows):return dict(collections.Counter(r['outcome']for r in rows))


def main():
    parent=[];candidate=[]
    for target,labels in [(parent,('cr84_baseline','cr84_baseline_holdout')),
                         (candidate,('cr84_precise_counter','cr84_precise_regression','cr84_precise_holdout'))]:
        for label in labels:target.extend(run(label)[1])
    key=lambda r:(r['opponent'],r['side'],r['repeat'])
    assert {key(r)for r in parent}=={key(r)for r in candidate}
    platform_baseline=run('cr84_platformbaseline')[1]
    platform_after=[r for r in candidate if key(r)in {key(b)for b in platform_baseline}]
    assert len(platform_after)==len(platform_baseline)==6
    learned=[]
    for label in ('cr84_precise_counter','cr84_precise_regression','cr84_precise_holdout'):
        folder,rows=run(label)
        for match in folder.glob('00*'):
            side='red' if match.name.endswith('_red')else'blue'
            path=match/(side+'.jsonl')
            for number,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
                d=json.loads(line)
                for event in d.get('events',[]):
                    if event.get('event')in ('response_learned','adaptive_withdrawal'):
                        learned.append(dict(file=str(path.relative_to(ROOT)),line=number,frame_s=d['time'],event=event))
    final_folder,final=run('cr84_final_source')
    audit=json.loads((ROOT/'validation/cr84_release_audit.json').read_text(encoding='utf-8'))
    experiments=[]
    for folder in sorted((ROOT/'experiments').glob('*_cr84_*')):
        if (folder/'matches.json').exists():
            rows=json.loads((folder/'matches.json').read_text(encoding='utf-8'))
            experiments.append(dict(folder=str(folder.relative_to(ROOT)),games=len(rows),counts=count(rows)))
    data=dict(platform_current_version='CR8.2 = SkateGuard 3.7',candidate='SkateGuard 3.9.1 / proposed CR8.4',
        same_6_conditions=dict(before=count(platform_baseline),after=count(platform_after),
            before_matches=platform_baseline,after_matches=platform_after),
        same_16_conditions_vs_unsubmitted_parent=dict(before=count(parent),after=count(candidate),
            before_matches=parent,after_matches=candidate),
        observed_learning_events=learned,final_source_matches=final,experiments=experiments,
        platform_elo_change=None,package=audit['package'],
        limitations=['Synthetic opponents are not actual platform leaders or verified clones.',
          'Single official local scenario, both sides, fresh containers; seeds not paired.',
          'Candidates were selected using local results, so local improvement is not independent validation.',
          'No overall WDL gain over 3.8 on the 16-condition matrix; no measured platform ELO gain.',
          'Within-episode response identification, not neural training or cross-episode memory.'])
    (ROOT/'validation/cr84_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    evidence=json.loads((ROOT/'validation/cr84_platform_evidence.json').read_text(encoding='utf-8'))
    lines=['# CR8.4 候选 / SkateGuard 3.9.1','',
      '提交包：`dist/CR8.4.zip`。当前平台 CR8.2 对应 3.7；3.8 和本候选尚无平台成绩。',
      '本次新增下载 16 场，CR8.2 累计 134 条：68 胜、39 负、25 平，另 2 场自对局。'
      '只有 58 条独立规范化轨迹。对第一组-5.0.11 的九条记录只有两条独立轨迹。'
      '平台证据、阵营、比分、逐帧行号见 `reports/CR84_PLATFORM_EVIDENCE.md`。','',
      '## 实现的局内适应','',
      'Agent 为本局每个目标保存可观测反应：我方已确认发射，发射时目标距离大于 40 km、'
      '正对本机（姿态角不超过 15 度）；4–35 秒内，己方新鲜雷达观察到其转至至少 110 度，'
      '且尚未观察到该目标向我方发射，才标记为早期避弹目标。',
      '对被标记目标，后续发射要求进入 44 km；目标转冷且距离大于 45 km 时停止持续支援追压；'
      '新的近距发射后执行 35 秒撤离。其他目标沿用 3.8。导弹威胁防御优先级不变，'
      '每局 reset 清空记录。代码：`releases/SkateGuard_v3_9_1/learner391_core/learned.py`。',
      '只读己方雷达、己方导弹和允许的来弹观测；不用对手名称、平台身份、敌机真值或未来帧。'
      '这是有边界的在线反应识别，并非已训练的神经网络。','',
      '## 实测对照','',
      '| 比较 | 旧版 | 新版 |', '|---|---|---|',
      f'| 当前线上 3.7，同组 6 场 | {count(platform_baseline)} | {count(platform_after)} |',
      f'| 本地父版 3.8，同组 16 场 | {count(parent)} | {count(candidate)} |',
      f'| 最终源码重跑 {len(final)} 场 | — | {count(final)} |','',
      '六场包含合成诱导压力样例、旧版 3.2、Grind，均跑红蓝两侧。'
      '对当前 3.7 的额外直接交战两场均平。更完整十六场包含 Wall、Guardian、Entry54、'
      '早射合成压力样例；相对父版 3.8 的总体胜平负没有提升，不能据此宣称全面更强。',
      '合成诱导样例来自观察到的“避弹后反击”特征，并非任何平台对手源码或经验证的行为克隆。'
      '对第一组-5.0.11 或最新榜首的实际新版平台表现仍待评测。','',
      '| 对手 | 3.8 红 / 蓝 | 3.9.1 红 / 蓝 |','|---|---|---|']
    for opponent in dict.fromkeys(r['opponent']for r in parent):
        def cell(rows):return ' / '.join(r['outcome']+f" ({r['red_remaining']}:{r['blue_remaining']})"for r in rows if r['opponent']==opponent)
        lines.append(f'| {opponent} | {cell(parent)} | {cell(candidate)} |')
    lines += ['','所有括号比分按红:蓝。有效局数和错误局数均保留在 JSON 中；新版平台 ELO 缺失，不以本地代理 ELO 冒充。','',
      '## 已淘汰策略与修正','',
      '- 无条件射后撤离能赢 3.7，却会退步于 3.2，已淘汰。',
      '- 泛化到所有避弹目标的策略对 3.7 两败，已淘汰。',
      '- 允许发射时姿态角最高 60 度的分类器在 Entry54 蓝方误判；该目标原本斜向本机，'
      '不足以认定新的正面避弹反应。最终限定初始姿态不超过 15 度，并恢复该场胜局。',
      '- 3.9.0 是未提交的内部草稿；请使用最终 3.9.1。','',
      '## 局内学习的实际日志证据','']
    for item in learned[:20]:lines.append(f'- `{item["file"]}:{item["line"]}`，帧 {item["frame_s"]}：`{item["event"]}`。')
    lines += ['', '## 验证与运行','',
      f'{audit["executed_checks"]} 项检查通过，覆盖确认/未确认发射、共享或陈旧航迹隔离、'
      '已开火目标隔离、斜向目标隔离、跨局状态、发射合法性、终局条件和包完整性。'
      '新版限制能被旧版行为回归用例检出；拒绝草稿在误判用例上确实失败。',
      f'合成 1500 步 p99 {audit["profile"]["p99_ms"]:.3f} ms；不作为平台超时保证。','',
      '```powershell',r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/test_learning84.py',
      r'.\bvr-mission-20261126\.venv\Scripts\python.exe scripts/audit_cr84.py',
      r'D:\python312d\python.exe scripts/review_cr84_evidence.py',
      r'D:\python312d\python.exe scripts/report_cr84.py','```','',
      f'包大小 {audit["package"]["bytes"]} 字节；SHA256 `{audit["package"]["sha256"]}`。',
      '原始平台运行时日志仍缺失；HTTP 403 均记录 unavailable，未绕过权限、未上传或创建对局。']
    (ROOT/'reports/CR84_RELEASE_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(six=data['same_6_conditions']['after'],six_before=data['same_6_conditions']['before'],
        sixteen=count(candidate),sixteen_before=count(parent),learning_events=len(learned)),indent=2))


if __name__=='__main__':main()
