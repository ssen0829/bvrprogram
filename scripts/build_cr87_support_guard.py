"""Keep bounded radar support only before the immediate escape threshold."""
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]


def main():
    dest=ROOT/'experiments/cr87review/supportguard87';pkg='supportguard87_core'
    shutil.copytree(ROOT/'releases/SkateGuard_v3_15_0',dest,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dest/'merge315_core').rename(dest/pkg)
    p=dest/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('merge315_core',pkg),encoding='utf-8')
    (dest/pkg/'supportguard.py').write_text('''"""Experimental bounded support; terminal escape remains mandatory."""
from .revision import AdaptiveFlight as BaseFlight
from .flight import Choice, WallFlight
from .geo import ManeuverType as M


class AdaptiveFlight(BaseFlight):
    def reset(self):
        super().reset()
        self.escape_committed=set()

    def update(self,obs,step_index):
        super().update(obs,step_index)
        self.escape_committed.intersection_update(self.defending)

    def can_support_before_escape(self,pid):
        if pid not in self.defending or pid in self.escape_committed:return False
        threats=self.threats.get(pid,[])
        if not threats:return False
        for threat in threats:
            if threat['closure_mps']>0 and (threat['range_m']<=45000 or
                threat['ttc_s'] is None or threat['ttc_s']<=45):return False
        reference=self.defense_reference.get(pid)
        return bool(reference and self.visible(pid,reference) and any(
            m.alive and m.shooter==pid and m.target==reference and not m.pitbull
            and 0<=self.time-m.launch_time<35 for m in self.missiles.values()))

    def commit(self,pid,choice,node):
        if self.can_support_before_escape(pid):
            reference=self.defense_reference[pid]
            self.sort[pid]=reference
            return WallFlight.commit(self,pid,Choice(M.CRANK_SUPPORT,self.outward(pid),reference,
                reason='bounded support: incoming outside 45km/45s'),node)
        if pid in self.defending:self.escape_committed.add(pid)
        return super().commit(pid,choice,node)
''',encoding='utf-8')
    p=dest/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .supportguard import AdaptiveFlight\n',encoding='utf-8')


if __name__=='__main__':main()
