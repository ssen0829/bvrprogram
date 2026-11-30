"""Bound coverage preference by geometric cost instead of absolute priority."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]
def main():
    for name,penalty in [('weighted8',8000),('weighted16',16000)]:
        dst=ROOT/'experiments/cr84recovery'/name;pkg='recovery84_'+name+'_core'
        shutil.copytree(ROOT/'releases/SkateGuard_v3_9_1',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        (dst/'learner391_core').rename(dst/pkg)
        p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('learner391_core',pkg),encoding='utf-8')
        p=dst/pkg/'focus.py';s=p.read_text(encoding='utf-8')
        old='key=lambda t:(self.in_air_on(t.name),self.range_to(pid,t),t.name)'
        assert s.count(old)==1
        s=s.replace(old,f'key=lambda t:(self.range_to(pid,t)+{penalty}*self.in_air_on(t.name),self.in_air_on(t.name),t.name)')
        p.write_text(s,encoding='utf-8')

if __name__=='__main__':main()
