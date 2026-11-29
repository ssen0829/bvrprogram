"""Independent CR8.1/8.4 combinations preserving 8.4 support and opening."""
import shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def main():
    for name,soft in [('nearest8184',False),('balanced8184',True)]:
        dst=ROOT/'experiments/merge8184'/name;pkg=name+'_core'
        shutil.copytree(ROOT/'releases/SkateGuard_v3_9_1',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        (dst/'learner391_core').rename(dst/pkg)
        p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('learner391_core',pkg),encoding='utf-8')
        p=dst/pkg/'focus.py';t=p.read_text(encoding='utf-8').replace('FIRST=58000','FIRST=62000').replace('FOLLOW=48000','FOLLOW=54000')
        old='target=min(eligible or visible,key=lambda t:(self.in_air_on(t.name),self.range_to(pid,t),t.name))'
        new='target=min(eligible or visible,key=lambda t:(self.range_to(pid,t),self.in_air_on(t.name),t.name))'
        if soft:
            new='''pool=eligible or visible
        nearest=min(self.range_to(pid,t) for t in pool)
        # Preserve CR8.1 geometry; use CR8.4 coverage only within a small
        # distance band instead of redirecting toward a much farther target.
        pool=[t for t in pool if self.range_to(pid,t)<=nearest+4000]
        target=min(pool,key=lambda t:(self.in_air_on(t.name),self.range_to(pid,t),t.name))'''
        assert old in t;t=t.replace(old,new);p.write_text(t,encoding='utf-8')
        # Keep 8.4's 35s support, 35s opening, reservations and response model.
        # Only adopt the later revision of a contradicted passive label.
        src=ROOT/'releases/SkateGuard_v3_11_0/tempo311_core/revision.py'
        shutil.copyfile(src,dst/pkg/'revision.py')
        p=dst/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .revision import AdaptiveFlight\n',encoding='utf-8')
        print(dst)


if __name__=='__main__':main()
