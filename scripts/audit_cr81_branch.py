"""Verify the independent CR8.1 branch, regressions and package identity."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile
from dist_artifacts import archive_path

ROOT=Path(__file__).resolve().parents[1]
AGENT='releases/SkateGuard_v3_14_0/player.py'
KEYS=('BVR_TEST_AGENT','BVR_FOCUS_AGENT','BVR_CR81_AGENT','BVR_CR81_ECONOMY_AGENT',
      'BVR_REVISION_AGENT','BVR_LEARNING_AGENT','BVR_TERMINAL_AGENT')
ENV={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8',**dict.fromkeys(KEYS,AGENT)}


def execute(args,env=ENV):
    p=subprocess.run([sys.executable,str(ROOT/'scripts'/args[0]),*args[1:]],env=env,capture_output=True,text=True,encoding='utf-8')
    return dict(command='python scripts/'+' '.join(args),exit_code=p.returncode,output=p.stdout+p.stderr)


def main():
    selection=json.loads((ROOT/'validation/cr81_branch_selection.json').read_text(encoding='utf-8'))
    branch_test='test_cr81_economy.py'if selection['global_ammo_gate']else'test_cr81_branch.py'
    tests=[execute([name])for name in (branch_test,'test_revision85.py','test_agent.py','test_maneuver_contract.py','test_terminal_rules.py')]
    assert all(t['exit_code']==0 for t in tests),tests
    original='releases/SkateGuard_v3_6_0/player.py'
    old=execute(['test_cr81_branch.py','CR81BranchChecks.test_pending_request_prevents_third_shot_before_telemetry'],
        {**ENV,'BVR_CR81_AGENT':original})
    assert old['exit_code']!=0 and 'FAIL:'in old['output']and 'ERROR:'not in old['output'],old
    folder=ROOT/'releases/SkateGuard_v3_14_0';snapshots=[]
    for label in selection['labels']:
        runs=list((ROOT/'experiments').glob('*_'+label));assert len(runs)==1
        assert(runs[0]/'summary.json').exists(),label
        source=runs[0]/'agent_source'
        for p in folder.rglob('*.py'):
            rel=p.relative_to(folder).as_posix().replace('focus314_core',selection['source_package'])
            assert(source/rel).read_text(encoding='utf-8').replace(selection['source_package'],'focus314_core')==p.read_text(encoding='utf-8'),rel
        snapshots.append(str(source.relative_to(ROOT)))
    baseline=ROOT/'releases/SkateGuard_v3_6_0'
    with zipfile.ZipFile(ROOT/'dist/CR8.1.zip')as z:
        assert z.testzip()is None
        for p in baseline.rglob('*.py'):assert z.read(baseline.name+'/'+p.relative_to(baseline).as_posix())==p.read_bytes()
    copy=ROOT/'experiments/cr81branch/reference81'
    for p in baseline.rglob('*.py'):
        rel=p.relative_to(baseline).as_posix().replace('focus36_core','reference81_core')
        assert(copy/rel).read_text(encoding='utf-8').replace('reference81_core','focus36_core')==p.read_text(encoding='utf-8')
    archive=archive_path('SkateGuard_v3_14_0.zip')
    with zipfile.ZipFile(archive)as z:
        assert z.testzip()is None
        for p in folder.rglob('*.py'):assert z.read(folder.name+'/'+p.relative_to(folder).as_posix())==p.read_bytes()
        assert not any(any(term in n.lower()for term in('browser_profile','config.json','.pyc','credentials'))for n in z.namelist())
    result=dict(tests=tests,executed_checks=sum(int(re.search(r'Ran (\d+) tests?',t['output']).group(1))for t in tests),
        confirmed_old_issue=old,original_cr81_archive_source_verified=True,baseline_namespace_copy_verified=True,
        verified_snapshots=snapshots,package=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,
            sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),crc_ok=True,python_source_bytes_match=True))
    (ROOT/'validation/cr81_branch_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items()if k not in('tests','confirmed_old_issue')},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
