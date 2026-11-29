"""CR8.1 mechanics plus last-round discipline and passive-response revision."""
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    dst=ROOT/'experiments/cr81branch/learning81';pkg=dst/'learning81_core'
    shutil.copytree(ROOT/'experiments/cr81branch/economy81',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'economy81_core').rename(pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('economy81_core','learning81_core'),encoding='utf-8')
    prior=ROOT/'releases/SkateGuard_v3_11_0/tempo311_core'
    (pkg/'learned.py').write_text((prior/'learned.py').read_text(encoding='utf-8').replace('from .pressure import','from .guard import'),encoding='utf-8')
    shutil.copyfile(prior/'revision.py',pkg/'revision.py')
    p=pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .learned import AdaptiveFlight\nfrom .revision import AdaptiveFlight\n',encoding='utf-8')


if __name__=='__main__':main()
