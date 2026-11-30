"""Confirmed close shot followed by bounded escape, without a global ammo gate."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]


def main():
    dst=ROOT/'experiments/cr88/close_skate';pkg='close_skate_core'
    shutil.copytree(ROOT/'releases/SkateGuard_v3_15_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'merge315_core').rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('merge315_core',pkg),encoding='utf-8')
    (dst/pkg/'skate.py').write_text('''from .revision import AdaptiveFlight as BaseFlight
from .flight import Choice
from .geo import ManeuverType as M, ManeuverDirection as D


class AdaptiveFlight(BaseFlight):
    def reset(self):
        super().reset()
        self.close_shots={}

    def record_shot(self,pid,target):
        track=self.tracks.get(target)
        if track and self.visible(pid,target) and self.range_to(pid,track)<=46000:
            self.close_shots[pid]=(target,self.time)
        super().record_shot(pid,target)

    def plan_independent(self,pid):
        saved=self.close_shots.get(pid)
        if saved:
            target,requested=saved
            confirmed=any(m.shooter==pid and m.target==target and m.launch_time>=requested-1
                          for m in self.missiles.values())
            if self.time-requested>=25 or target in self.kills:
                self.close_shots.pop(pid,None)
            elif confirmed:
                self.sort[pid]=target
                return Choice(M.EXTEND,D.AUTO,target,reason='confirmed close shot: bounded 25s skate')
        return super().plan_independent(pid)
''',encoding='utf-8')
    p=dst/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .skate import AdaptiveFlight\n',encoding='utf-8')


if __name__=='__main__':main()
