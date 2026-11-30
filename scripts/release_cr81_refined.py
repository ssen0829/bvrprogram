"""Release a minimal CR8.1 branch only after complete, favorable comparison."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime,timezone
from audit_merge8184 import equal_namespace

ROOT=Path(__file__).resolve().parents[1]
VERSION='SkateGuard_v3_17_0'
NAME='CR8.1_refined_candidate.zip'

def main():
    data=json.loads((ROOT/'validation/cr81_refine_comparison.json').read_text(encoding='utf-8'))
    result=data['selected'];assert result is not None
    before,after=result['before'],result['after']
    assert sum(after.values())>=24 and after['error']==0
    assert after['win']>before['win'] and after['loss']<=before['loss'],(before,after)
    original_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'dist').glob('*.zip')}
    dst=ROOT/'releases'/VERSION;pkg='refined317_core';src=ROOT/'experiments/cr81refine/support25'
    shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc','EXPERIMENT.md'))
    (dst/'refine81_support25_core').rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('refine81_support25_core',pkg),encoding='utf-8')
    (dst/'README.md').write_text(f'''# CR8.1 refined candidate / SkateGuard 3.17.0

Direct parent: actual platform CR8.1 / SkateGuard 3.6.0.
Only tactical change: enhanced.SUPPORT_S 35 -> 25 seconds.
First shot 62 km, follow-up 54 km, nearest legal target, 45 s distant shot
interval and 60 km/60 s defensive trigger retain the original CR8.1 policy.
The support duration is a tested tactical budget, not a physical activation guarantee.

Same-condition local comparison ({sum(after.values())} games per version):
original {before['win']}W/{before['draw']}D/{before['loss']}L;
candidate {after['win']}W/{after['draw']}D/{after['loss']}L.
Seeds uncontrolled. Synthetic opponents are not leaderboard implementations.
No platform ELO measured; no promise of online improvement.

Entry point: player.py. Standard-library only.
Full evidence: reports/CR81_REFINED_REVIEW.md in bvrprogram repository.
''',encoding='utf-8')
    (dst/'PROVENANCE.md').write_text('''# Provenance

Immutable parent: releases/SkateGuard_v3_6_0 (actual CR8.1, Player 162).
Evaluated branch: experiments/cr81refine/support25.
Unique package namespace: refined317_core.
Only behavioral source difference from parent: enhanced.py SUPPORT_S=35 ->25.
No focus58, interval35, CR8.8 or CR8.9 experiment changes included.
Historical source and archives preserved. Platform trial candidate, unuploaded.
''',encoding='utf-8')
    equal_namespace(src,dst,'refine81_support25_core',pkg)
    snapshots=[]
    for label in ('cr81refine_support25_screen','cr81refine_support25_holdout'):
        folders=list((ROOT/'experiments').glob('*_'+label));assert len(folders)==1
        equal_namespace(folders[0]/'agent_source',dst,'refine81_support25_core',pkg)
        snapshots.append(str(folders[0].relative_to(ROOT)))
    parent=ROOT/'releases/SkateGuard_v3_6_0'
    for p in parent.rglob('*.py'):
        rel=p.relative_to(parent).as_posix().replace('focus36_core',pkg)
        expected=p.read_text(encoding='utf-8').replace('focus36_core',pkg)
        if p.name=='enhanced.py':expected=expected.replace('SUPPORT_S = 35','SUPPORT_S = 25')
        assert expected==(dst/rel).read_text(encoding='utf-8'),rel
    agent=f'releases/{VERSION}/player.py'
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8',
         'BVR_SUPPORT25_AGENT':agent,'BVR_TEST_AGENT':agent,'BVR_FOCUS_AGENT':agent,'BVR_TERMINAL_AGENT':agent}
    checks=[]
    for script in ('test_cr81_refine.py','test_agent.py','test_focus.py','test_maneuver_contract.py','test_terminal_rules.py'):
        r=subprocess.run([sys.executable,str(ROOT/'scripts'/script)],capture_output=True,text=True,encoding='utf-8',env=env)
        checks.append(dict(script=script,exit_code=r.returncode,output=r.stdout+r.stderr))
    assert all(c['exit_code']==0 for c in checks),checks
    old=subprocess.run([sys.executable,str(ROOT/'scripts/test_cr81_refine.py'),
        'RefineChecks.test_support25_releases_at_30_seconds_where_original_keeps_support'],
        capture_output=True,text=True,encoding='utf-8',env={**env,'BVR_SUPPORT25_AGENT':'releases/SkateGuard_v3_6_0/player.py'})
    assert old.returncode!=0 and 'FAIL:' in old.stderr and 'ERROR:' not in old.stderr
    subprocess.run([sys.executable,str(ROOT/'scripts/package.py'),'--agent',str(dst)],check=True,env=env)
    raw=ROOT/'dist'/(VERSION+'.zip');archive=ROOT/'dist'/NAME
    assert not archive.exists();raw.rename(archive)
    raw.with_suffix('.zip.sha256').unlink()
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix('.zip.sha256').write_text(digest+'  '+NAME+'\n',encoding='utf-8')
    with zipfile.ZipFile(archive)as z:
        assert z.testzip()is None
        for p in dst.rglob('*.py'):assert z.read(VERSION+'/'+p.relative_to(dst).as_posix())==p.read_bytes()
        assert not any(any(s in n.lower()for s in ('browser_profile','config.json','credential','.pyc'))for n in z.namelist())
    for name,digest_before in original_hashes.items():
        assert hashlib.sha256((ROOT/'dist'/name).read_bytes()).hexdigest()==digest_before,name
    record=dict(original_name=VERSION+'.zip',current_name=NAME,platform_name=None,
        status='cr81_based_local_candidate_platform_unmeasured',evidence='reports/CR81_REFINED_REVIEW.md',
        source_directory='releases/'+VERSION,bytes=archive.stat().st_size,sha256=digest,
        platform_player_id=None,platform_created_beijing=None,
        built_at=datetime.now(timezone.utc).isoformat())
    index=ROOT/'release_versions.json';index_data=json.loads(index.read_text(encoding='utf-8'))
    assert not any(r['current_name']==NAME for r in index_data['artifacts'])
    index_data['artifacts'].append(record)
    for p in (index,ROOT/'dist/version_index.json'):
        p.write_text(json.dumps(index_data,ensure_ascii=False,indent=2),encoding='utf-8')
    audit=dict(package=record,comparison=dict(before=before,after=after,transitions=result['transitions']),
        tests=checks,executed_checks=sum(int(re.search(r'Ran (\d+) tests?',c['output']).group(1))for c in checks),
        old_behavior_rejected=old.stdout+old.stderr,source_snapshots_verified=snapshots,
        only_tactical_difference='enhanced.SUPPORT_S 35 ->25',historical_archive_hashes_unchanged=True)
    (ROOT/'validation/cr81_refine_release_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(package=record,executed_checks=audit['executed_checks']),ensure_ascii=False,indent=2))

if __name__=='__main__':main()
