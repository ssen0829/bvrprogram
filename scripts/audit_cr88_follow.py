"""Audit source identity, changed strategy gates, legal actions and archive bytes."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile
from dist_artifacts import archive_path
from audit_merge8184 import equal_namespace

ROOT=Path(__file__).resolve().parents[1]
AGENT='releases/SkateGuard_v3_16_0/player.py'
ENV={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8',
    **dict.fromkeys(('BVR_FOLLOW62_AGENT','BVR_CR83_AGENT','BVR_TEST_AGENT','BVR_TERMINAL_AGENT'),AGENT)}


def execute(script,args=(),env=ENV):
    r=subprocess.run([sys.executable,str(ROOT/'scripts'/script),*args],capture_output=True,text=True,encoding='utf-8',env=env)
    return dict(command='python scripts/'+script+' '+' '.join(args),exit_code=r.returncode,output=r.stdout+r.stderr)


def main():
    tests=[execute(s)for s in('test_cr88_follow.py','test_cr83.py','test_agent.py','test_maneuver_contract.py','test_terminal_rules.py')]
    assert all(x['exit_code']==0 for x in tests),tests
    old=execute('test_cr88_follow.py',['FollowChecks.test_hot_followup_60km_legal_without_pending_or_coverage'],
        {**ENV,'BVR_FOLLOW62_AGENT':'releases/SkateGuard_v3_15_0/player.py'})
    assert old['exit_code']!=0 and'FAIL:'in old['output']and'ERROR:'not in old['output'],old
    release=ROOT/'releases/SkateGuard_v3_16_0';snapshots=[]
    for label in('cr88_follow62_screen','cr88_follow62_holdout'):
        runs=list((ROOT/'experiments').glob('*_'+label));assert len(runs)==1 and(runs[0]/'summary.json').exists()
        equal_namespace(runs[0]/'agent_source',release,'follow62_core','follow316_core');snapshots.append(str(runs[0].relative_to(ROOT)))
    baseline=ROOT/'releases/SkateGuard_v3_15_0'
    for p in baseline.rglob('*.py'):
        rel=p.relative_to(baseline).as_posix().replace('merge315_core','follow316_core')
        text=p.read_text(encoding='utf-8').replace('merge315_core','follow316_core')
        if p.name=='focus.py':text=text.replace('FOLLOW=54000','FOLLOW=62000')
        assert text==(release/rel).read_text(encoding='utf-8'),rel
    archive=archive_path('SkateGuard_v3_16_0.zip')
    with zipfile.ZipFile(archive)as z:
        assert z.testzip()is None
        for p in release.rglob('*.py'):assert z.read(release.name+'/'+p.relative_to(release).as_posix())==p.read_bytes()
        assert not any(any(v in n.lower()for v in('browser_profile','config.json','.pyc','credential'))for n in z.namelist())
    for r in json.loads((ROOT/'release_versions.json').read_text(encoding='utf-8'))['artifacts']:
        assert hashlib.sha256((ROOT/'dist'/r['current_name']).read_bytes()).hexdigest()==r['sha256'],r['current_name']
    result=dict(tests=tests,executed_checks=sum(int(re.search(r'Ran (\d+) tests?',x['output']).group(1))for x in tests),
        baseline_strategy_difference_detected=old,only_behavioral_diff='focus.FOLLOW 54000 ->62000',
        source_snapshots_verified=snapshots,historical_archive_hashes_unchanged=True,
        package=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),crc_ok=True))
    (ROOT/'validation/cr88_release_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items()if k not in('tests','baseline_strategy_difference_detected')},indent=2))


if __name__=='__main__':main()
