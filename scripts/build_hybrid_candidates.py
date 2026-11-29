"""Ablate actual CR8.1 fire/target policies with CR8.4/8.5 protections."""
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def build(name,first=58000,follow=48000,nearest=False,support=18,opening=None):
    dst=ROOT/'experiments/hybrid87'/name
    shutil.copytree(ROOT/'releases/SkateGuard_v3_11_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    package=name+'_core';(dst/'tempo311_core').rename(dst/package)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('tempo311_core',package),encoding='utf-8')
    p=dst/package/'focus.py';text=p.read_text(encoding='utf-8').replace('FIRST=58000',f'FIRST={first}').replace('FOLLOW=48000',f'FOLLOW={follow}')
    if nearest:text=text.replace('(self.in_air_on(t.name),self.range_to(pid,t),t.name)','(self.range_to(pid,t),self.in_air_on(t.name),t.name)')
    p.write_text(text,encoding='utf-8')
    p=dst/package/'enhanced.py';p.write_text(p.read_text(encoding='utf-8').replace('SUPPORT_S = 18',f'SUPPORT_S = {support}'),encoding='utf-8')
    if opening is not None:
        p=dst/package/'pressure.py';p.write_text(p.read_text(encoding='utf-8').replace("{'red': 30, 'blue': 32}",repr(opening)),encoding='utf-8')
    print(dst)


if __name__=='__main__':
    build('nearest58',nearest=True)
    build('nearest62',first=62000,follow=54000,nearest=True)
    build('nearest62support',first=62000,follow=54000,nearest=True,support=35)
    build('coverage62',first=62000,follow=54000)
