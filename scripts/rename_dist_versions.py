"""Rename ZIP display names while preserving archive bytes and import layout."""
import hashlib
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
BEIJING=timezone(timedelta(hours=8))
# A filename containing inferred is deliberately not a verified upload identity.
PLAN=[
 ('my_agent.zip','DEV_my_agent.zip',None,'development_snapshot','Early mutable development snapshot; no verified platform association.'),
 ('SkateGuard_v1_0_2.zip','CR7.zip','CR7','strong_time_and_history_match','Initial submitted 1.0.2 referenced in RELEASE_v2_1.md; CR7 created about two minutes after packaging.'),
 ('SkateGuard_v2_0_0.zip','UNCONFIRMED_SkateGuard_v2_0_0.zip',None,'unconfirmed','Built between CR7 and the later 2.1.0 candidate; no separately identified platform Player.'),
 ('SkateGuard_v2_1_0.zip','CR7.2_inferred.zip','CR7.2','inferred_from_time','ZIP 16:24:19; platform creation 16:27:21. Platform version tag 2.0 is not proof of source version.'),
 ('SkateGuard_v2_2_0.zip','CR7.3_inferred.zip','CR7.3','inferred_from_time','ZIP 16:36:52; platform creation 16:45:12. Platform version tag 2.1 is not proof of source version.'),
 ('SkateGuard_v3_0_0.zip','CR7.4.zip','CR7.4','user_confirmed','User confirmed SkateGuard_v3_0_0.zip; RELEASE_v3_1.md.'),
 ('SkateGuard_v3_1_0.zip','CR7.5.zip','CR7.5','user_confirmed','User confirmed 3.1; RELEASE_v3_2.md.'),
 ('SkateGuard_v3_2_0.zip','CR7.6.zip','CR7.6','user_confirmed','CR7.6 source baseline; README.md and RELEASE_v3_3.md.'),
 ('SkateGuard_v3_3_0.zip','CR7.7.zip','CR7.7','history_and_time_match','README.md / RELEASE_v3_3.md; package precedes Player91 creation.'),
 ('SkateGuard_v3_4_0.zip','CR7.8.zip','CR7.8','user_confirmed','User confirmed actual platform name; RELEASE_v3_4.md.'),
 ('SkateGuard_v3_5_0.zip','CR7.9.zip','CR7.9','history_and_time_match','reports/CR79_RELEASE_REVIEW.md; ZIP 23:03, platform 23:08.'),
 ('SkateGuard_v3_6_0.zip','CR8.1.zip','CR8.1','user_confirmed','User confirmed; reports/CR82_RELEASE_REVIEW.md. Old CR7.10 proposal was superseded.'),
 ('SkateGuard_v3_7_0.zip','CR8.2.zip','CR8.2','history_and_time_match','reports/CR84_RELEASE_REVIEW.md; ZIP 23:55, platform 23:58.'),
 ('SkateGuard_v3_8_0.zip','UNCONFIRMED_CR8.3_SkateGuard_v3_8_0.zip','CR8.3','unconfirmed','CR8.3 was proposed only; not present in current Player list or cached match names.'),
 ('SkateGuard_v3_9_0.zip','DRAFT_SkateGuard_v3_9_0.zip',None,'unpublished_draft','reports/CR84_RELEASE_REVIEW.md explicitly identifies 3.9.0 as unsubmitted draft.'),
 ('SkateGuard_v3_9_1.zip','CR8.4.zip','CR8.4','history_and_time_match','reports/CR85_PLATFORM_REVIEW.md maps 3.9.1 to actual CR8.4; created after final package.'),
 ('SkateGuard_v3_10_0.zip','UNPUBLISHED_SkateGuard_v3_10_0.zip',None,'user_confirmed_unpublished','User explicitly confirmed this candidate was never published.'),
 ('SkateGuard_v3_11_0.zip','CR8.5.zip','CR8.5','user_confirmed','User corrected mapping: 3.11.0 is CR8.5, not CR8.6. No claim of upload completion.'),
]


