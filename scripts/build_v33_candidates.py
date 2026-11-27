"""Create isolated recovery/target-selection ablations from CR7.6 (3.2)."""
import argparse
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
EXTENSION = '''"""Per-aircraft recovery and opportunity targeting, using own radar only."""
import math
from .adaptive import AdaptiveFlight as BaseFlight, incoming
from .flight import Choice, WallFlight
from .geo import ManeuverType as M, ManeuverDirection as D

QUALITY = __QUALITY__
SUPPORT_S = __SUPPORT__


class AdaptiveFlight(BaseFlight):
    def reset(self):
        super().reset()
        self.last_radar_reference = {}
        self.weapon_gates = {}

    def update(self, obs, step_index):
        if not isinstance(obs, dict):
            return
        if self.step_index == step_index and self.time == float(obs.get('time') or 0):
            return
        super().update(obs, step_index)
        self.weapon_gates = {}
        for pid in self.jets:
            visible = [t for t in self.known_tracks() if self.visible(pid,t.name)]
            if visible:
                shooter = self.defending.get(pid,(None,{}))[1].get('shooter')
                track = next((t for t in visible if t.name == shooter),None)
                track = track or next((t for t in visible if t.name == self.sort.get(pid)),None)
                track = track or min(visible,key=lambda t:self.range_to(pid,t))
                self.last_radar_reference[pid] = track.name
            if pid in self.defending and not self.defense_reference.get(pid):
                target = self.last_radar_reference.get(pid)
                if target:
                    self.defense_reference[pid] = target
                    self._event('defense_reference_acquired',jet=pid,target=target)

    def _support_target(self,pid):
        flying = [m for m in self.missiles.values() if m.alive and m.shooter == pid
                  and not m.pitbull and self.time-m.launch_time < SUPPORT_S]
        # Prefer the most recent missile that can actually receive radar support.
        return next((m.target for m in sorted(flying,key=lambda m:-m.launch_time)
                     if self.visible(pid,m.target) and m.target not in self.kills),None)

    def _candidate_gate(self,pid,track):
        old = self.sort.get(pid)
        self.sort[pid] = track.name
        try:
            ok,reason = super().shot_window(pid)
            if ok and QUALITY and self.launched.get(pid,0) > 0:
                aspect = self.aspect(track,pid)
                limit = 30000 if self.is_cold(track,pid) else (54000 if aspect is not None and aspect <= 60 else 48000)
                if self.range_to(pid,track) > limit:
                    return False,'reserve follow-up for effective envelope'
            return ok,reason
        finally:
            if old is None:self.sort.pop(pid,None)
            else:self.sort[pid] = old

    def _choose_attack_target(self,pid):
        if pid in self.defending:
            return
        support = self._support_target(pid)
        if support:
            self.sort[pid] = support
            return
        # Do not switch while an unconfirmed launch is being settled.
        if self.time-self._mem(pid).shot_time < self.cfg.launch_settle_s:
            return
        visible = [t for t in self.known_tracks() if self.visible(pid,t.name)]
        if not visible:
            return
        current = self.sorted_track(pid)
        if current and self.visible(pid,current.name) and self._candidate_gate(pid,current)[0]:
            return
        eligible = [t for t in visible if self._candidate_gate(pid,t)[0]]
        if eligible:
            target = min(eligible,key=lambda t:(self.in_air_on(t.name),self.range_to(pid,t),t.name))
        elif current is None or not self.visible(pid,current.name):
            target = min(visible,key=lambda t:(self.range_to(pid,t),t.name))
        else:
            return
        if target.name != self.sort.get(pid):
            old = self.sort.get(pid)
            self.sort[pid] = target.name
            self._event('opportunity_target',jet=pid,previous=old,target=target.name)

    def plan_independent(self,pid):
        self._choose_attack_target(pid)
        track = self.sorted_track(pid)
        if track is None or not self.visible(pid,track.name):
            return self.plan_lost(pid)
        support = self._support_target(pid)
        if support:
            return Choice(M.CRANK_SUPPORT,self.outward(pid),support,
                          reason='support own missile on its actual radar target')
        if self.missiles_left(pid) <= 0:
            return Choice(M.EXTEND,D.AUTO,track.name,reason='winchester: survive rather than close without weapons')
        return Choice(M.FAST_APPROACH,D.AUTO,track.name,reason='recovered: close to firing opportunity')

    def shot_window(self,pid):
        track = self.sorted_track(pid)
        result = self._candidate_gate(pid,track) if track else (False,'no sorted radar target')
        self.weapon_gates[pid] = dict(time=self.time,target=track.name if track else None,
            allowed=result[0],reason=result[1],defending=pid in self.defending,
            range_m=self.range_to(pid,track) if track else None)
        return result
'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-root', default='experiments/candidates')
    args = parser.parse_args()
    for name, quality, support in [('recover33',False,35),('quality33',True,35),('tempo33',True,20),
                                  ('balanced33',True,35),('cooperate33',True,35)]:
        dst = ROOT / args.output_root / name
        if dst.exists():
            raise FileExistsError(dst)
        shutil.copytree(ROOT / 'releases/SkateGuard_v3_2_0',dst,
                        ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        package = name+'_core'
        (dst/'selective62_core').rename(dst/package)
        p=dst/'player.py'
        p.write_text(p.read_text(encoding='utf-8').replace('selective62_core',package),encoding='utf-8')
        p=dst/package/'__init__.py'
        p.write_text(p.read_text(encoding='utf-8')+'\nfrom .enhanced import AdaptiveFlight\n',encoding='utf-8')
        extension=EXTENSION.replace('__QUALITY__',str(quality)).replace('__SUPPORT__',str(support))
        if name=='balanced33':
            extension=extension.replace('else (54000 if aspect is not None and aspect <= 60 else 48000)',
                                        'else (58000 if aspect is not None and aspect <= 60 else 52000)')
        if name=='cooperate33':
            old="        eligible = [t for t in visible if self._candidate_gate(pid,t)[0]]"
            extension=extension.replace(old,old+'''
        # Keep initial two-aircraft coverage when the mate can still engage.
        mate = self.mate(pid)
        if self.launched.get(pid,0) == 0 and mate and mate not in self.defending and self.missiles_left(mate) > 0:
            eligible = [t for t in eligible if t.name != self.sort.get(mate) or self.range_to(pid,t) < 40000]''')
        (dst/package/'enhanced.py').write_text(extension,encoding='utf-8')
        if name=='tempo33':
            p=dst/package/'settings.py'
            p.write_text(p.read_text(encoding='utf-8').replace("'threat_range_m': 60000","'threat_range_m': 45000").replace("'urgent_range_m': 60000","'urgent_range_m': 45000").replace("'threat_ttc_s': 60","'threat_ttc_s': 40"),encoding='utf-8')
        print(dst)


if __name__ == '__main__':
    main()
