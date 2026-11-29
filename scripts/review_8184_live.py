"""Compare CR8.6 with historical CR8.1/8.4 by exact opponent ID and side."""
import collections
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LIVE=ROOT/'incoming/latest_platform_20261129_185943'


def main():
    merged={}
    for p in sorted((ROOT/'incoming').glob('*/api_rows_all.json'),key=lambda p:p.stat().st_mtime):
        for r in json.loads(p.read_text(encoding='utf-8')).get('rows',[]):merged[r['id']]=r
    versions={};cells=collections.defaultdict(dict)
    for name in ('CR8.1','CR8.4','CR8.6'):
        records=[]
        for r in sorted(merged.values(),key=lambda r:(r.get('created_at')or'',r['id']),reverse=True):
            if name not in(r.get('red_player_name'),r.get('blue_player_name')):continue
            side='red'if r['red_player_name']==name else'blue';other='blue'if side=='red'else'red'
            if r[other+'_player_name']==name:continue
            record=dict(match_id=r['id'],opponent=r[other+'_player_name'],opponent_id=r[other+'_player_id'],side=side,
                own_id=r[side+'_player_id'],seed=r.get('seed'),created_at=r.get('created_at'),
                result='draw'if r['result']=='draw'else'win'if r['result']==side+'_win'else'loss',
                score=[r.get(side+'_remaining'),r.get(other+'_remaining')])
            records.append(record);cells[(record['opponent_id'],side)].setdefault(name,record)
        versions[name]=dict(records=records,counts=dict(collections.Counter(r['result']for r in records)))
    overlaps={}
    for name in ('CR8.1','CR8.4'):
        rows=[dict(opponent_id=k[0],side=k[1],before=v[name],after=v['CR8.6'])for k,v in cells.items()if name in v and'CR8.6'in v]
        overlaps[name]=dict(conditions=len(rows),before=dict(collections.Counter(r['before']['result']for r in rows)),
            after=dict(collections.Counter(r['after']['result']for r in rows)),records=rows)
    manifest=json.loads((LIVE/'manifest.json').read_text(encoding='utf-8'))
    faults=[dict(match_id=r['id'],fault_note=r.get('fault_note'),result=r.get('result'))for r in merged.values()
        if 'CR8.6'in(r.get('red_player_name'),r.get('blue_player_name'))and r.get('fault_note')]
    data=dict(versions=versions,overlaps=overlaps,fault_records=faults,live_manifest=str((LIVE/'manifest.json').relative_to(ROOT)),
        duplicate_groups=manifest['duplicate_groups'],missing_replays=manifest['issues'],
        limitations=['Exact opponent ID and side, latest cell; seeds stored but not paired.',
            'No inference that higher historical ELO implies dominance over a different newer pool.',
            'Backend evaluation logs are not per-frame Player decision logs.'])
    (ROOT/'validation/merge8184_live_evidence.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# CR8.6 线上问题与 8.1/8.4 可比证据','',
        '用户确认线上 CR8.6 上传的是 CR8.6_candidate.zip / 3.13.0，非 CR8.1-plus / 3.14.0。',
        'CR8.6 共 52 条原始记录（含两场自对局），50 场外战为 25 胜、8 负、17 平。48 份回放已按 metadata 核对字节数和 SHA256，4 场 no_replay。48 份回放仅 43 条不同轨迹，含自对局。','',
        '其中 4 场无回放胜局的 API fault_note 明确记录对手进程退出：10602、10535、10499、10491。平台战绩仍保留原样，剔除这些故障局后的外战为 21 胜、8 负、17 平（46 场），不能把故障获胜当成战术收益。',
        '后端日志 shared_logs/eval_2984/backend.log 第 2–5 行记录四次选手进程退出；第 6 行 42/42 收尾的 success 指评测任务完成，不代表每局无选手故障。无证据表明这四次退出属于 CR8.6。','',
        '## 同对手 ID 与阵营','']
    for name,p in overlaps.items():
        lines.append(f'- {name} 与 CR8.6 共有 {p["conditions"]} 个条件；旧版 {p["before"]}，CR8.6 {p["after"]}。')
    lines+=['','每个条件各取最近记录，保留 seed 但不按 seed 配对。8.1/8.4 近期无新增，新对手不能用相似名称强行配对。','',
        '## CR8.6 全部败局','', '| ID | 对手 | 阵营 | 我方:对手 |','|---|---|---|---|']
    for r in versions['CR8.6']['records']:
        if r['result']=='loss':lines.append(f'| {r["match_id"]} | {r["opponent"]} (ID {r["opponent_id"]}) | {r["side"]} | {r["score"][0]}:{r["score"][1]} |')
    lines+=['','## 已确认的现象与待验证解释','',
        '- match 10638 对第一组- ver6.1.6.4 蓝方 0:2，其规范化轨迹与前版 8.5 的 match 9849 相同；此条具体失败模式未因 3.13 条件分工而改变。',
        '- match 10710 对 v7-hold48-nopressure 红方 1:2：帧 171 我方二号机约 55.5 km 首射；帧 217 一号机约 59.8 km 发射；后续仍败，不能把败因统一归为首射不够远。',
        '- match 10691 蓝方 0:1：我方一号机在帧 190、247、285 等时刻发射后，最后样本帧 362 余弹 0。二号机最后样本帧 463 尚余弹 1。日志只有后端信息时，无法判定支持被截断或某分支误判为已确认原因。',
        '- 3.13 把 8.1 风格分工建立在“新观察导弹 + 被攻击机新鲜本机雷达 + 首次交换后 60 秒”证据之上。这个条件可能使相同对手下不同飞机执行不同节奏；它仍是待验证策略假设，局部本地取胜未能证明线上稳健性。',
        '- 本轮候选去掉该画像触发分工，直接保留 8.4 的 35 秒导弹支持和开局时序，分别检查 8.1 最近目标优先与有限距离差内的覆盖优先。','',
        '逐行回放引用见本批 incoming/latest_platform_20261129_185943/README.md；无回放 ID、重复轨迹与日志接口原因见同目录 manifest.json。']
    # Verify the cross-version identity statement before publishing it.
    old=ROOT/'incoming/latest_platform_20261129_171108/match_9849/replay.acmi'
    new=LIVE/'match_10638/replay.acmi'
    if old.read_bytes()!=new.read_bytes():
        # Fingerprints were computed on normalized objects, not header timestamps.
        prior=json.loads((ROOT/'incoming/latest_platform_20261129_171108/manifest.json').read_text(encoding='utf-8'))
        a=next(r for r in prior['records']if r['match_id']==9849)
        b=next(r for r in manifest['records']if r['match_id']==10638)
        assert a['trajectory_sha256']==b['trajectory_sha256']
    (ROOT/'reports/MERGE8184_PLATFORM_REVIEW.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({n:{k:v for k,v in p.items()if k!='records'}for n,p in overlaps.items()},ensure_ascii=False))


if __name__=='__main__':main()
