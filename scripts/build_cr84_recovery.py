"""Separate small CR8.4 ablations, historical parent unchanged."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]

def main():
    for name in ('support45','opening0','follow52'):
        dst=ROOT/'experiments/cr84recovery'/name;pkg='recovery84_'+name+'_core'
        shutil.copytree(ROOT/'releases/SkateGuard_v3_9_1',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        (dst/'learner391_core').rename(dst/pkg)
        p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('learner391_core',pkg),encoding='utf-8')
        filename,old,new={'support45':('enhanced.py','SUPPORT_S = 35','SUPPORT_S = 45'),
            'opening0':('pressure.py',"'opening': 35","'opening': 0"),
            'follow52':('focus.py','FOLLOW=48000','FOLLOW=52000')}[name]
        p=dst/pkg/filename;s=p.read_text(encoding='utf-8');assert s.count(old)==1
        p.write_text(s.replace(old,new),encoding='utf-8')

if __name__=='__main__':main()
