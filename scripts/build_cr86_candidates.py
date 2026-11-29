"""Bounded pressure/defense candidates; immutable distinct import packages."""
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]

def build(name, threat=60000, ttc=60, hold=10, support=35, opening=35):
    dst=ROOT/'experiments/cr86'/name
    shutil.copytree(ROOT/'releases/SkateGuard_v3_10_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    package=name+'_core'
    (dst/'revision310_core').rename(dst/package)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('revision310_core',package),encoding='utf-8')
    p=dst/package/'settings.py'
    p.write_text("SETTINGS = "+repr(dict(agent=dict(defense=True,defense_hold_s=hold,dynamic_launch=False,
        threat_range_m=threat,threat_ttc_s=ttc,urgent_range_m=threat),wall=dict(dor_m=45000,mrr_m=50000,
        out_min_s=20,out_max_s=55,out_policy='skate',skate_shot_range_m=70000,same_target_interval_s=15)))+'\n',encoding='utf-8')
    p=dst/package/'enhanced.py';p.write_text(p.read_text(encoding='utf-8').replace('SUPPORT_S = 35',f'SUPPORT_S = {support}'),encoding='utf-8')
    p=dst/package/'pressure.py'
    content=p.read_text(encoding='utf-8').replace("'opening': 35",f"'opening': {opening}")
    if isinstance(opening,dict):
        content=content.replace("self.time < POLICY['opening']","self.time < POLICY['opening'].get(self.side,30)")
    p.write_text(content,encoding='utf-8')
    print(dst)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Build into a new, non-existing candidate directory')
    parser.add_argument('--name',required=True)
    parser.add_argument('--recipe',choices=('press52','press46','support18','opening0','balanced'),required=True)
    args=parser.parse_args()
    if not args.name.isidentifier():parser.error('name must be a Python identifier')
    recipes=dict(press52=dict(threat=52000,ttc=45,hold=6),press46=dict(threat=46000,ttc=40,hold=6),
        support18=dict(support=18),opening0=dict(opening=0),balanced=dict(support=18,opening={'red':30,'blue':32}))
    build(args.name,**recipes[args.recipe])
