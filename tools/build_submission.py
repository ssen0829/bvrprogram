"""Build the frozen CR8.7 Player using only the Python standard library."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parents[1]


def validate_action(action):
    limits={'maneuver':9,'direction':2,'target_select':10,'launch_select':1}
    if set(action)!=set(limits):raise ValueError('Unexpected action fields')
    for key,maximum in limits.items():
        if type(action[key])is not int or not 0<=action[key]<=maximum:
            raise ValueError('Invalid action: '+str(action))


def validate(folder):
    sys.path.insert(0,str(folder))
    spec=importlib.util.spec_from_file_location('submission',folder/'player.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    for side in ('red','blue'):
        player=module.Player();names=[side+'_1',side+'_2']
        player.reset(side=side,platforms=names)
        obs={n:{'agent_flag':side,'agent_done':False,'obs':{}}for n in names}
        actions=player.step(obs)
        if set(actions)!=set(names):raise ValueError('Missing actions')
        for action in actions.values():validate_action(action)
        player.close()


def verify_source():
    identity=json.loads((ROOT/'data/identity.json').read_text(encoding='utf-8'))
    actual={p.relative_to(ROOT/'agent').as_posix():hashlib.sha256(p.read_bytes()).hexdigest()for p in (ROOT/'agent').rglob('*.py')}
    if actual!=identity['source_python_sha256']:raise ValueError('Frozen CR8.7 source changed')


def main():
    if len(sys.argv)>1 and sys.argv[1]=='--validate':
        validate(Path(sys.argv[2]));return
    verify_source();validate(ROOT/'agent')
    output=ROOT/'dist/CR8.7.zip';output.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED)as z:
        for p in sorted((ROOT/'agent').rglob('*')):
            if p.is_file()and '__pycache__'not in p.parts and p.suffix in ('.py','.md'):
                z.write(p,'CR8.7/'+p.relative_to(ROOT/'agent').as_posix())
    with tempfile.TemporaryDirectory()as tmp:
        with zipfile.ZipFile(output)as z:
            if z.testzip()is not None:raise ValueError('Corrupt ZIP')
            z.extractall(tmp)
        subprocess.run([sys.executable,__file__,'--validate',str(Path(tmp)/'CR8.7')],check=True)
    digest=hashlib.sha256(output.read_bytes()).hexdigest()
    output.with_suffix('.zip.sha256').write_text(digest+'  '+output.name+'\n',encoding='utf-8')
    print(json.dumps(dict(path=str(output),bytes=output.stat().st_size,sha256=digest),indent=2))


if __name__=='__main__':main()
