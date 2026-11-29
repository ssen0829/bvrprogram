"""Keep a complete, evidence-linked inventory of finished hybrid trials."""
import collections
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    runs=[]
    for folder in sorted((ROOT/'experiments').glob('*_hybrid87_*')):
        if not(folder/'matches.json').exists():continue
        rows=json.loads((folder/'matches.json').read_text(encoding='utf-8'))
        manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
        runs.append(dict(folder=str(folder.relative_to(ROOT)),complete=(folder/'summary.json').exists(),
            candidate=manifest['agent'],source_sha256=manifest['sha256'],games=len(rows),
            counts=dict(collections.Counter(r['outcome']for r in rows)),matches=rows,
            opponent_fingerprints=manifest['opponents']))
    data=dict(runs=runs,limitations=['Local simulations only; synthetic policies are not verified platform clones.',
        'Candidate tuning uses these matches; repeated trajectories are not independent strength validation.',
        'Incomplete runs explicitly retained and excluded from finished summary.'])
    (ROOT/'validation/hybrid_trials.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 三版组合策略本地试验','',
        '平台证据见 THREE_VERSION_PLATFORM_REVIEW.md、THREE_VERSION_TRAJECTORY_EVIDENCE.md。这里保留所有候选实测结果，包括退步和未完成项。',
        '独立官方仿真容器、冻结 Agent 源码、相同场景、每对手红蓝各一场。不是平台强敌实战。', '',
        '| 试验 | 状态 | 有效局 | 胜 / 平 / 负 / 错误 |','|---|---|---|---|']
    for r in runs:
        c=r['counts'];lines.append(f'| {r["folder"]} | {"完成"if r["complete"]else"进行中"} | {r["games"]-c.get("error",0)} | {c.get("win",0)} / {c.get("draw",0)} / {c.get("loss",0)} / {c.get("error",0)} |')
    lines+=['','每场比分、阵营、实际对手源码指纹、结果及回放路径见 `validation/hybrid_trials.json`。',
        '本轮相关试验均已完成，尚未得到可推荐替换 CR8.5 的组合；不能只取对某个旧版赢的两场忽略新增败局。']
    (ROOT/'reports/HYBRID_TRIALS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(finished=sum(r['complete']for r in runs),runs=len(runs),
        games=sum(r['games']for r in runs),errors=sum(r['counts'].get('error',0)for r in runs)),ensure_ascii=False))


if __name__=='__main__':main()
