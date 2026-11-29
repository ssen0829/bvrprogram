"""Audit source provenance, action/observation contracts and archive identity."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import zipfile
from dist_artifacts import archive_path

ROOT=Path(__file__).resolve().parents[1]
AGENT='releases/SkateGuard_v3_12_0/player.py'
KEYS=('BVR_TEST_AGENT','BVR_FOCUS_AGENT','BVR_CR83_AGENT','BVR_RECOVERY_AGENT',
      'BVR_TERMINAL_AGENT','BVR_LEARNING_AGENT','BVR_REVISION_AGENT','BVR_TEMPO_AGENT','BVR_ROLE_AGENT')
ENV={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8',**dict.fromkeys(KEYS,AGENT)}


def main():
    tests=[]
    commands=[['test_roles.py'],['test_revision85.py'],['test_cr83.py'],['test_agent.py'],
              ['test_maneuver_contract.py'],['test_terminal_rules.py']]
    commands += [['test_recovery.py','RecoveryChecks.'+name]for name in(
        'test_blocked_assignment_uses_other_valid_radar_target','test_support_stays_on_own_missile_target',
        'test_unconfirmed_request_does_not_retarget','test_reacquired_defensive_reference_is_retained')]
    for args in commands:
        proc=subprocess.run([sys.executable,str(ROOT/'scripts'/args[0]),*args[1:]],env=ENV,
            capture_output=True,text=True,encoding='utf-8')
        tests.append(dict(command='python scripts/'+' '.join(args),exit_code=proc.returncode,output=proc.stdout+proc.stderr))
        assert proc.returncode==0,tests[-1]
    proc=subprocess.run([sys.executable,str(ROOT/'scripts/test_roles.py'),
        'RoleChecks.test_pressure_role_can_fire_while_cover_role_preserves_ammo'],
        env={**ENV,'BVR_ROLE_AGENT':'releases/SkateGuard_v3_11_0/player.py'},
        capture_output=True,text=True,encoding='utf-8')
    assert proc.returncode!=0 and 'FAIL:'in proc.stderr and 'ERROR:'not in proc.stderr,proc.stderr
    folder=ROOT/'releases/SkateGuard_v3_12_0';archive=archive_path('SkateGuard_v3_12_0.zip')
    verified=[]
    with zipfile.ZipFile(archive)as z:
        assert z.testzip()is None
        sources={p.relative_to(folder).as_posix():p for p in folder.rglob('*.py')}
        assert {n.split('/',1)[1]for n in z.namelist()if n.endswith('.py')}==set(sources)
        for label in ('hybrid87_lead_pressure','hybrid87_lead_validation'):
            folders=list((ROOT/'experiments').glob('*_'+label));assert len(folders)==1
            snapshot=folders[0]/'agent_source'
            for rel,p in sources.items():
                prior=snapshot/rel.replace('roles312_core','lead_pressure_core')
                assert prior.read_text(encoding='utf-8').replace('lead_pressure_core','roles312_core')==p.read_text(encoding='utf-8'),(label,rel)
            verified.append(str(snapshot.relative_to(ROOT)))
        for rel,p in sources.items():assert z.read(folder.name+'/'+rel)==p.read_bytes()
        assert not any(any(term in n.lower()for term in('browser_profile','_private','config.json','.pyc'))for n in z.namelist())
    os.environ.update(dict.fromkeys(KEYS,AGENT));sys.path.insert(0,str(ROOT/'scripts'))
    from test_agent import fixture,module
    from package import validate_action
    raw,obs=fixture();p=module.Player();p.reset(side='red',platforms=list(obs));times=[]
    for _ in range(1500):
        raw['time']+=1;start=time.perf_counter();actions=p.step(obs);times.append((time.perf_counter()-start)*1000)
        for action in actions.values():validate_action(action)
    times.sort();digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix('.zip.sha256').write_text(digest+'  '+archive.name+'\n',encoding='ascii')
    result=dict(tests=tests,executed_checks=sum(int(re.search(r'Ran (\d+) tests?',t['output']).group(1))for t in tests),
        deliberate_policy_difference=dict(case='RoleChecks.test_pressure_role_can_fire_while_cover_role_preserves_ammo',
            old_version='actual CR8.5 / 3.11.0',exit_code=proc.returncode,output=proc.stdout+proc.stderr,
            note='New tactical behavior assertion, not an old engineering bug'),
        replaced_behavior='TempoChecks aged support target may remain nearest for aircraft1; support expiry, legal radar and launch gates still checked',
        verified_snapshots=verified,package=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,
            sha256=digest,crc_ok=True,source_bytes_match=True),
        profile=dict(steps=1500,p99_ms=times[1484],max_ms=max(times),note='Synthetic steps, not platform deadline guarantee'))
    (ROOT/'validation/roles_release_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items()if k not in('tests','deliberate_policy_difference')},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
