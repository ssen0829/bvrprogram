"""Serial, isolated matches against fixed opponents. Run using the project venv."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / 'bvr-mission-20261126'
OPPONENTS = {'grind': ROOT/'grind/grind/player.py', 'wall': ROOT/'wall_bt/wall_bt/player.py',
             'demo': ROOT/'bt_demo/bt_demo/player.py'}
IMAGE = 'registry.baiyangtimes.com/cloud/afsim_mission:v1.1.12'


def docker_exe():
    found = shutil.which('docker')
    if found:
        return found
    p = Path(os.environ.get('LOCALAPPDATA', ''))/'Programs/DockerDesktop/resources/bin/docker.exe'
    if p.exists():
        return str(p)
    raise RuntimeError('Docker CLI not found')


def docker(*args):
    return subprocess.run([docker_exe(), *map(str, args)], check=True, capture_output=True, text=True)


def start_mission(name, port):
    scenario = ENV/'scenarios/air_to_air'
    docker('run', '-d', '--name', name, '-p', f'127.0.0.1:{port}:19920',
           '-v', f'{scenario}:/scenario:ro', '-w', '/scenario', IMAGE,
           '/afsim290/install/linux/bin/mission', '/scenario/2v2_six_dof.20250214-rl-decision.txt')
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        try:
            with socket.create_connection(('127.0.0.1', port), timeout=1):
                return
        except OSError:
            time.sleep(0.5)
    raise RuntimeError('mission port did not become ready')


def fingerprint(folder):
    h = hashlib.sha256()
    for p in sorted(p for p in folder.rglob('*') if p.suffix in ('.py','.json') and '__pycache__' not in p.parts):
        h.update(p.relative_to(folder).as_posix().encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def worker(args):
    from telemetry import install, analyze
    frame_stream = install(Path(args.output))
    from bvr_env.runner import run_match, load_player
    # Capture actual normalized observations without changing the environment package.
    import bvr_env.runner as runner
    original = runner.load_player
    handles = []
    def traced(path, side):
        # Static local imports are cached by package name. Reject cross-version
        # collisions rather than silently testing the wrong opponent settings.
        for package in Path(path).parent.iterdir():
            if package.is_dir() and (package/'__init__.py').exists():
                cached=sys.modules.get(package.name)
                cached_file=getattr(cached,'__file__',None)
                if cached_file and Path(cached_file).resolve().parent != package.resolve():
                    raise RuntimeError(f'Local package collision: {package.name}; use distinct package names for different versions')
        player = original(path, side)
        step = player.step
        f = open(Path(args.output)/f'{side}.jsonl', 'w', encoding='utf-8')
        handles.append(f)
        def wrapped(obs):
            actions = step(obs)
            if any(sub.is_dir() and (sub/'adaptive.py').exists() for sub in Path(path).parent.iterdir()):
                from package import validate_action
                for pid, action in actions.items():
                    validate_action(action)
                    targets = ((obs.get(pid) or {}).get('obs') or {}).get('targets') or []
                    if action['launch_select'] and action['target_select'] >= len(targets):
                        raise ValueError(f'{pid}: launch requested without a current radar target')
            snap = next(iter(obs.values()), {})
            raw = (snap.get('obs') or {}).get('raw') or {}
            flight = getattr(player, 'flight', None)
            enemies = raw.get('blue' if side == 'red' else 'red') or {}
            missiles = {n: p for n,p in enemies.items() if isinstance(p,dict) and p.get('entity_type') == 'missile'}
            record = dict(time=raw.get('time'), actions=actions, events=getattr(player,'last_events',[]),
                          step_index=getattr(player,'step_index',None),
                          radar_targets={pid:[t.get('name') for t in ((snap.get('obs') or {}).get('targets') or []) if isinstance(t,dict)] for pid,snap in obs.items()},
                          sorted_targets=getattr(flight,'sort',{}),
                          defense_reference=getattr(flight,'defense_reference',{}),
                          weapon_gates=getattr(flight,'weapon_gates',{}),
                          decisions=getattr(player,'last_decisions',[]), incoming=missiles,
                          phase=getattr(getattr(flight,'phase',None),'value',None),
                          own_missiles={n:p for n,p in (raw.get(side) or {}).items() if isinstance(p,dict) and p.get('entity_type')=='missile'},
                          fires=raw.get('fires'), hits=raw.get('hits'), missed=raw.get('missed'))
            f.write(json.dumps(record, ensure_ascii=True, default=str)+'\n')
            return actions
        player.step = wrapped
        return player
    runner.load_player = traced
    try:
        result = run_match(args.red, args.blue, port=args.port, replay_dir=str(Path(args.output)/'replays'), timeout_s=180)
    finally:
        frame_stream.close()
        for f in handles:
            f.close()
    Path(args.output, 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    analyze(Path(args.output),result.get('replay'))
    return 1 if 'error' in result else 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--agent', default=str(ROOT/'my_agent/player.py'))
    p.add_argument('--opponents', nargs='+', default=['grind','wall'])
    p.add_argument('--repeats', type=int, default=3)
    p.add_argument('--port', type=int, default=19921)
    p.add_argument('--label', default='candidate')
    p.add_argument('--worker', action='store_true')
    p.add_argument('--red'); p.add_argument('--blue'); p.add_argument('--output')
    args = p.parse_args()
    if args.worker:
        return worker(args)
    if args.repeats < 1:
        p.error('repeats must be positive')
    agent = Path(args.agent).resolve()
    opponents = [(o, OPPONENTS[o] if o in OPPONENTS else Path(o).resolve()) for o in args.opponents]
    for entry in [agent, *(path for _,path in opponents)]:
        if not entry.is_file():
            p.error(f'missing player: {entry}')
    out = ROOT/'experiments'/(datetime.now().strftime('%Y%m%d_%H%M%S')+'_'+args.label)
    out.mkdir(parents=True)
    shutil.copytree(agent.parent, out/'agent_source', ignore=shutil.ignore_patterns('__pycache__'))
    manifest = dict(agent=str(agent), sha256=fingerprint(agent.parent), arguments=vars(args),
                    note='Fresh container per match. No guarantee of mission seed reproducibility.',
                    opponents={o:dict(path=str(path),sha256=fingerprint(path.parent)) for o,path in opponents})
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    # Every worker imports the frozen snapshot, even if a teammate edits the source.
    agent = out/'agent_source/player.py'
    records = []
    for opponent, path in opponents:
        for repeat in range(args.repeats):
            for side in ('red','blue'):
                index = len(records)
                folder = out/f'{index:03d}_{path.parent.name}_{side}'
                folder.mkdir()
                name = f'bvr-eval-{os.getpid()}-{index}'
                started = time.monotonic()
                try:
                    start_mission(name,args.port)
                    red,blue = (agent,path) if side == 'red' else (path,agent)
                    with open(folder/'console.log','w',encoding='utf-8') as log:
                        proc = subprocess.run([sys.executable,str(Path(__file__).resolve()),'--worker',
                            '--red',str(red),'--blue',str(blue),'--port',str(args.port),'--output',str(folder)],
                            stdout=log,stderr=subprocess.STDOUT,timeout=210,
                            env={**os.environ,'PYTHONIOENCODING':'utf-8'})
                    resultfile = folder/'result.json'
                    result = json.loads(resultfile.read_text(encoding='utf-8')) if resultfile.exists() else {'error':f'worker exit {proc.returncode}'}
                except Exception as exc:
                    result = {'error':str(exc)}
                finally:
                    try:
                        logs = docker('logs',name)
                        (folder/'mission.log').write_text(logs.stdout+logs.stderr,encoding='utf-8')
                        docker('rm','-f',name)
                    except Exception:
                        pass
                outcome = 'error' if 'error' in result else ('draw' if result['result']=='draw' else 'win' if result['result']==side+'_win' else 'loss')
                row = dict(opponent=opponent,side=side,repeat=repeat,outcome=outcome,wall_seconds=round(time.monotonic()-started,2),**result)
                records.append(row)
                (out/'matches.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
                print(f'{index+1}: {opponent} {side}: {outcome} {result}',flush=True)
    summary = {o:{k:sum(r['opponent']==o and r['outcome']==k for r in records) for k in ('win','draw','loss','error')} for o,_ in opponents}
    (out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    import csv
    with open(out/'matches.csv','w',encoding='utf-8-sig',newline='') as f:
        fields=['opponent','side','repeat','outcome','red_remaining','blue_remaining','sim_time','wall_seconds','replay','error']
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore')
        writer.writeheader();writer.writerows(records)
    subprocess.run([sys.executable,str(ROOT/'scripts/report.py'),str(out)],check=True)
    print(out, summary, flush=True)
    return int(any(r['outcome']=='error' for r in records))


if __name__ == '__main__':
    raise SystemExit(main())
