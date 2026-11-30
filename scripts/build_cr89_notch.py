"""Far-threat lateral defense followed by committed terminal escape."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]

def main():
    dst=ROOT/'experiments/cr89/notch';pkg='cr89_notch_core'
    shutil.copytree(ROOT/'releases/SkateGuard_v3_16_0',dst,
                    ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'follow316_core').rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('follow316_core',pkg),encoding='utf-8')
    (dst/pkg/'tactical.py').write_text('''from .revision import AdaptiveFlight as BaseFlight
from .flight import Choice,WallFlight
from .geo import ManeuverType as M

class AdaptiveFlight(BaseFlight):
    def reset(self):
        super().reset()
        self.terminal_escape=set()

    def update(self,obs,step_index):
        super().update(obs,step_index)
        self.terminal_escape.intersection_update(self.defending)

    def commit(self,pid,choice,node):
        threats=[t for t in self.threats.get(pid,[]) if t['closure_mps']>0]
        if pid in self.defending and threats:
            if any(t['range_m']<=35000 or (t['ttc_s'] is not None and t['ttc_s']<=35) for t in threats):
                self.terminal_escape.add(pid)
            reference=self.defense_reference.get(pid)
            if pid not in self.terminal_escape and reference and self.visible(pid,reference):
                choice=Choice(M.BEAM_DEFEND,self.outward(pid),reference,
                              reason='far missile: lateral defense before committed escape')
                return WallFlight.commit(self,pid,choice,node)
        return super().commit(pid,choice,node)
''',encoding='utf-8')
    p=dst/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .tactical import AdaptiveFlight\n',encoding='utf-8')

if __name__=='__main__':main()
