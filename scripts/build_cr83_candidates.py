"""Isolated CR8.2 hypotheses; no platform writes, no opponent truth access."""
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]
EXTENSION='''from .focus import AdaptiveFlight as BaseFlight
from .flight import Choice
from .geo import ManeuverType as M, ManeuverDirection as D

POLICY = POLICY_VALUE


class AdaptiveFlight(BaseFlight):
    def reset(self):
        super().reset()
        self.launch_reservations = {}

    def update(self, obs, step_index):
        super().update(obs, step_index)
        self._settle_reservations()

    def _settle_reservations(self):
        for pid, (target, requested) in list(self.launch_reservations.items()):
            confirmed = any(m.shooter == pid and m.target == target and m.launch_time >= requested-1
                            for m in self.missiles.values())
            if confirmed or self.time-requested >= self.cfg.launch_settle_s:
                self.launch_reservations.pop(pid, None)

    def record_shot(self, pid, target):
        super().record_shot(pid, target)
        if POLICY['reservations']:
            self.launch_reservations[pid] = (target, self.time)

    def in_air_on(self, target):
        actual = super().in_air_on(target)
        pending = sum(t == target for t, when in self.launch_reservations.values())
        return actual + pending

    def weapons_blocked(self, pid):
        if pid not in self.defending:
            return False
        if not POLICY['shootback']:
            return True
        # Launching must preserve the escape reference written by commit().
        reference = self.defense_reference.get(pid)
        if not reference or self.sort.get(pid) != reference or not self.visible(pid, reference):
            return True
        track = self.sorted_track(pid)
        if track is None or self.range_to(pid, track) > 46000:
            return True
        # Do not attempt opportunistic shots during the terminal missile threat.
        return any(t['closure_mps'] > 0 and (t['range_m'] < 20000 or
            (t['ttc_s'] is not None and t['ttc_s'] < 20)) for t in self.threats.get(pid, []))

    def plan_independent(self, pid):
        if POLICY['shootback'] and pid in self.defending:
            reference = self.defense_reference.get(pid)
            if self.visible(pid, reference):
                self.sort[pid] = reference
        if POLICY['opening'] and self.time < POLICY['opening'] and pid not in self.defending:
            visible = [t for t in self.known_tracks() if self.visible(pid,t.name)]
            if visible and not self.launched.get(pid,0):
                target = min(visible,key=lambda t:self.range_to(pid,t))
                self.sort[pid] = target.name
                return Choice(M.OFFSET_APPROACH,self.outward(pid),target.name,
                              reason='opening: outward offset before commit')
        return super().plan_independent(pid)
'''


def build(name, *, reservations=True, shootback=False, opening=0, opening_ship=None):
    dst=ROOT/'experiments/cr83'/name
    if dst.exists(): raise FileExistsError(dst)
    shutil.copytree(ROOT/'releases/SkateGuard_v3_7_0',dst,
                    ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    package=name+'_core'
    (dst/'coverage37_core').rename(dst/package)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('coverage37_core',package),encoding='utf-8')
    extension=EXTENSION.replace('POLICY_VALUE',repr(dict(
        reservations=reservations,shootback=shootback,opening=opening)))
    if opening_ship is not None:
        extension=extension.replace("if POLICY['opening'] and self.time < POLICY['opening'] and pid not in self.defending:",
            f"if POLICY['opening'] and pid.endswith('_{int(opening_ship)}') and self.time < POLICY['opening'] and pid not in self.defending:")
    (dst/package/'pressure.py').write_text(extension,encoding='utf-8')
    p=dst/package/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .pressure import AdaptiveFlight\n',encoding='utf-8')
    print(dst)
    return dst


if __name__=='__main__':
    build('reserve83')
    build('reply83',shootback=True)
    build('offset83',opening=35)
    build('high83',shootback=True,opening=35,opening_ship=2)
