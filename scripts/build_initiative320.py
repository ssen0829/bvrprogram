"""Small isolated initiative/assignment ablations of released 3.19."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]


def main():
    for name in ('first62','nearest','first62nearest'):
        dst=ROOT/'experiments/initiative320'/name;pkg='initiative320_'+name+'_core'
        shutil.copytree(ROOT/'releases/SkateGuard_v3_19_0',dst,
                        ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        (dst/'profile319_core').rename(dst/pkg)
        p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('profile319_core',pkg),encoding='utf-8')
        p=dst/pkg/'focus.py';s=p.read_text(encoding='utf-8')
        if 'first62'in name:
            assert s.count('FIRST=58000')==1;s=s.replace('FIRST=58000','FIRST=62000')
        if 'nearest'in name:
            old='key=lambda t:(self.in_air_on(t.name),self.range_to(pid,t),t.name)'
            assert s.count(old)==1;s=s.replace(old,'key=lambda t:(self.range_to(pid,t),self.in_air_on(t.name),t.name)')
        p.write_text(s,encoding='utf-8')


if __name__=='__main__':main()
