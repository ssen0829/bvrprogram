"""Freeze and audit a validated 3.20 candidate without touching old archives."""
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
    data=json.loads((ROOT/'validation/initiative320_comparison.json').read_text(encoding='utf-8'))['selected']
    b,a=data['before'],data['after']
    assert len(data['pairs'])>=30
    assert a['counts']['error']==0 and a['counts']['loss']<=b['counts']['loss']
    assert a['counts']['win']>b['counts']['win'] and a['two_zero']>=b['two_zero'],(b,a)
    assert data['transitions'].get('regressed',0)==0
    before_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in(ROOT/'dist').glob('*.zip')}
    src=ROOT/'experiments/initiative320/teamheadon';old='initiative320_teamheadon_core'
    version='SkateGuard_v3_20_0';pkg='initiative320_core';dst=ROOT/'releases'/version
    assert not dst.exists(),'Immutable release already exists; choose a new version.'
    shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/old).rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace(old,pkg),encoding='utf-8')
    (dst/'README.md').write_text(f'''# CR8.1 REVENGE initiative candidate / 3.20.0

Parent: frozen SkateGuard3.19.0 / CR8.1_REVENGE (screenshot association).
Entry player.py; standard library only; no network access or external model.
Opponent tactics are inferred only from current-episode observable geometry.
An unfired team can open at62km only against an own-radar head-on target
(aspect<=15deg). Once an actual own missile confirms that opening geometry,
the unfired wingman can use the62km opening gate too. Otherwise the parent58km
first gate applies. Follow-up48km and cold30km gates, reservations, own-radar
requirements, incoming-missile defense and3.19 response memory are retained.
All learned state is cleared on reset. No opponent-name or red/blue special cases.

Local{len(data['pairs'])}-condition comparison: {b['counts']} -> {a['counts']}.
2:0 wins: {b['two_zero']} -> {a['two_zero']}.
No controlled seeds; synthetic pressure opponents are not leaderboard clones.
Candidate platform ELO unmeasured. No guarantee of victory or2:0.
Evidence: reports/INITIATIVE320_REVIEW.md in the repository.
''',encoding='utf-8')
    (dst/'PROVENANCE.md').write_text('Parent releases/SkateGuard_v3_19_0. Tested source experiments/initiative320/teamheadon.\n'
        'Changes: first-shot geometry in focus.py; confirmed shared opening profile in initiative.py; __init__.py export.\n'
        'Baseline and all rejected ablations retained. No historical ZIP or release overwritten.\n',encoding='utf-8')
    equal_namespace(src,dst,old,pkg);snapshots=[]
    for suffix in('screen','holdA','holdB','holdC'):
        runs=list((ROOT/'experiments').glob('*_initiative320_teamheadon_'+suffix));assert len(runs)==1
        equal_namespace(runs[0]/'agent_source',dst,old,pkg);snapshots.append(str(runs[0].relative_to(ROOT)))
    parent=ROOT/'releases/SkateGuard_v3_19_0'
    for p in parent.rglob('*.py'):
        if p.name in('focus.py','__init__.py'):continue
        rel=p.relative_to(parent).as_posix().replace('profile319_core',pkg)
        assert p.read_text(encoding='utf-8').replace('profile319_core',pkg)==(dst/rel).read_text(encoding='utf-8'),rel
    agent=f'releases/{version}/player.py'
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8',
         **dict.fromkeys(('BVR_INITIATIVE_AGENT','BVR_RESPONSE_AGENT','BVR_TEST_AGENT','BVR_RECOVERY_AGENT','BVR_TERMINAL_AGENT'),agent)}
    checks=[];python=ROOT/'bvr-mission-20261126/.venv/Scripts/python.exe'
    for script in('test_initiative320.py','test_response319.py','test_agent.py','test_cr84_recovery_reservations.py','test_terminal_rules.py','test_maneuver_contract.py'):
        r=subprocess.run([str(python),str(ROOT/'scripts'/script)],env=env,capture_output=True,text=True,encoding='utf-8')
        checks.append(dict(script=script,exit_code=r.returncode,output=r.stdout+r.stderr))
    assert all(c['exit_code']==0 for c in checks),checks
    oldcheck=subprocess.run([str(python),str(ROOT/'scripts/test_initiative320.py'),
        'InitiativeChecks.test_first_hot_shot_60km_on_both_sides'],
        env={**env,'BVR_INITIATIVE_AGENT':'releases/SkateGuard_v3_19_0/player.py'},capture_output=True,text=True,encoding='utf-8')
    assert oldcheck.returncode!=0 and'FAIL:'in oldcheck.stderr and'ERROR:'not in oldcheck.stderr
    subprocess.run([str(python),str(ROOT/'scripts/package.py'),'--agent',str(dst)],env=env,check=True)
    raw=ROOT/'dist'/(version+'.zip');archive=ROOT/'dist/CR8.1_REVENGE_initiative_candidate.zip'
    assert not archive.exists();raw.rename(archive);raw.with_suffix('.zip.sha256').unlink()
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix('.zip.sha256').write_text(digest+'  '+archive.name+'\n',encoding='utf-8')
    with zipfile.ZipFile(archive)as z:
        assert z.testzip()is None
        for p in dst.rglob('*.py'):assert z.read(version+'/'+p.relative_to(dst).as_posix())==p.read_bytes()
        assert not any(any(s in n.lower()for s in('config.json','browser_profile','.pyc','credential'))for n in z.namelist())
    for name,h in before_hashes.items():assert hashlib.sha256((ROOT/'dist'/name).read_bytes()).hexdigest()==h,name
    package=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,sha256=digest)
    audit=dict(package=package,tests=checks,executed_checks=sum(int(re.search(r'Ran (\d+) tests?',c['output']).group(1))for c in checks),
        previous_strategy_detected=oldcheck.stdout+oldcheck.stderr,snapshots_verified=snapshots,historical_archives_unchanged=True,
        comparison={k:v for k,v in data.items()if k!='pairs'})
    (ROOT/'validation/initiative320_release_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    index=ROOT/'release_versions.json';versions=json.loads(index.read_text(encoding='utf-8'))
    versions['artifacts'].append(dict(original_name=version+'.zip',current_name=archive.name,platform_name=None,
        status='local_confirmed_opening_geometry_candidate_platform_unmeasured',source_directory=str(dst.relative_to(ROOT)),
        bytes=package['bytes'],sha256=digest,platform_player_id=None,platform_created_beijing=None,
        built_at=datetime.now(timezone.utc).isoformat(),evidence='reports/INITIATIVE320_REVIEW.md'))
    for p in(index,ROOT/'dist/version_index.json'):p.write_text(json.dumps(versions,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(package=package,executed_checks=audit['executed_checks']),indent=2))


if __name__=='__main__':main()
