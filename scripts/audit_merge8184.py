"""Check release identity, original baseline, contract and strategy regressions."""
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
AGENT='releases/SkateGuard_v3_15_0/player.py'
ENV={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8',
     **dict.fromkeys(('BVR_8184_AGENT','BVR_TEST_AGENT','BVR_CR83_AGENT','BVR_TERMINAL_AGENT'),AGENT)}


def execute(args,env=ENV):
    p=subprocess.run([sys.executable,str(ROOT/'scripts'/args[0]),*args[1:]],env=env,capture_output=True,text=True,encoding='utf-8')
    return dict(command='python scripts/'+' '.join(args),exit_code=p.returncode,output=p.stdout+p.stderr)


def equal_namespace(left,right,old,new):
    files=list(left.rglob('*.py'))
    assert len(files)==len(list(right.rglob('*.py')))
    for p in files:
        rel=p.relative_to(left).as_posix().replace(old,new)
        assert p.read_text(encoding='utf-8').replace(old,new)==(right/rel).read_text(encoding='utf-8'),rel


def main():
    tests=[execute([s])for s in ('test_8184_nearest.py','test_cr83.py','test_agent.py','test_maneuver_contract.py','test_terminal_rules.py')]
    assert all(t['exit_code']==0 for t in tests),tests
    old=execute(['test_8184_nearest.py','NearestMergeChecks.test_nearest_eligible_target_keeps_geometry_even_when_covered_once',
                 'NearestMergeChecks.test_first_follow_windows_preserve_cr81'],
                {**ENV,'BVR_8184_AGENT':'releases/SkateGuard_v3_9_1/player.py'})
    assert old['exit_code']!=0 and 'FAIL:'in old['output'] and 'ERROR:'not in old['output'],old
    # This is a strategy difference, not proof that the older behavior was a bug.
    original=ROOT/'releases/SkateGuard_v3_9_1'
    with zipfile.ZipFile(ROOT/'dist/CR8.4.zip')as z:
        assert z.testzip()is None
        for p in original.rglob('*.py'):
            assert z.read(original.name+'/'+p.relative_to(original).as_posix())==p.read_bytes()
    equal_namespace(original,ROOT/'experiments/merge8184/reference84','learner391_core','reference84_core')
    folder=ROOT/'releases/SkateGuard_v3_15_0'
    snapshots=[]
    for label in ('merge8184_nearest8184','merge8184_nearest_holdout'):
        runs=list((ROOT/'experiments').glob('*_'+label));assert len(runs)==1
        assert(runs[0]/'summary.json').exists()
        equal_namespace(runs[0]/'agent_source',folder,'nearest8184_core','merge315_core')
        snapshots.append(str(runs[0].relative_to(ROOT)))
    archive=archive_path('SkateGuard_v3_15_0.zip')
    with zipfile.ZipFile(archive)as z:
        assert z.testzip()is None
        for p in folder.rglob('*'):
            if p.is_file()and p.suffix in('.py','.md','.json')and'__pycache__'not in p.parts:
                assert z.read(folder.name+'/'+p.relative_to(folder).as_posix())==p.read_bytes()
        assert not any(any(x in n.lower()for x in('browser_profile','config.json','.pyc','credentials'))for n in z.namelist())
    index=json.loads((ROOT/'release_versions.json').read_text(encoding='utf-8'))
    for r in index['artifacts']:
        assert hashlib.sha256((ROOT/'dist'/r['current_name']).read_bytes()).hexdigest()==r['sha256'],r['current_name']
    result=dict(tests=tests,executed_checks=sum(int(re.search(r'Ran (\d+) tests?',t['output']).group(1))for t in tests),
        baseline_strategy_differences_detected=old,original_cr84_archive_source_verified=True,
        baseline_namespace_copy_verified=True,verified_snapshots=snapshots,all_indexed_archive_hashes_verified=True,
        package=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,
                     sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),crc_ok=True,source_bytes_match=True))
    (ROOT/'validation/merge8184_release_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items()if k not in('tests','baseline_strategy_differences_detected')},indent=2))


if __name__=='__main__':main()