def main():
    index_path=DIST/'version_index.json'
    if index_path.exists():
        data=json.loads(index_path.read_text(encoding='utf-8'))
        for r in data['artifacts']:
            assert hashlib.sha256((DIST/r['current_name']).read_bytes()).hexdigest()==r['sha256']
        print('Existing rename index verified; no changes.');return
    players=json.loads((ROOT/'validation/platform_version_metadata.json').read_text(encoding='utf-8'))
    by_name={p['name']:p for p in players}
    records=[]
    for old,new,name,status,evidence in PLAN:
        path=DIST/old
        assert path.is_file(),old
        assert not(DIST/new).exists(),new
        with zipfile.ZipFile(path)as archive:assert archive.testzip()is None,old
        player=by_name.get(name)
        platform_time=None
        if player:
            platform_time=datetime.fromisoformat(player['created_at']).replace(tzinfo=timezone.utc).astimezone(BEIJING).isoformat()
        records.append(dict(original_name=old,current_name=new,platform_name=name,status=status,evidence=evidence,
            source_directory='my_agent'if old=='my_agent.zip'else'releases/'+old[:-4],
            bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            zip_modified_beijing=datetime.fromtimestamp(path.stat().st_mtime,BEIJING).isoformat(),
            platform_player_id=player['id']if player else None,platform_created_beijing=platform_time))
    data=dict(renamed_at=datetime.now(BEIJING).isoformat(),timezone='Asia/Shanghai',
        policy='Display filenames only; ZIP bytes, internal layout and source directories unchanged.',artifacts=records)
    # Save reversible plan before any rename. No replacement of existing files.
    (ROOT/'validation/dist_rename_plan.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    for r in records:
        (DIST/r['original_name']).rename(DIST/r['current_name'])
        sidecar=DIST/(r['original_name']+'.sha256')
        target=DIST/(r['current_name']+'.sha256')
        if sidecar.exists():sidecar.rename(target)
        target.write_text(r['sha256']+'  '+r['current_name']+'\n',encoding='ascii')
        assert hashlib.sha256((DIST/r['current_name']).read_bytes()).hexdigest()==r['sha256']
    for old,new in [('SkateGuard_v1_0_2_manifest.json','CR7_manifest.json'),('SkateGuard_v1_manifest.json','DEV_my_agent_manifest.json')]:
        (DIST/old).rename(DIST/new)
    index_path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'release_versions.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 提交包与排行榜名称对照','',
        '当前 CR8.5 对应 CR8.5.zip，源码 releases/SkateGuard_v3_11_0/。此前 3.10.0 未发布。',
        '这里只修改 ZIP 外部文件名；所有 ZIP 的字节和 SHA256 均保持原样，内部目录、入口和源码导入未改。',
        '内部 README、旧报告中的建议版本号是生成时的历史标签；当前对应关系以本表为准。',
        'inferred = 按时间推定，未拿到平台上传包哈希；UNCONFIRMED = 未确认发布关系；UNPUBLISHED / DRAFT = 明确未发布；DEV = 开发快照。',
        '平台 API 的无时区 created_at 按 UTC 解释，再加八小时，与用户截图北京时间一致。创建时间与 ZIP 生成时间相近仅是辅助证据。','',
        '| 现在文件名 | 原文件名 | 平台创建时间（北京） | 对应依据 |','|---|---|---|---|']
    for r in records:
        lines.append(f'| [{r["current_name"]}]({r["current_name"]}) | {r["original_name"]} | {r["platform_created_beijing"]or"—"} | {r["status"]} |')
    lines+=['','完整证据、原包时间、Player ID、哈希及可逆映射见 version_index.json；平台字段快照在 ../validation/platform_version_metadata.json。',
        'cr777、cr777.1、cr777.2、cr777.3 没有找到 dist 中可验证对应包，未将其他包强行改成这些名称。',
        '源码目录继续保留 SkateGuard_v... 名称，避免破坏历史实验引用。重新打包和审计脚本通过 scripts/dist_artifacts.py 解析当前包名。',
        '重新生成 ZIP 会改变哈希，须重新审计并更新索引；本轮不重新打包。','',
        '```powershell',r'Get-FileHash .\dist\CR8.5.zip -Algorithm SHA256','```']
    (DIST/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(dict(renamed=len(records),all_archive_hashes_unchanged=True,current='dist/CR8.5.zip'),ensure_ascii=False))


if __name__=='__main__':main()
