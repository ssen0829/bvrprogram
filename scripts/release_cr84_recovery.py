"""Freeze a favorable complete CR8.4 opening ablation; audit source and ZIP."""
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile
from audit_merge8184 import equal_namespace
ROOT=Path(__file__).resolve().parents[1]

def main():
    v=json.loads((ROOT/'validation/cr84_recovery_comparison.json').read_text(encoding='utf-8'))['selected']
    assert v and sum(v['after'].values())>=24
    b,a=v['before'],v['after']
    assert a['error']==0 and a['win']>=b['win'] and a['loss']<b['loss'],(b,a)
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (ROOT/'dist').glob('*.zip')}
    version='SkateGuard_v3_18_0';pkg='recovery318_core';dst=ROOT/'releases'/version
    src=ROOT/'experiments/cr84recovery/opening0';old='recovery84_opening0_core'
    shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/old).rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace(old,pkg),encoding='utf-8')
    (dst/'README.md').write_text(f'''# CR8.4 recovery candidate / SkateGuard 3.18.0

Direct parent: actual CR8.4 /3.9.1 /Player172.
Only tactical difference: pressure.POLICY opening 35 ->0 seconds.
The second aircraft no longer spends the first35s on outward OFFSET_APPROACH.
Normal independent approach and nearest-cover allocation apply immediately.
58/48km shot envelope,35s missile support,60km/60s defense,
pending coverage reservations and passive-response learning retain CR8.4 behavior.

Same-condition local comparison: original {b['win']}W/{b['draw']}D/{b['loss']}L;
candidate {a['win']}W/{a['draw']}D/{a['loss']}L. Seeds uncontrolled.
Synthetic opponents are NOT actual leaderboard implementations.
No measured platform ELO and no guarantee of defeating actual v6.
Entry: player.py; standard library only.
Evidence: reports/CR84_RECOVERY_REVIEW.md in repository.
''',encoding='utf-8')
    (dst/'PROVENANCE.md').write_text('''# Provenance

Parent: releases/SkateGuard_v3_9_1 (actual platform CR8.4).
Evaluated source: experiments/cr84recovery/opening0.
Only tactical source change: pressure.py POLICY opening35->0.
Namespace renamed recovery84_opening0_core -> recovery318_core.
All original source and ZIP preserved. No support45/follow52/weighted variants merged.
Candidate unuploaded; platform name and Player ID unassigned.
''',encoding='utf-8')
    equal_namespace(src,dst,old,pkg);snapshots=[]
    for label in ('cr84recovery_opening0_screen','cr84recovery_opening0_holdout'):
        folders=list((ROOT/'experiments').glob('*_'+label));assert len(folders)==1
        equal_namespace(folders[0]/'agent_source',dst,old,pkg);snapshots.append(str(folders[0].relative_to(ROOT)))
    parent=ROOT/'releases/SkateGuard_v3_9_1'
    for p in parent.rglob('*.py'):
        rel=p.relative_to(parent).as_posix().replace('learner391_core',pkg)
        expected=p.read_text(encoding='utf-8').replace('learner391_core',pkg)
        if p.name=='pressure.py':expected=expected.replace("'opening': 35","'opening': 0")
        assert expected==(dst/rel).read_text(encoding='utf-8'),rel
    agent=f'releases/{version}/player.py'
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8','BVR_RECOVERY_AGENT':agent,
        **dict.fromkeys(('BVR_TEST_AGENT','BVR_LEARNING_AGENT','BVR_CR83_AGENT','BVR_TERMINAL_AGENT'),agent)}
    checks=[]
    for script in ('test_cr84_recovery.py','test_agent.py','test_learning84.py','test_cr84_recovery_reservations.py','test_terminal_rules.py','test_maneuver_contract.py'):
        r=subprocess.run([sys.executable,str(ROOT/'scripts'/script)],env=env,capture_output=True,text=True,encoding='utf-8')
        checks.append(dict(script=script,exit_code=r.returncode,output=r.stdout+r.stderr))
    assert all(c['exit_code']==0 for c in checks),checks
    oldcheck=subprocess.run([sys.executable,str(ROOT/'scripts/test_cr84_recovery.py'),
        'RecoveryChecks.test_no_opening_offset_at_early_contact'],env={**env,'BVR_RECOVERY_AGENT':'releases/SkateGuard_v3_9_1/player.py'},
        capture_output=True,text=True,encoding='utf-8')
    assert oldcheck.returncode!=0 and'FAIL:'in oldcheck.stderr and'ERROR:'not in oldcheck.stderr
    subprocess.run([sys.executable,str(ROOT/'scripts/package.py'),'--agent',str(dst)],env=env,check=True)
    raw=ROOT/'dist'/(version+'.zip');archive=ROOT/'dist/CR8.4_recovery_candidate.zip'
    assert not archive.exists();raw.rename(archive);raw.with_suffix('.zip.sha256').unlink()
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix('.zip.sha256').write_text(digest+'  '+archive.name+'\n',encoding='utf-8')
    with zipfile.ZipFile(archive)as z:
        assert z.testzip()is None
        for p in dst.rglob('*.py'):assert z.read(version+'/'+p.relative_to(dst).as_posix())==p.read_bytes()
        assert not any(any(s in n.lower()for s in('config.json','browser_profile','.pyc','credential'))for n in z.namelist())
    for name,digest_before in hashes.items():assert hashlib.sha256((ROOT/'dist'/name).read_bytes()).hexdigest()==digest_before
    package=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,sha256=digest)
    index=ROOT/'release_versions.json';data=json.loads(index.read_text(encoding='utf-8'))
    assert not any(r['current_name']==archive.name for r in data['artifacts'])
    data['artifacts'].append(dict(original_name=version+'.zip',current_name=archive.name,platform_name=None,
        status='cr84_opening_ablation_local_candidate_platform_unmeasured',source_directory=str(dst.relative_to(ROOT)),
        bytes=package['bytes'],sha256=digest,platform_player_id=None,platform_created_beijing=None,
        built_at=datetime.now(timezone.utc).isoformat(),evidence='reports/CR84_RECOVERY_REVIEW.md'))
    for p in(index,ROOT/'dist/version_index.json'):p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    audit=dict(package=package,executed_checks=sum(int(re.search(r'Ran (\d+) tests?',c['output']).group(1))for c in checks),
        tests=checks,old_behavior_rejected=oldcheck.stdout+oldcheck.stderr,snapshots_verified=snapshots,
        historical_archives_unchanged=True,only_tactical_diff='pressure.POLICY opening35 ->0',
        comparison={k:v[k]for k in('before','after','transitions')})
    (ROOT/'validation/cr84_recovery_release_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(package=package,executed_checks=audit['executed_checks']),indent=2))

if __name__=='__main__':main()
