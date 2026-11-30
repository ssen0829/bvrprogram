"""Retain failed and neutral hypotheses instead of promoting a new ZIP."""
import collections
import hashlib
import json
from pathlib import Path
from report_cr81_branch import run,compare,counts

ROOT=Path(__file__).resolve().parents[1]


def main():
    before=run('cr87_discipline_baseline')
    comparisons={name:compare(before,run(label))for name,label in(
        ('reserve_final_two_45km','cr87_discipline_candidate'),
        ('bounded_support_before_escape','cr87_supportguard_candidate'))}
    supports=[]
    folder=next((ROOT/'experiments').glob('*_cr87_supportguard_candidate'))
    for row in run('cr87_supportguard_candidate'):
        path=ROOT/row['local_match_id']/(row['side']+'.jsonl')
        for i,line in enumerate(path.read_text(encoding='utf-8').splitlines(),1):
            record=json.loads(line)
            for d in record.get('decisions',[]):
                if d.get('reason','').startswith('bounded support:'):
                    supports.append(dict(match=row['local_match_id'],frame=record['time'],pid=d['pid'],
                        source=path.relative_to(ROOT).as_posix()+':'+str(i),maneuver=d['maneuver']))
    checks=json.loads((ROOT/'validation/cr87_iteration_checks.json').read_text(encoding='utf-8'))
    data=dict(baseline='CR8.7 local source /3.15.0',comparisons=comparisons,bounded_support_executions=supports,
        checks=checks,decision='Do not release either branch: reserve variant regresses; bounded support has no WDL improvement.',
        no_new_submission_archive=True,limitations=['8 fixed local conditions, no controlled seed, selected on these tests.',
        'Synthetic hold48proxy87 is not actual leaderboard source or a verified replay reproduction.',
        'Identical WDL can hide aircraft-count or tactical regressions; retain all raw scores.'])
    for r in json.loads((ROOT/'release_versions.json').read_text(encoding='utf-8'))['artifacts']:
        assert hashlib.sha256((ROOT/'dist'/r['current_name']).read_bytes()).hexdigest()==r['sha256'],r['current_name']
    data['historical_archives_unchanged']=True
    (ROOT/'validation/cr87_iteration_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.7 两项修正假设的实际检查','',
        '线上结果见 CR87_PLATFORM_REVIEW.md。本轮下载、分析后只检验两项假设，没有发布新 ZIP。','',
        '| 分支 | 胜 | 平 | 负 | 错误 | 相对原版胜平负变化 |','|---|---:|---:|---:|---:|---|']
    c=counts(before);lines.append(f'| 原版 CR8.7 | {c["win"]} | {c["draw"]} | {c["loss"]} | {c["error"]} | 基线 |')
    for name,v in comparisons.items():
        c=v['after'];lines.append(f'| {name} | {c["win"]} | {c["draw"]} | {c["loss"]} | {c["error"]} | {v["transitions"]} |')
    lines+=['','## 结论','',
        '末两发限制 45 km 的分支出现新败局，淘汰。不能由“线上早期无弹”直接推导为“一律缩短发射距离就更强”。',
        '远距来弹下短暂保持本机导弹支持的分支，没有胜平负提升，暂不发布。它会改变防御时序，接口测试通过不意味着战术风险已被排除。',
        f'支持分支实际有 {len(supports)} 条决策记录触发，不是未执行的空测试；源文件行号保存在比较 JSON。',
        '局部同胜平负仍可能隐藏存活飞机数变化，本报告保留所有比分。新代理仅用于压力测试，不是线上 v7-hold48-nopressure 的等价复刻。',
        '测试只覆盖 4 个对手红蓝各一场：延迟发射/长支持代理、实际 8.1、实际 8.4、Guardian。场景及对手指纹可比，随机种子未控制，不能当作平台强度证明。',
        '两套单元检查共 101 次执行通过，包含重复继承用例；原版对末两发新断言按预期失败，只证明策略实现不同，不证明旧版是工程错误。',
        '下一步有效证据应是可稳定复现线上败局的场景与观测，或同对手版本/阵营的新增平台结果。当前仍缺线上逐帧 Player 决策日志；不应继续用旧代理总胜率为新版本背书。','',
        '## 逐条件对照','', '| 分支 | 对手 | 阵营 | 原版 | 分支 | 变化 |','|---|---|---|---|---|---|']
    for name,v in comparisons.items():
        for pair in v['pairs']:
            b,a=pair['before'],pair['after'];lines.append(f'| {name} | {b["opponent"]} | {b["side"]} | {b["outcome"]} {b["red_remaining"]}:{b["blue_remaining"]} | {a["outcome"]} {a["red_remaining"]}:{a["blue_remaining"]} | {pair["change"]} |')
    lines+=['','上表比分保留平台原始红:蓝顺序；胜平负按被测试 Agent 阵营计算。完整目录、对手指纹与 result.json 引用见 validation/cr87_iteration_comparison.json。']
    (ROOT/'reports/CR87_ITERATION_CHECKS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:dict(before=v['before'],after=v['after'],transitions=v['transitions'])for k,v in comparisons.items()},indent=2))


if __name__=='__main__':main()
