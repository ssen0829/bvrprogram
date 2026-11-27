"""One-parameter-at-a-time sweep. Each candidate is a self-contained source copy."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--section',choices=['agent','wall'],required=True)
    p.add_argument('--parameter',required=True)
    p.add_argument('--values',nargs='+',type=float,required=True)
    p.add_argument('--opponents',nargs='+',default=['grind','wall'])
    p.add_argument('--repeats',type=int,default=1)
    p.add_argument('--port',type=int,default=19921)
    a=p.parse_args()
    root=ROOT/'experiments'/('sweep_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
    for index,value in enumerate(a.values):
        candidate=root/f'candidate_{index}'
        shutil.copytree(ROOT/'my_agent',candidate,ignore=shutil.ignore_patterns('__pycache__'))
        settings=json.loads((candidate/'settings.json').read_text(encoding='utf-8'))
        settings.setdefault(a.section,{})[a.parameter]=value
        (candidate/'settings.json').write_text(json.dumps(settings,indent=2),encoding='utf-8')
        from package import validate
        validate(candidate)
        subprocess.run([sys.executable,str(ROOT/'scripts/evaluate.py'),'--agent',str(candidate/'player.py'),
                        '--opponents',*a.opponents,'--repeats',str(a.repeats),'--port',str(a.port),
                        '--label',f'sweep_{a.parameter}_{value}'],check=True)


if __name__=='__main__':main()
