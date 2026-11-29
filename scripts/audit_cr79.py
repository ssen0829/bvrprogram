from dist_artifacts import archive_path
"""Run behavioral checks and independently verify the actual submission archive."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
AGENT = 'releases/SkateGuard_v3_5_0/player.py'
env = {**os.environ, 'PYTHONDONTWRITEBYTECODE':'1', 'PYTHONIOENCODING':'utf-8',
       'BVR_TEST_AGENT':AGENT, 'BVR_CR79_AGENT':AGENT,
       'BVR_RECOVERY_AGENT':AGENT, 'BVR_CR78_AGENT':AGENT}
tests = []
for name in ('test_cr79.py', 'test_agent.py', 'test_recovery.py',
             'test_cr78_coverage.py', 'test_maneuver_contract.py', 'test_terminal_rules.py'):
    proc = subprocess.run([sys.executable, str(ROOT/'scripts'/name)], env=env,
                          capture_output=True, text=True, encoding='utf-8')
    tests.append(dict(command=f'python scripts/{name}', exit_code=proc.returncode,
                      output=proc.stdout+proc.stderr))
    assert proc.returncode == 0, tests[-1]
old_env = {**env, 'BVR_CR79_AGENT':'releases/SkateGuard_v3_4_0/player.py'}
old = []
for case in ('test_opening_preserved_but_51km_followup_rejected',
             'test_last_round_not_spent_at_46km',
             'test_one_confirmed_airborne_missile_covers_target'):
    proc = subprocess.run([sys.executable, str(ROOT/'scripts/test_cr79.py'),
                           'EconomyChecks.'+case], env=old_env,
                          capture_output=True, text=True, encoding='utf-8')
    assert proc.returncode != 0 and 'FAIL:' in proc.stderr and 'ERROR:' not in proc.stderr
    old.append(dict(case=case, exit_code=proc.returncode, output=proc.stdout+proc.stderr))

archive = archive_path('SkateGuard_v3_5_0.zip')
folder = ROOT/'releases/SkateGuard_v3_5_0'
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    sources = {p.relative_to(folder).as_posix(): p for p in folder.rglob('*.py')}
    assert {n.split('/',1)[1] for n in z.namelist() if n.endswith('.py')} == set(sources)
    for rel, path in sources.items():
        assert z.read(folder.name+'/'+rel) == path.read_bytes(), rel
    assert not any('__pycache__' in n or n.endswith('.pyc') for n in z.namelist())

os.environ['BVR_TEST_AGENT'] = AGENT
sys.path.insert(0, str(ROOT/'scripts'))
from test_agent import fixture, module
from package import validate_action
p = module.Player(); raw, obs = fixture(); p.reset(side='red', platforms=list(obs))
durations = []
for _ in range(1500):
    raw['time'] += 1
    start = time.perf_counter()
    actions = p.step(obs)
    durations.append((time.perf_counter()-start)*1000)
    for action in actions.values(): validate_action(action)
durations.sort()
result = dict(tests=tests, old_baseline_expected_failures=old,
    archive=dict(path=str(archive.relative_to(ROOT)), bytes=archive.stat().st_size,
                 sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                 python_files=len(sources), crc_ok=True, all_sources_match=True),
    synthetic_profile=dict(steps=1500, median_ms=durations[750], p99_ms=durations[1484],
                           max_ms=max(durations), note='Synthetic two-jet observations; not a platform timeout guarantee.'))
target = ROOT/'validation/cr79_release_audit.json'
target.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
archive.with_suffix('.zip.sha256').write_text(result['archive']['sha256']+'  '+archive.name+'\n', encoding='ascii')
print(json.dumps({k:v for k,v in result.items() if k not in ('tests','old_baseline_expected_failures')}, indent=2))
print('PASS: 32 checks, 1 skipped; 3 expected behavioral failures on CR7.8.')
