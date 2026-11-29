"""Test mirrored opening separation, motivated by observed platform opening orbits."""
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]
TEMPLATE='''from .economy import AdaptiveFlight as BaseFlight
from .flight import Choice
from .geo import ManeuverType as M


class AdaptiveFlight(BaseFlight):
    def plan_independent(self,pid):
        distance=min((self.range_to(pid,t) for t in self.known_tracks()),default=float('inf'))
        if self.time <= OPENING_S and distance > 90000 and not self.threats.get(pid):
            return Choice(M.ZONE_RESET,self.outward(pid),reason='opening: separate before radar commit')
        return super().plan_independent(pid)
'''


def build(name,seconds):
    dst=ROOT/'experiments/cr710'/name
    if dst.exists():raise FileExistsError(dst)
    shutil.copytree(ROOT/'releases/SkateGuard_v3_5_0',dst,
                    ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    package=name+'_core';(dst/'economy35_core').rename(dst/package)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('economy35_core',package),encoding='utf-8')
    core=dst/package
    (core/'opening.py').write_text('OPENING_S = '+str(seconds)+'\n'+TEMPLATE,encoding='utf-8')
    p=core/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .opening import AdaptiveFlight\n',encoding='utf-8')
    print(dst)


if __name__=='__main__':
    build('split20',20)
    build('split40',40)
