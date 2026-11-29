from dist_artifacts import archive_path
"""Check the submitted source, regression tests, and immutable evaluation snapshot."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
AGENT = 'releases/SkateGuard_v3_7_0/player.py'
env = {**os.environ, 'PYTHONDONTWRITEBYTECODE':'1', 'PYTHONIOENCODING':'utf-8',
    **{key:AGENT for key in ('BVR_TEST_AGENT','BVR_FOCUS_AGENT','BVR_CR82_AGENT',
                            'BVR_RECOVERY_AGENT','BVR_TERMINAL_AGENT')}}
tests = []
for script in ('test_cr82.py','test_agent.py','test_maneuver_contract.py','test_terminal_rules.py'):
    proc = subprocess.run([sys.executable, str(ROOT/'scripts'/script)], env=env,
        capture_output=True, text=True, encoding='utf-8')
    tests.append(dict(command='python scripts/'+script, exit_code=proc.returncode,
                      output=proc.stdout+proc.stderr))
    assert proc.returncode == 0, tests[-1]
old = []
for case in ('test_uncovered_legal_target_precedes_closer_covered_target','test_follow_up_waits_inside_48km'):
    proc = subprocess.run([sys.executable,str(ROOT/'scripts/test_cr82.py'),'CR82Checks.'+case],
        env={**env,'BVR_CR82_AGENT':'releases/SkateGuard_v3_6_0/player.py'},
        capture_output=True,text=True,encoding='utf-8')
    assert proc.returncode != 0 and 'FAIL:' in proc.stderr and 'ERROR:' not in proc.stderr, proc.stderr
    old.append(dict(case=case, output=proc.stdout+proc.stderr))
folder=ROOT/'releases/SkateGuard_v3_7_0'
frozen=next((ROOT/'experiments').glob('*_cr82_close'))/'agent_source'
archive=archive_path('SkateGuard_v3_7_0.zip')
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for p in folder.rglob('*.py'):
        rel=p.relative_to(folder).as_posix()
        assert z.read(folder.name+'/'+rel)==p.read_bytes()
        prior=frozen/rel.replace('coverage37_core','close82_core')
        assert prior.read_text(encoding='utf-8').replace('close82_core','coverage37_core')==p.read_text(encoding='utf-8')
    assert not any('browser_profile' in n or '_private' in n or n.endswith('.pyc') for n in z.namelist())
digest=hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix('.zip.sha256').write_text(digest+'  '+archive.name+'\n',encoding='ascii')
result=dict(tests=tests, old_version_expected_failures=old, zip_crc_ok=True,
    source_matches_zip=True, source_matches_tested_snapshot_after_rename=True,
    package=dict(path=str(archive), bytes=archive.stat().st_size, sha256=digest))
(ROOT/'validation/cr82_release_audit.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result['package'],indent=2))
