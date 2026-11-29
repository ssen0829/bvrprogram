"""Validate both sides on a small contract fixture and export a minimal ZIP."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import subprocess
import tempfile
import zipfile
from dist_artifacts import archive_path, record_rebuilt_archive

ROOT = Path(__file__).resolve().parents[1]


def validate(folder):
    sys.path.insert(0,str(folder))
    spec = importlib.util.spec_from_file_location('_submission_check', folder/'player.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for side in ('red','blue'):
        p = module.Player()
        names = [f'{side}_1',f'{side}_2']
        p.reset(side=side,platforms=names)
        obs = {n:{'agent_flag':side,'agent_done':False,'obs':{'self':{'missiles_left':4},'targets':[]}} for n in names}
        actions = p.step(obs)
        if set(actions) != set(names):
            raise ValueError('missing live jet actions')
        for action in actions.values():
            validate_action(action)
        p.close()


def validate_action(action):
    limits = {'maneuver':9,'direction':2,'target_select':10,'launch_select':1}
    if set(action) != set(limits):
        raise ValueError(f'action fields: {action}')
    for key, maximum in limits.items():
        if type(action[key]) is not int or not 0 <= action[key] <= maximum:
            raise ValueError(f'invalid action: {action}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--agent', default=str(ROOT/'my_agent'))
    parser.add_argument('--validate-only', action='store_true')
    args = parser.parse_args()
    folder = Path(args.agent).resolve()
    if args.validate_only:
        validate(folder)
        return
    # Compile without leaving bytecode, reject imports unavailable in the sandbox.
    import ast
    for source in folder.rglob('*.py'):
        content = source.read_text(encoding='utf-8')
        tree = ast.parse(content,filename=str(source))
        for node in ast.walk(tree):
            roots = [a.name.split('.')[0] for a in node.names] if isinstance(node,ast.Import) else ([node.module.split('.')[0]] if isinstance(node,ast.ImportFrom) and node.level==0 and node.module else [])
            for root in roots:
                if root not in sys.stdlib_module_names and root != 'numpy' and not (folder/root/'__init__.py').is_file():
                    raise ValueError(f'unsupported external import {root} in {source}')
    validate(folder)
    output = archive_path(f'{folder.name}.zip')
    output.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(folder.rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix in ('.py','.md','.json'):
                z.write(p,Path(folder.name)/p.relative_to(folder))
    if output.stat().st_size > 50*1024*1024:
        raise ValueError('submission exceeds 50MB')
    with tempfile.TemporaryDirectory(prefix='bvr-package-',dir=ROOT/'dist') as tmp:
        with zipfile.ZipFile(output) as z:
            z.extractall(tmp)
        subprocess.run([sys.executable,str(Path(__file__).resolve()),'--agent',str(Path(tmp)/folder.name),'--validate-only'],check=True)
    record_rebuilt_archive(output)
    print(json.dumps(dict(path=str(output),bytes=output.stat().st_size,sha256=hashlib.sha256(output.read_bytes()).hexdigest()),indent=2))


if __name__ == '__main__':
    main()
