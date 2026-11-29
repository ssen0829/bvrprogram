"""Audit CR8.4 evidence, independent trajectories and paired CR8.1 outcomes."""
import collections
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
from analyze_head_to_head import parse_acmi


def main():
    folder=ROOT/'incoming/cr84_review'
    api=json.loads((folder/'api_rows_all.json').read_text(encoding='utf-8'))
    rows=[r for r in api['rows']if 'CR8.4'in(r.get('red_player_name'),r.get('blue_player_name'))]
    counts=collections.Counter();groups=collections.defaultdict(list);records=[]
    for r in rows:
        mid=r['id'];p=folder/f'match_{mid}/metadata.json';m=json.loads(p.read_text(encoding='utf-8'))
        for k in ('red_player_id','blue_player_id','red_remaining','blue_remaining','result'):
            assert m['platform_row'][k]==r[k],(mid,k)
        replay=p.parent/'replay.acmi';raw=replay.read_bytes()
        assert hashlib.sha256(raw).hexdigest()==m['files']['replay.acmi']['sha256']
        assert len(raw)==m['files']['replay.acmi']['size']
        a,miss,end=parse_acmi(replay);canonical=[]
        for kind,objects in [('aircraft',a),('missile',miss)]:
            for o in objects.values():canonical.append([kind,o.get('callsign')or o.get('launcher'),
                o.get('target'),o.get('color'),[[round(t,3),round(x[0],7),round(x[1],7),round(x[2],2)]for t,x,f in o['samples']]])
        canonical.sort(key=lambda x:json.dumps(x))
        fp=hashlib.sha256(json.dumps(canonical,separators=(',',':')).encode()).hexdigest();groups[fp].append(mid)
        outcome='self'if m['self_play']else m['our_result'];counts[outcome]+=1
        records.append(dict(match_id=mid,players=m['players'],side=m['our_side'],score=m['score'],
            outcome=outcome,elo=m['elo'],files=m['files'],logs=m['logs'],trajectory_sha256=fp))
    for r in records:r['same_trajectory_as']=[i for i in groups[r['trajectory_sha256']]if i!=r['match_id']]
    paired=json.loads((ROOT/'validation/cr85_paired_platform.json').read_text(encoding='utf-8'))
    paired_counts={n:dict(collections.Counter(p[n]['result']for p in paired['pairs']))for n in ('CR8.1','CR8.4')}
    result=dict(snapshot_at=api['queried_at'],counts=counts,records=records,
        independent_trajectories=len(groups),duplicate_groups=[v for v in groups.values()if len(v)>1],
        paired_cells=len(paired['pairs']),paired_counts=paired_counts,
        missing=['Player runtime decisions','own radar visibility at weapon-gate time','opponent source code'],
        security=dict(read_only=True,no_platform_writes=True,no_permission_bypass=True))
    (folder/'manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'validation/cr85_platform_evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.4 最新平台复盘','',f'快照：{api["queried_at"]}。共 {len(rows)} 条记录；{dict(counts)}。',
      f'规范化轨迹共 {len(groups)} 条（含自对局）；重复原始记录保留，不能当独立样本。',
      f'相同对手 ID、我方阵营配对 {len(paired["pairs"])} 格，各取最新：{paired_counts}。'
      '种子和评测顺序未配对，不能将 ELO 差直接归因于代码。','',
      '对第一组-5.0.11：红方五平、蓝方五胜。当前重点败局：第一组-ver5.2 红方，'
      '第四次提交及第四次提交v2 蓝方；另 v8.18.1 和 v14-Player 红方各一败。','',
      '## 独立败局证据','']
    for mid in (8708,8688,8687,8439,8428):
        path=folder/f'match_{mid}/replay.acmi';m=json.loads((path.parent/'metadata.json').read_text(encoding='utf-8'))
        side=m['our_side'];time=0;first={};last={}
        for number,line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1):
            if line.startswith('#'):time=float(line[1:])
            if 'Missile' in line and 'Launcher='in line and 'Type='in line:
                oid=line.split(',',1)[0]
                if oid not in first:first[oid]=(number,time,line.split('Launcher=',1)[1].split(',',1)[0],
                    line.split('Target=',1)[1].split(',',1)[0],line.split('MissileToTargetDistance=',1)[1].split(',',1)[0])
            if 'CallSign='+side in line and 'MissileCount='in line:
                name=line.split('CallSign=',1)[1].split(',',1)[0]
                last[name]=(number,time,line.split('MissileCount=',1)[1].split(',',1)[0])
        lines += [f'### Match {mid}，我方 {side}，红蓝比分 {m["score"]}','',
          f'原始来源：`incoming/cr84_review/match_{mid}/replay.acmi`。',
          f'最后飞机样本（行、帧秒、余弹）：`{last}`。','',
          '| 行号 | 帧秒 | 发射机 | 目标 | 距离 m |','|---|---|---|---|---|']
        for shot in first.values():lines.append('| '+' | '.join(map(str,shot))+' |')
        lines.append('')
    lines += ['## 检查结果与边界','',
      '代码层已确认：8.4 学到的被动避弹分类，在后来观察到目标发射后仍保留。'
      '这能用确定性观测序列复现；尚不能证明是某一平台败局的原因，因为缺少运行时门控日志。',
      '候选修复在观察到同一目标的来弹后撤销分类、清除对应战术撤离；真实来弹防御继续独立生效。',
      '日志 403 如实记录 unavailable，未绕过权限。ACMI 中接近目标不直接视为命中。',
      '完整校验、双方 ID、比分、平台 ELO、回放哈希和重复关系见 `incoming/cr84_review/manifest.json`。']
    (ROOT/'reports/CR85_PLATFORM_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(counts=counts,independent_trajectories=len(groups),paired_counts=paired_counts),ensure_ascii=False,indent=2))


if __name__=='__main__':main()
