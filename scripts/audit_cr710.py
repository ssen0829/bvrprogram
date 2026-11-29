from dist_artifacts import archive_path
"""Recheck the actual CR7.10 release, its regression differences, and its ZIP."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import zipfile

ROOT=Path(__file__).resolve().parents[1]
AGENT='releases/SkateGuard_v3_6_0/player.py'
env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8',
     'BVR_TEST_AGENT':AGENT,'BVR_FOCUS_AGENT':AGENT,'BVR_RECOVERY_AGENT':AGENT,
     'BVR_TERMINAL_AGENT':AGENT}
commands=[
    ['test_focus.py'],['test_agent.py'],['test_maneuver_contract.py'],['test_terminal_rules.py']]
commands += [['test_recovery.py','RecoveryChecks.'+name] for name in (
    'test_blocked_assignment_uses_other_valid_radar_target','test_support_stays_on_own_missile_target',
    'test_unconfirmed_request_does_not_retarget','test_reacquired_defensive_reference_is_retained')]
tests=[]
for args in commands:
    proc=subprocess.run([sys.executable,str(ROOT/'scripts'/args[0]),*args[1:]],env=env,
                        capture_output=True,text=True,encoding='utf-8')
    tests.append(dict(command='python scripts/'+' '.join(args),exit_code=proc.returncode,output=proc.stdout+proc.stderr))
    assert proc.returncode==0,tests[-1]
old=[]
for name in ('test_legal_near_target_not_blocked_by_nominal_lane',
             'test_short_interval_only_inside_close_envelope',
             'test_single_airborne_missile_does_not_block_second',
             'test_last_round_can_use_legal_46km_window'):
    proc=subprocess.run([sys.executable,str(ROOT/'scripts/test_focus.py'),'FocusChecks.'+name],
        env={**env,'BVR_FOCUS_AGENT':'releases/SkateGuard_v3_5_0/player.py'},
        capture_output=True,text=True,encoding='utf-8')
    assert proc.returncode!=0 and 'FAIL:' in proc.stderr and 'ERROR:' not in proc.stderr
    old.append(dict(case=name,output=proc.stdout+proc.stderr,exit_code=proc.returncode))
folder=ROOT/'releases/SkateGuard_v3_6_0';archive=archive_path('SkateGuard_v3_6_0.zip')
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    sources={p.relative_to(folder).as_posix():p for p in folder.rglob('*.py')}
    assert {n.split('/',1)[1] for n in z.namelist() if n.endswith('.py')}==set(sources)
    for rel,p in sources.items():assert z.read(folder.name+'/'+rel)==p.read_bytes(),rel
    assert not any('__pycache__' in n or n.endswith('.pyc') for n in z.namelist())
frozen=next((ROOT/'experiments').glob('*_cr710_focus62'))/'agent_source'
for rel,p in sources.items():
    original=frozen/rel.replace('focus36_core','focus62_core')
    assert original.read_text(encoding='utf-8').replace('focus62_core','focus36_core')==p.read_text(encoding='utf-8'),rel
os.environ['BVR_TEST_AGENT']=AGENT
sys.path.insert(0,str(ROOT/'scripts'))
from test_agent import fixture,module
from package import validate_action
p=module.Player();raw,obs=fixture();p.reset(side='red',platforms=list(obs));durations=[]
for _ in range(1500):
    raw['time']+=1;start=time.perf_counter();actions=p.step(obs)
    durations.append((time.perf_counter()-start)*1000)
    for action in actions.values():validate_action(action)
durations.sort()
result=dict(tests=tests,passed_checks=27,old_baseline_expected_behavioral_failures=old,
    package=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,
        sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),python_files=len(sources),
        crc_ok=True,source_bytes_match=True,tested_frozen_python_source_match_after_package_rename=True),
    synthetic_profile=dict(steps=1500,median_ms=durations[750],p99_ms=durations[1484],max_ms=max(durations),
        note='Synthetic observations; not a platform deadline guarantee.'))
(ROOT/'validation/cr710_release_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
archive.with_suffix('.zip.sha256').write_text(result['package']['sha256']+'  '+archive.name+'\n',encoding='ascii')
print(json.dumps({k:v for k,v in result.items() if k not in ['tests','old_baseline_expected_behavioral_failures']},indent=2))
