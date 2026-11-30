"""Test longer confirmed support and an explicit no-classification ablation."""
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]


def main():
    for name,learning in [('sustain48',True),('steady48',False)]:
        dst=ROOT/'experiments/cr88'/name;pkg=name+'_core'
        shutil.copytree(ROOT/'releases/SkateGuard_v3_15_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        (dst/'merge315_core').rename(dst/pkg)
        p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('merge315_core',pkg),encoding='utf-8')
        p=dst/pkg/'enhanced.py';p.write_text(p.read_text(encoding='utf-8').replace('SUPPORT_S = 35','SUPPORT_S = 48'),encoding='utf-8')
        if not learning:
            p=dst/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .pressure import AdaptiveFlight\n',encoding='utf-8')
        (dst/'EXPERIMENT.md').write_text(f'CR8.7 baseline, support48; passive response classification enabled={learning}. Own radar and nonterminal support required. Defensive escape unchanged. Unpublished experiment.\n',encoding='utf-8')


if __name__=='__main__':main()
