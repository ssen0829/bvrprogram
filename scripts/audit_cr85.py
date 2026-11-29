from dist_artifacts import archive_path
"""Verify submitted source against frozen matches, meaningful regressions and ZIP."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import zipfile

ROOT=Path(__file__).resolve().parents[1]
AGENT='releases/SkateGuard_v3_10_0/player.py'
ENV={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8',
     **{key:AGENT for key in ('BVR_TEST_AGENT','BVR_FOCUS_AGENT','BVR_CR83_AGENT',
                              'BVR_RECOVERY_AGENT','BVR_TERMINAL_AGENT','BVR_LEARNING_AGENT','BVR_REVISION_AGENT')}}


def main():
    tests=[]
    commands=[['test_revision85.py'],['test_learning84.py'],['test_cr83.py'],['test_agent.py'],['test_maneuver_contract.py'],['test_terminal_rules.py']]
    commands += [['test_recovery.py','RecoveryChecks.'+name] for name in (
        'test_blocked_assignment_uses_other_valid_radar_target','test_support_stays_on_own_missile_target',
        'test_unconfirmed_request_does_not_retarget','test_reacquired_defensive_reference_is_retained')]
    for args in commands:
        proc=subprocess.run([sys.executable,str(ROOT/'scripts'/args[0]),*args[1:]],env=ENV,
            capture_output=True,text=True,encoding='utf-8')
        tests.append(dict(command='python scripts/'+' '.join(args),exit_code=proc.returncode,
            output=proc.stdout+proc.stderr))
        assert proc.returncode==0,tests[-1]
    old=[]
    for case in ('test_pending_mate_request_counts_toward_coverage',
                 'test_early_defensive_shot_keeps_same_reference',
                 'test_only_second_ship_offsets_during_opening'):
        proc=subprocess.run([sys.executable,str(ROOT/'scripts/test_cr83.py'),'CR83Checks.'+case],
            env={**ENV,'BVR_CR83_AGENT':'releases/SkateGuard_v3_7_0/player.py'},
            capture_output=True,text=True,encoding='utf-8')
        assert proc.returncode!=0 and 'FAIL:' in proc.stderr and 'ERROR:' not in proc.stderr,proc.stderr
        old.append(dict(case=case,exit_code=proc.returncode,output=proc.stdout+proc.stderr))
    proc=subprocess.run([sys.executable,str(ROOT/'scripts/test_learning84.py'),
        'LearningChecks.test_learned_target_requires_closer_followup'],
        env={**ENV,'BVR_LEARNING_AGENT':'releases/SkateGuard_v3_8_0/player.py'},
        capture_output=True,text=True,encoding='utf-8')
    assert proc.returncode!=0 and 'FAIL:' in proc.stderr and 'ERROR:' not in proc.stderr,proc.stderr
    old.append(dict(case='test_learned_target_requires_closer_followup',exit_code=proc.returncode,
                    output=proc.stdout+proc.stderr))
    proc=subprocess.run([sys.executable,str(ROOT/'scripts/test_learning84.py'),
        'LearningChecks.test_non_headon_target_is_not_learned_as_confirmed_evasion'],
        env={**ENV,'BVR_LEARNING_AGENT':'experiments/cr84/passive84/player.py'},
        capture_output=True,text=True,encoding='utf-8')
    assert proc.returncode!=0 and 'FAIL:' in proc.stderr and 'ERROR:' not in proc.stderr,proc.stderr
    old.append(dict(case='test_non_headon_target_is_not_learned_as_confirmed_evasion',
                    old_version='rejected passive84 draft',exit_code=proc.returncode,
                    output=proc.stdout+proc.stderr))
    proc=subprocess.run([sys.executable,str(ROOT/'scripts/test_revision85.py'),
        'RevisionChecks.test_new_enemy_launch_revokes_passive_response_memory'],
        env={**ENV,'BVR_REVISION_AGENT':'releases/SkateGuard_v3_9_1/player.py'},
        capture_output=True,text=True,encoding='utf-8')
    assert proc.returncode!=0 and 'FAIL:' in proc.stderr and 'ERROR:' not in proc.stderr,proc.stderr
    old.append(dict(case='test_new_enemy_launch_revokes_passive_response_memory',
        old_version='CR8.4 / 3.9.1',exit_code=proc.returncode,output=proc.stdout+proc.stderr))
    folder=ROOT/'releases/SkateGuard_v3_10_0';archive=archive_path('SkateGuard_v3_10_0.zip')
    snapshots=[next((ROOT/'experiments').glob('*_'+label))/'agent_source'
               for label in ('cr85_revision','cr85_revision_holdout')]
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        sources={p.relative_to(folder).as_posix():p for p in folder.rglob('*.py')}
        assert {n.split('/',1)[1] for n in z.namelist()if n.endswith('.py')}==set(sources)
        for rel,p in sources.items():
            assert z.read(folder.name+'/'+rel)==p.read_bytes()
            for snapshot in snapshots:
                prior=snapshot/rel.replace('revision310_core','revision85_core')
                assert prior.read_text(encoding='utf-8').replace('revision85_core','revision310_core')==p.read_text(encoding='utf-8'),rel
        assert not any(any(term in n.lower() for term in ('browser_profile','_private','config.json','.pyc'))for n in z.namelist())
    os.environ['BVR_TEST_AGENT']=AGENT
    sys.path.insert(0,str(ROOT/'scripts'))
    from test_agent import fixture,module
    from package import validate_action
    raw,obs=fixture();p=module.Player();p.reset(side='red',platforms=list(obs));times=[]
    for _ in range(1500):
        raw['time']+=1;start=time.perf_counter();actions=p.step(obs);times.append((time.perf_counter()-start)*1000)
        for action in actions.values():validate_action(action)
    times.sort();digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix('.zip.sha256').write_text(digest+'  '+archive.name+'\n',encoding='ascii')
    total=sum(int(re.search(r'Ran (\d+) tests?',t['output']).group(1))for t in tests)
    result=dict(tests=tests,executed_checks=total,old_version_expected_behavioral_failures=old,
        package=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,sha256=digest,
            crc_ok=True,source_bytes_match=True,tested_frozen_snapshots_match_after_package_rename=True),
        profile=dict(steps=1500,median_ms=times[750],p99_ms=times[1484],max_ms=max(times),
            note='Synthetic observations; no platform deadline guarantee.'))
    (ROOT/'validation/cr85_release_audit.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items()if k not in ('tests','old_version_expected_behavioral_failures')},indent=2))


if __name__=='__main__':main()
