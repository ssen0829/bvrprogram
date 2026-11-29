"""Verify both platform snapshots, pair exact opponent IDs, and cite ACMI lines."""
import collections
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    evidence=json.loads((ROOT/'validation/cr82_platform_evidence.json').read_text(encoding='utf-8'))
    groups=evidence['duplicate_groups']
    all_rows=json.loads((ROOT/'incoming/cr82_review/api_rows_all.json').read_text(encoding='utf-8'))['rows']
    selected={};counts={};identities={}
    for name,dirname in [('CR8.1','cr81_review'),('CR8.2','cr82_review')]:
        cells={};c=collections.Counter();ids=set()
        for r in all_rows:
            if name not in (r.get('red_player_name'),r.get('blue_player_name')):continue
            side='red' if r['red_player_name']==name else 'blue';other='blue' if side=='red' else 'red'
            ids.add(r[side+'_player_id'])
            folder=ROOT/f'incoming/{dirname}/match_{r["id"]}'
            m=json.loads((folder/'metadata.json').read_text(encoding='utf-8'))
            for key in ('red_player_id','blue_player_id','red_remaining','blue_remaining','result'):
                assert m['platform_row'][key]==r[key],(r['id'],key)
            replay=folder/'replay.acmi';digest=hashlib.sha256(replay.read_bytes()).hexdigest()
            assert digest==m['files']['replay.acmi']['sha256']
            outcome='self' if r[other+'_player_name']==name else 'draw' if r['result']=='draw' else 'win' if r['result']==side+'_win' else 'loss'
            c[outcome]+=1
            if outcome=='self':continue
            key=(r[other+'_player_id'],side)
            value=dict(match_id=r['id'],our_side=side,opponent=r[other+'_player_name'],
                opponent_id=key[0],result=outcome,our_score=r[side+'_remaining'],
                their_score=r[other+'_remaining'],created_at=r['created_at'],
                elo_before=r.get(side+'_elo_before'),elo_after=r.get(side+'_elo_after'))
            if key not in cells or value['created_at']>cells[key]['created_at']:cells[key]=value
        assert len(ids)==1,(name,ids)
        selected[name]=cells;counts[name]=dict(c);identities[name]=list(ids)[0]
    common=selected['CR8.1'].keys() & selected['CR8.2'].keys()
    pairs=[dict(before=selected['CR8.1'][k],after=selected['CR8.2'][k])for k in sorted(common)]
    result=dict(counts=counts,player_ids=identities,paired_cells=len(pairs),pairs=pairs,
        paired_counts={name:dict(collections.Counter(selected[name][k]['result'] for k in common))
                       for name in selected},duplicate_groups=groups,
        independent_cr82_trajectories=evidence['effective_independent_trajectories'],
        caveats=['Latest per exact opponent ID and side; not randomized paired seed experiments.',
                 'Platform ELO remains order/opponent dependent; ranking screenshot is a separate snapshot.',
                 'Runtime Player logs unavailable; backend startup lines are insufficient.'])
    lines=['# CR8.2 最新平台证据','',
      f'CR8.1: {counts["CR8.1"]}; CR8.2: {counts["CR8.2"]}。自对局单列。',
      f'按同一对手 Player ID 和我方阵营配对 {len(pairs)} 个组合；每格取最新记录。',
      f'配对成绩：{result["paired_counts"]}。比赛种子未配对，因此属于观测对比。',
      f'CR8.2 的 68 条记录只有 {result["independent_cr82_trajectories"]} 条独立轨迹（含自对局）。',
      f'重复组：{groups}。重复对局保留原始记录，不能当独立样本。','',
      '## 对榜首的两条独立轨迹','',
      '第四次提交v2：执红五场均 1:2，执蓝五场均 1:1。'
      '红方组与蓝方组各自轨迹完全相同。不是十个独立结果。','']
    for mid in [8266,8262,8274,8273,8229]:
        path=ROOT/f'incoming/cr82_review/match_{mid}/replay.acmi'
        meta=json.loads((path.parent/'metadata.json').read_text(encoding='utf-8'))
        side=meta['our_side'];first={};last={};time=0
        for number,line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1):
            if line.startswith('#'):time=float(line[1:])
            if 'Missile' in line and 'Launcher=' in line and 'Type=' in line:
                oid=line.split(',',1)[0]
                if oid not in first:
                    launcher=line.split('Launcher=',1)[1].split(',',1)[0]
                    target=line.split('Target=',1)[1].split(',',1)[0]
                    distance=line.split('MissileToTargetDistance=',1)[1].split(',',1)[0]
                    first[oid]=dict(line=number,frame_s=time,launcher=launcher,target=target,range_m=float(distance))
            if 'CallSign='+side in line and 'MissileCount=' in line:
                name=line.split('CallSign=',1)[1].split(',',1)[0]
                last[name]=dict(line=number,frame_s=time,ammo=float(line.split('MissileCount=',1)[1].split(',',1)[0]))
        lines+= [f'### Match {mid}，我方 {side}，平台比分 {meta["score"]}','',
                 f'来源：`incoming/cr82_review/match_{mid}/replay.acmi`。',
                 f'最后飞机样本（日志行/帧/余弹）：`{last}`。',
                 '首次导弹样本：','', '| 行号 | 帧秒 | 发射机 | 目标 | 距离 km |',
                 '|---|---|---|---|---|']
        for shot in first.values():
            lines.append(f'| {shot["line"]} | {shot["frame_s"]} | {shot["launcher"]} | {shot["target"]} | {shot["range_m"]/1000:.2f} |')
        lines.append('')
    lines += ['## 事实、假设与证据边界','',
      '- 已确认：榜首存在开局 OFFSET_APPROACH，部分发射发生于 EXTEND；我方部分飞机带余弹结束轨迹。',
      '- 待验证：早期侧移是否可以改善单机承担首轮压力；防御转弯早期是否有合法还击窗口。',
      '- 工程检查：当前目标覆盖只计算已出现的导弹，未计待发请求；用确定性回归复现，不把它直接当平台败因。',
      '- 缺失：运行时决策日志、武器门控、己方逐帧雷达列表、对手源码。ACMI 中距离接近不等于官方命中。',
      '- 平台只读采集，未上传 Player、未创建比赛、未绕过 HTTP 403。原始 metadata 保持不变。']
    (ROOT/'validation/cr83_platform_comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'reports/CR82_PLATFORM_LATEST.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items()if k not in ('pairs','duplicate_groups')},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
