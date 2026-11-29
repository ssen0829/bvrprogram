"""Evidence lines for contrasted platform trajectories, not inferred Player decisions."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def summarize(path,side):
    shots=[];seen=set();last={};time=0
    for number,line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1):
        if line.startswith('#'):time=float(line[1:]);continue
        if 'Launcher='in line and 'Type='in line and 'MissileToTargetDistance='in line:
            oid=line.split(',',1)[0]
            if oid not in seen:
                seen.add(oid)
                shots.append(dict(line=number,time=time,shooter=line.split('Launcher=',1)[1].split(',',1)[0],
                    target=line.split('Target=',1)[1].split(',',1)[0],
                    range_m=float(line.split('MissileToTargetDistance=',1)[1].split(',',1)[0])))
        if 'CallSign='+side in line and 'MissileCount='in line:
            name=line.split('CallSign=',1)[1].split(',',1)[0]
            last[name]=dict(line=number,time=time,ammo=line.split('MissileCount=',1)[1].split(',',1)[0])
    return dict(replay=str(path.relative_to(ROOT)),shots=shots,last_aircraft_samples=last)


def main():
    review=json.loads((ROOT/'validation/three_version_platform_review.json').read_text(encoding='utf-8'))
    targets=[]
    for name,v in review['versions'].items():
        for r in v['records']:
            if r['replay']and ((r['opponent']=='airprofly-v3.28')or(name=='CR8.5'and r['result']=='loss')):
                targets.append({'version':name,**r,**summarize(ROOT/r['replay'],r['side'])})
    (ROOT/'validation/three_version_trajectory_evidence.json').write_text(json.dumps(targets,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 三版重点轨迹证据','',
        'ACMI 记录不包含逐帧己方雷达门限或 Player 选择原因；下面只确认发射时刻、距离和最后飞机样本。最后样本不直接等同于击落帧。',
        'CR8.5 后端日志只有启动内容，不能作为阶段决策日志。平台 seed 字段存在，但此处未完成种子配对核对，不能当随机对照。','']
    for r in targets:
        lines += [f'## {r["version"]} match {r["match_id"]} vs {r["opponent"]}，{r["side"]}，{r["our_score"]}:{r["opponent_score"]}','',
            f'来源：`{r["replay"]}`。',f'最后飞机样本（行号、秒、余弹）：`{r["last_aircraft_samples"]}`。','',
            '| 行号 | 秒 | 发射机 | 目标 | 距离 m |','|---|---|---|---|---|']
        for shot in r['shots']:lines.append('| '+' | '.join(str(shot[k])for k in('line','time','shooter','target','range_m'))+' |')
        lines.append('')
    (ROOT/'reports/THREE_VERSION_TRAJECTORY_EVIDENCE.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    for r in targets:
        print(r['version'],r['match_id'],r['opponent'],r['side'],r['result'],
            [(s['time'],s['shooter'],round(s['range_m']/1000,1))for s in r['shots']],r['last_aircraft_samples'])


if __name__=='__main__':main()
