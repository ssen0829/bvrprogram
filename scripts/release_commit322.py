"""Release only a development candidate that improves without paired regressions."""
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import zipfile
from audit_merge8184 import equal_namespace
ROOT=Path(__file__).resolve().parents[1]


def main():
    data=json.loads((ROOT/'validation/commit322_comparison.json').read_text(encoding='utf-8'))
    assert data['local_gate_passed'],'No release: local gate failed'
    result=data['comparison'];b,a=result['before'],result['after']
    for side in ('red','blue'):
        assert a['side_counts'][side].get('win',0)>=b['side_counts'][side].get('win',0)
        assert a['side_counts'][side].get('loss',0)<=b['side_counts'][side].get('loss',0)
    old_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (ROOT/'dist').glob('*.zip')}
    src=ROOT/'experiments/commit322/delayed';old='commit322_core';pkg='commit322_release_core'
    version='SkateGuard_v3_22_0';dst=ROOT/'releases'/version
    assert not dst.exists(),'Immutable release already exists'
    shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/old).rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace(old,pkg),encoding='utf-8')
    snapshots=[]
    for label in ('commit322_delayed_screen','commit322_delayed_extended','commit322_delayed_extra','commit322_delayed_repeat'):
        runs=list((ROOT/'experiments').glob('*_'+label));assert len(runs)==1
        equal_namespace(runs[0]/'agent_source',dst,old,pkg);snapshots.append(str(runs[0].relative_to(ROOT)))
    equal_namespace(src,dst,old,pkg)
    parent=ROOT/'releases/SkateGuard_v3_19_0'
    for p in parent.rglob('*.py'):
        if p.name in ('focus.py','__init__.py'):continue
        rel=p.relative_to(parent).as_posix().replace('profile319_core',pkg)
        assert p.read_text(encoding='utf-8').replace('profile319_core',pkg)==(dst/rel).read_text(encoding='utf-8'),rel
    (dst/'README.md').write_text(f'''# Delayed response development candidate / 3.22.0

Parent: frozen 3.19 / CR8.1_REVENGE / Player245. Not 3.20 / CR8.8 /255.
3.21 experiments were rejected and never released.
Standard-library Player entry: player.py. No network or external model.

Keep first58km, cold30km, evasion44km and incoming-missile defense unchanged.
A fresh enemy missile (age0..3s) and current own-radar observation jointly
profile that shooter when the measured range is46..52km or60..70km.
Only after35s from that observation can a hot follow-up use54km instead48km.
35s reuses the inherited support interval; it does not identify the actual
enemy guidance behavior. Profiles are per-target and cleared on reset.
No name, Player ID or side-specific strategy lookup.

Local {len(result['pairs'])} paired conditions: {b['counts']} -> {a['counts']}.
2:0 wins: {b['two_zero']} -> {a['two_zero']}.
Additional repeated-condition checks: {data['repeat_comparison']['before']['counts']} -> {data['repeat_comparison']['after']['counts']}.
All conditions plus repeats have {data['effective_trajectory_pairs']} distinct trajectory pairs;
repeated trajectories are not independent strength evidence.
Uncontrolled seeds; synthetic opponents are not leaderboard source clones.
This is a small local improvement, not verified platform strength or ELO.
No guarantee of victory. Evidence: reports/COMMIT322_REVIEW.md in repository.
''',encoding='utf-8')
    (dst/'PROVENANCE.md').write_text('Parent releases/SkateGuard_v3_19_0. Frozen tested source experiments/commit322/delayed.\nChanges: focus.py confirmed-launch follow-up gate, reply.py episode-local launch profiles, __init__.py export.\nAll other parent Python modules preserved modulo namespace. Historical archives unchanged.\n',encoding='utf-8')
    agent=str(dst/'player.py');python=ROOT/'bvr-mission-20261126/.venv/Scripts/python.exe'
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8',
         **dict.fromkeys(('BVR_REPLY_AGENT','BVR_RESPONSE_AGENT','BVR_TEST_AGENT','BVR_RECOVERY_AGENT','BVR_TERMINAL_AGENT'),agent)}
    checks=[]
    for script in ('test_commit322.py','test_response319.py','test_agent.py','test_cr84_recovery_reservations.py','test_terminal_rules.py','test_maneuver_contract.py'):
        r=subprocess.run([str(python),str(ROOT/'scripts'/script)],env=env,capture_output=True,text=True,encoding='utf-8')
        checks.append(dict(script=script,exit_code=r.returncode,output=r.stdout+r.stderr))
    (ROOT/'validation/commit322_release_checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
    assert all(c['exit_code']==0 for c in checks),checks
    oldcheck=subprocess.run([str(python),str(ROOT/'scripts/test_commit322.py'),'CommitChecks.test_new_profile_keeps_parent_gate_on_both_sides'],
        env={**env,'BVR_REPLY_AGENT':str(ROOT/'experiments/reply321/range/player.py')},capture_output=True,text=True,encoding='utf-8')
    assert oldcheck.returncode!=0 and 'FAIL:'in oldcheck.stderr and 'ERROR:'not in oldcheck.stderr
    subprocess.run([str(python),str(ROOT/'scripts/package.py'),'--agent',str(dst)],env=env,check=True)
    raw=ROOT/'dist'/(version+'.zip');archive=ROOT/'dist/CR8.1_REVENGE_delayed_candidate.zip'
    assert not archive.exists();raw.rename(archive);raw.with_suffix('.zip.sha256').unlink()
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix('.zip.sha256').write_text(digest+'  '+archive.name+'\n',encoding='utf-8')
    with zipfile.ZipFile(archive)as z:
        assert z.testzip()is None
        for p in dst.rglob('*.py'):assert z.read(version+'/'+p.relative_to(dst).as_posix())==p.read_bytes()
        assert not any(any(s in n.lower()for s in ('config.json','browser_profile','.pyc','credential'))for n in z.namelist())
    for name,h in old_hashes.items():assert hashlib.sha256((ROOT/'dist'/name).read_bytes()).hexdigest()==h,name
    package=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,sha256=digest)
    audit=dict(package=package,checks=checks,executed_checks=sum(int(re.search(r'Ran (\d+) tests?',c['output']).group(1))for c in checks),
               regression_detected=oldcheck.stdout+oldcheck.stderr,snapshots_verified=snapshots,historical_archives_unchanged=True,
               comparison={k:v for k,v in result.items()if k!='pairs'},platform_strength_verified=False,
               effective_trajectory_pairs=data['effective_trajectory_pairs'],
               repeat_comparison={k:v for k,v in data['repeat_comparison'].items()if k!='pairs'})
    (ROOT/'validation/commit322_release_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    versions=json.loads((ROOT/'release_versions.json').read_text(encoding='utf-8'))
    versions['artifacts'].append(dict(original_name=version+'.zip',current_name=archive.name,platform_name=None,
        status='small_local_gain_platform_unmeasured',source_directory=str(dst.relative_to(ROOT)),bytes=package['bytes'],sha256=digest,
        platform_player_id=None,platform_created_beijing=None,built_at=datetime.now(timezone.utc).isoformat(),evidence='reports/COMMIT322_REVIEW.md'))
    for p in (ROOT/'release_versions.json',ROOT/'dist/version_index.json'):p.write_text(json.dumps(versions,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(package=package,executed_checks=audit['executed_checks']),indent=2))


if __name__=='__main__':main()
