"""Audit observed-pressure release, frozen-source identity and regression evidence."""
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
AGENT='releases/SkateGuard_v3_13_0/player.py'
KEYS=('BVR_TEST_AGENT','BVR_FOCUS_AGENT','BVR_CR83_AGENT','BVR_RECOVERY_AGENT',
      'BVR_TERMINAL_AGENT','BVR_LEARNING_AGENT','BVR_REVISION_AGENT','BVR_TEMPO_AGENT','BVR_OBSERVED_AGENT')
ENV={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8',**dict.fromkeys(KEYS,AGENT)}


def execute(args,env=ENV):
    proc=subprocess.run([sys.executable,str(ROOT/'scripts'/args[0]),*args[1:]],env=env,
        capture_output=True,text=True,encoding='utf-8')
    return dict(command='python scripts/'+' '.join(args),exit_code=proc.returncode,output=proc.stdout+proc.stderr)


def main():
    tests=[execute([name])for name in ('test_observed_pressure.py','test_agent.py','test_maneuver_contract.py','test_terminal_rules.py')]
    assert all(t['exit_code']==0 for t in tests),tests
    old=execute(['test_observed_pressure.py','ObservedPressureChecks.test_late_retaliation_cannot_reclassify_opening'],
        {**ENV,'BVR_OBSERVED_AGENT':'experiments/reply88/observed_pressure/player.py'})
    assert old['exit_code']!=0 and 'FAIL:'in old['output']and 'ERROR:'not in old['output'],old
    folder=ROOT/'releases/SkateGuard_v3_13_0'
    snapshots=[]
    for label in ('reply88_opening','reply88_opening_holdout'):
        runs=list((ROOT/'experiments').glob('*_'+label));assert len(runs)==1
        assert (runs[0]/'summary.json').exists(),label
        source=runs[0]/'agent_source'
        current={p.relative_to(folder).as_posix():p for p in folder.rglob('*.py')}
        normalized={r.replace('observed313_core','opening_pressure_core')for r in current}
        assert normalized=={p.relative_to(source).as_posix()for p in source.rglob('*.py')}
        for rel,p in current.items():
            prior=source/rel.replace('observed313_core','opening_pressure_core')
            assert prior.read_text(encoding='utf-8').replace('opening_pressure_core','observed313_core')==p.read_text(encoding='utf-8'),rel
        snapshots.append(str(source.relative_to(ROOT)))
    # Baseline namespace copy has exactly the same runtime sources as published CR8.5.
    original=ROOT/'releases/SkateGuard_v3_11_0';copy=ROOT/'experiments/reply88/baseline311'
    for p in original.rglob('*.py'):
        rel=p.relative_to(original).as_posix().replace('tempo311_core','baseline311_core')
        assert (copy/rel).read_text(encoding='utf-8').replace('baseline311_core','tempo311_core')==p.read_text(encoding='utf-8')
    archive=archive_path('SkateGuard_v3_13_0.zip')
    with zipfile.ZipFile(archive)as z:
        assert z.testzip()is None
        for p in folder.rglob('*.py'):assert z.read(folder.name+'/'+p.relative_to(folder).as_posix())==p.read_bytes()
        assert not any(any(term in n.lower()for term in ('browser_profile','config.json','.pyc','credentials'))for n in z.namelist())
    os.environ.update(dict.fromkeys(KEYS,AGENT));sys.path.insert(0,str(ROOT/'scripts'))
    from test_agent import fixture,module
    from package import validate_action
    raw,obs=fixture();player=module.Player();player.reset(side='red',platforms=list(obs));times=[]
    for _ in range(1500):
        raw['time']+=1;start=time.perf_counter();actions=player.step(obs);times.append((time.perf_counter()-start)*1000)
        for action in actions.values():validate_action(action)
    times.sort();digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    result=dict(tests=tests,executed_checks=sum(int(re.search(r'Ran (\d+) tests?',t['output']).group(1))for t in tests),
        regression_old_candidate=old,verified_snapshots=snapshots,baseline_namespace_copy_verified=True,
        package=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,sha256=digest,crc_ok=True,python_source_bytes_match=True),
        profile=dict(steps=1500,p99_ms=times[1484],max_ms=max(times),note='Synthetic observations; not a platform runtime guarantee'))
    (ROOT/'validation/observed_release_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items()if k not in ('tests','regression_old_candidate')},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
