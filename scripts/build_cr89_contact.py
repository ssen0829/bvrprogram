"""Make opening geometry relative to radar contact rather than mission time."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]

def main():
    dst=ROOT/'experiments/cr89/contact';pkg='cr89_contact_core'
    shutil.copytree(ROOT/'releases/SkateGuard_v3_16_0',dst,
                    ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'follow316_core').rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('follow316_core',pkg),encoding='utf-8')
    (dst/pkg/'tactical.py').write_text('''from .revision import AdaptiveFlight as BaseFlight
from .flight import Choice
from .geo import ManeuverType as M

class AdaptiveFlight(BaseFlight):
    def reset(self):
        super().reset()
        self.first_contact={}

    def update(self,obs,step_index):
        super().update(obs,step_index)
        for pid in self.jets:
            if any(self.visible(pid,t.name) for t in self.known_tracks()):
                self.first_contact.setdefault(pid,self.time)

    def plan_independent(self,pid):
        contact=self.first_contact.get(pid)
        if (contact is not None and self.time-contact<50 and pid.endswith('_2')
                and pid not in self.defending and not self.launched.get(pid,0)
                and self.missiles_left(pid)>0):
            tracks=[t for t in self.known_tracks() if self.visible(pid,t.name)]
            if tracks:
                track=min(tracks,key=lambda t:self.range_to(pid,t))
                self.sort[pid]=track.name
                return Choice(M.OFFSET_APPROACH,self.outward(pid),track.name,
                              reason='first radar contact: develop wingman lateral separation')
        return super().plan_independent(pid)
''',encoding='utf-8')
    p=dst/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .tactical import AdaptiveFlight\n',encoding='utf-8')

if __name__=='__main__':main()
