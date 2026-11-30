"""Release only if the complete 28-condition profile comparison passes."""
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
    comparison=json.loads((ROOT/'validation/profile319_comparison.json').read_text(encoding='utf-8'))['selected']
    b,a=comparison['before'],comparison['after']
    assert len(comparison['pairs'])==28
    assert a['counts']['error']==0 and a['counts']['loss']<=b['counts']['loss']
    assert a['counts']['win']>b['counts']['win'],(b,a)
    assert comparison['transitions'].get('regressed',0)==0,comparison['transitions']
    historical={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (ROOT/'dist').glob('*.zip')}
    src=ROOT/'experiments/response319/profile';old='response319_profile_core'
    version='SkateGuard_v3_19_0';pkg='profile319_core';dst=ROOT/'releases'/version
    assert not dst.exists(),'Release directories are immutable; use another version.'
    shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/old).rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace(old,pkg),encoding='utf-8')
    (dst/'README.md').write_text(f'''# CR8.4 REVENGE adaptive candidate / 3.19.0

Parent: frozen SkateGuard 3.18.0. Entry player.py; standard library only.
Opponent profiles use current-episode radar and observed missile information.
First confirmed shot geometry is stored per target. Initially head-on active
opponents retain the parent policy. Initially oblique (15-60deg) active opponents
can be classified after a confirmed shot and a fresh own-radar turn observation
(4-35s, aspect>=110deg). Such targets use the44km follow-up gate and no extra
fixed35s withdrawal. Parent passive-target withdrawal and missile defense remain.
Reset discards all opponent profile state. No opponent-name or side-specific rules.

Local28-condition comparison: {b['counts']} -> {a['counts']}.
2:0 wins: {b['two_zero']} -> {a['two_zero']}.
Mission seeds uncontrolled. Synthetic opponents are not leaderboard clones.
No platform evaluation of this candidate. No guarantee of wins or2:0.
Report: reports/PROFILE319_REVIEW.md in the repository.
''',encoding='utf-8')
    (dst/'PROVENANCE.md').write_text('Parent releases/SkateGuard_v3_18_0. Tested source experiments/response319/profile.\n'
        'Only tactical file changed: learned.py; namespace renamed for import isolation.\n'
        'Broad and per-jet variants were rejected; no changes to historic releases.\n',encoding='utf-8')
    equal_namespace(src,dst,old,pkg)
    snapshots=[]
    for suffix in ('screen','holdA','holdB','holdC'):
        runs=list((ROOT/'experiments').glob('*_response319_profile_'+suffix));assert len(runs)==1
        equal_namespace(runs[0]/'agent_source',dst,old,pkg);snapshots.append(str(runs[0].relative_to(ROOT)))
    for p in (ROOT/'releases/SkateGuard_v3_18_0').rglob('*.py'):
        if p.name=='learned.py':continue
        rel=p.relative_to(ROOT/'releases/SkateGuard_v3_18_0').as_posix().replace('recovery318_core',pkg)
        assert p.read_text(encoding='utf-8').replace('recovery318_core',pkg)==(dst/rel).read_text(encoding='utf-8'),rel
    agent=f'releases/{version}/player.py'
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8',
         **dict.fromkeys(('BVR_RESPONSE_AGENT','BVR_TEST_AGENT','BVR_RECOVERY_AGENT','BVR_TERMINAL_AGENT'),agent)}
    checks=[]
    python=ROOT/'bvr-mission-20261126/.venv/Scripts/python.exe'
    for script in ('test_response319.py','test_agent.py','test_cr84_recovery_reservations.py','test_terminal_rules.py','test_maneuver_contract.py'):
        r=subprocess.run([str(python),str(ROOT/'scripts'/script)],env=env,capture_output=True,text=True,encoding='utf-8')
        checks.append(dict(script=script,exit_code=r.returncode,output=r.stdout+r.stderr))
    assert all(c['exit_code']==0 for c in checks),checks
    oldcheck=subprocess.run([str(python),str(ROOT/'scripts/test_response319.py'),
        'ResponseChecks.test_active_evasive_opponent_is_learned_on_both_sides'],
        env={**env,'BVR_RESPONSE_AGENT':'releases/SkateGuard_v3_18_0/player.py'},capture_output=True,text=True,encoding='utf-8')
    assert oldcheck.returncode!=0 and'FAIL:'in oldcheck.stderr and'ERROR:'not in oldcheck.stderr
    subprocess.run([str(python),str(ROOT/'scripts/package.py'),'--agent',str(dst)],env=env,check=True)
    raw=ROOT/'dist'/(version+'.zip');archive=ROOT/'dist/CR8.4_REVENGE_adaptive_candidate.zip'
    assert not archive.exists();raw.rename(archive);raw.with_suffix('.zip.sha256').unlink()
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix('.zip.sha256').write_text(digest+'  '+archive.name+'\n',encoding='utf-8')
    with zipfile.ZipFile(archive)as z:
        assert z.testzip()is None
        for p in dst.rglob('*.py'):assert z.read(version+'/'+p.relative_to(dst).as_posix())==p.read_bytes()
        assert not any(any(s in n.lower()for s in('config.json','browser_profile','.pyc','credential'))for n in z.namelist())
    for name,before in historical.items():assert hashlib.sha256((ROOT/'dist'/name).read_bytes()).hexdigest()==before,name
    package=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,sha256=digest)
    audit=dict(package=package,tests=checks,executed_checks=sum(int(re.search(r'Ran (\d+) tests?',c['output']).group(1))for c in checks),
        old_strategy_rejected=oldcheck.stdout+oldcheck.stderr,snapshots_verified=snapshots,
        historical_archives_unchanged=True,only_tactical_file_changed='learned.py',comparison={k:v for k,v in comparison.items()if k!='pairs'})
    (ROOT/'validation/profile319_release_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    index=ROOT/'release_versions.json';data=json.loads(index.read_text(encoding='utf-8'))
    data['artifacts'].append(dict(original_name=version+'.zip',current_name=archive.name,platform_name=None,
        status='local_opponent_profile_candidate_platform_unmeasured',source_directory=str(dst.relative_to(ROOT)),
        bytes=package['bytes'],sha256=digest,platform_player_id=None,platform_created_beijing=None,
        built_at=datetime.now(timezone.utc).isoformat(),evidence='reports/PROFILE319_REVIEW.md'))
    for p in(index,ROOT/'dist/version_index.json'):p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(package=package,executed_checks=audit['executed_checks']),indent=2))


if __name__=='__main__':main()
