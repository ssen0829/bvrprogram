"""Own-radar nearest-opportunity controller with bounded close-range follow-ups."""
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]
EXTENSION='''import math
from .enhanced import AdaptiveFlight as RecoveryFlight
from .adaptive import AdaptiveFlight as WeaponFlight


class AdaptiveFlight(RecoveryFlight):
    def _candidate_gate(self,pid,track):
        old=self.sort.get(pid);self.sort[pid]=track.name
        try:
            ok,reason=WeaponFlight.shot_window(self,pid)
        finally:
            if old is None:self.sort.pop(pid,None)
            else:self.sort[pid]=old
        if not ok:return ok,reason
        distance=self.range_to(pid,track);aspect=self.aspect(track,pid)
        limit=30000 if self.is_cold(track,pid) else (
            (FIRST if not self.launched.get(pid,0) else FOLLOW)
            if aspect is not None and aspect<=60 else 46000)
        if distance>limit:return False,'focus: close to aspect envelope'
        # 45 s is the inherited tactical interval, not an interface cooldown.
        # Keep it for distant suppression; shorter follow-ups only inside 45 km.
        if distance>45000 and self.time-self.last_shot.get((pid,track.name),-math.inf)<45:
            return False,'focus: reserve distant follow-up'
        return True,'focus: current radar firing opportunity'

    def _choose_attack_target(self,pid):
        if pid in self.defending:return
        support=self._support_target(pid)
        if support:
            self.sort[pid]=support;return
        if self.time-self._mem(pid).shot_time<self.cfg.launch_settle_s:
            previous=self._mem(pid).choice
            if previous and previous.target:self.sort[pid]=previous.target
            return
        visible=[t for t in self.known_tracks() if self.visible(pid,t.name)]
        if not visible:return
        eligible=[t for t in visible if self._candidate_gate(pid,t)[0]]
        target=min(eligible or visible,key=lambda t:(self.range_to(pid,t),self.in_air_on(t.name),t.name))
        if self.sort.get(pid)!=target.name:
            self._event('focus_target',jet=pid,previous=self.sort.get(pid),target=target.name)
        self.sort[pid]=target.name
'''


def build(name,first,follow,destination=None):
    dst=destination or ROOT/'experiments/cr710'/name
    if dst.exists():raise FileExistsError(dst)
    shutil.copytree(ROOT/'releases/SkateGuard_v3_4_0',dst,
                    ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    package=name+'_core';(dst/'split66_core').rename(dst/package)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('split66_core',package),encoding='utf-8')
    core=dst/package
    (core/'focus.py').write_text(f'FIRST={first}\nFOLLOW={follow}\n'+EXTENSION,encoding='utf-8')
    p=core/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .focus import AdaptiveFlight\n',encoding='utf-8')
    p=core/'settings.py';namespace={};exec(p.read_text(encoding='utf-8'),namespace)
    settings=namespace['SETTINGS'];settings['wall']['same_target_interval_s']=15
    p.write_text('SETTINGS = '+repr(settings)+'\n',encoding='utf-8')
    print(dst)


if __name__=='__main__':
    build('focus58',58000,52000)
    build('focus62',62000,54000)
