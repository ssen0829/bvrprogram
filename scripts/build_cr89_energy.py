"""Constrain long shots using observable launch energy, not ammunition count."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]
def main():
    dst=ROOT/'experiments/cr89/energy';pkg='cr89_energy_core'
    shutil.copytree(ROOT/'releases/SkateGuard_v3_16_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'follow316_core').rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('follow316_core',pkg),encoding='utf-8')
    (dst/pkg/'tactical.py').write_text('''from .revision import AdaptiveFlight as BaseFlight

class AdaptiveFlight(BaseFlight):
    def _candidate_gate(self,pid,track):
        ok,reason=super()._candidate_gate(pid,track)
        if not ok:return ok,reason
        jet=self.jets[pid]
        altitude_fraction=max(0,min(1,(jet.alt-4000)/5000))
        speed_fraction=max(0,min(1,(jet.speed-230)/80))
        limit=(48000+14000*altitude_fraction)*(0.9+0.1*speed_fraction)
        if self.range_to(pid,track)>limit:
            return False,'launch energy: regain altitude/speed or close before firing'
        return True,reason
''',encoding='utf-8')
    p=dst/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .tactical import AdaptiveFlight\n',encoding='utf-8')
if __name__=='__main__':main()
