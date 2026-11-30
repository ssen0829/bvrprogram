"""Small, separate ablations directly on the immutable platform CR8.1 source."""
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]

def main():
    for name in ('follow58','interval35','support25'):
        dst=ROOT/'experiments/cr81refine'/name
        pkg='refine81_'+name+'_core'
        shutil.copytree(ROOT/'releases/SkateGuard_v3_6_0',dst,
            ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        (dst/'focus36_core').rename(dst/pkg)
        p=dst/'player.py'
        p.write_text(p.read_text(encoding='utf-8').replace('focus36_core',pkg),encoding='utf-8')
        p=dst/pkg/('enhanced.py' if name=='support25' else 'focus.py')
        old,new={'follow58':('FOLLOW=54000','FOLLOW=58000'),
                 'interval35':("self.last_shot.get((pid,track.name),-math.inf)<45",
                               "self.last_shot.get((pid,track.name),-math.inf)<35"),
                 'support25':('SUPPORT_S = 35','SUPPORT_S = 25')}[name]
        s=p.read_text(encoding='utf-8');assert s.count(old)==1
        p.write_text(s.replace(old,new),encoding='utf-8')
        (dst/'EXPERIMENT.md').write_text(f'Unpublished CR8.1 ablation: {name}. Only one tactical constant changes. Historical source preserved.\n',encoding='utf-8')

if __name__=='__main__':main()
