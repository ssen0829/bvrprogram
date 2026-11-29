"""Isolated anti-starvation and pre-launch escape hypotheses; CR7.8 foundation."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'releases/SkateGuard_v3_4_0'

TACTICS = '''"""Own-radar opportunity recovery with per-jet preventive escape hysteresis."""
from .enhanced import AdaptiveFlight as RecoveryFlight
from .flight import Choice, WallFlight
from .geo import ManeuverType as M, ManeuverDirection as D
from .policy import POLICY


class AdaptiveFlight(RecoveryFlight):
    def reset(self):
        super().reset()
        self.opportunity_wait = {}
        self.preventive_out = {}
        self.terminal_escape = set()

    def update(self, obs, step_index):
        if not isinstance(obs, dict):
            return
        if self.step_index == step_index and self.time == float(obs.get('time') or 0):
            return
        super().update(obs, step_index)
        self.terminal_escape.intersection_update(self.defending)
        if POLICY.get('beam_until'):
            for pid in self.defending:
                if any(t['closure_mps']>0 and (t['range_m']<=POLICY['beam_until']
                       or (t['ttc_s'] is not None and t['ttc_s']<=18))
                       for t in self.threats.get(pid,[])):
                    self.terminal_escape.add(pid)
        for pid in list(self.preventive_out):
            name, started = self.preventive_out[pid]
            track = self.tracks.get(name)
            safe = (track is None or name in self.kills or
                    (self.time-started >= 15 and self.range_to(pid, track) >= POLICY['reset'])) if pid in self.jets else True
            if safe:
                self.preventive_out.pop(pid, None)
                self._event('preventive_out_exit', jet=pid, target=name)

    def _mate_covers(self, mate, track):
        if not mate or track.name != self.sort.get(mate):
            return False
        pending = self.time-self._mem(mate).shot_time < self.cfg.launch_settle_s
        flying = self.in_air_on(track.name) > 0
        ready = mate not in self.defending and self._candidate_gate(mate, track)[0]
        return pending or flying or ready

    def _choose_attack_target(self, pid):
        if pid in self.defending or pid in self.preventive_out:
            self.opportunity_wait.pop(pid, None)
            return
        support = self._support_target(pid)
        if support:
            self.sort[pid] = support
            self.opportunity_wait.pop(pid, None)
            return
        if self.time-self._mem(pid).shot_time < self.cfg.launch_settle_s:
            return
        visible = [t for t in self.known_tracks() if self.visible(pid,t.name)]
        if not visible:
            return
        current = self.sorted_track(pid)
        if current and self.visible(pid,current.name) and self._candidate_gate(pid,current)[0]:
            self.opportunity_wait.pop(pid, None)
            return
        eligible = [t for t in visible if self._candidate_gate(pid,t)[0]]
        # Count only an actual blocked firing opportunity, not minutes of
        # radar contact outside every launch envelope during the opening.
        if not eligible:
            self.opportunity_wait.pop(pid,None)
        started = self.opportunity_wait.setdefault(pid,self.time) if eligible else self.time
        mate = self.mate(pid)
        if (self.launched.get(pid,0) == 0 and mate and mate not in self.defending
                and mate not in self.preventive_out and self.missiles_left(mate) > 0):
            # A nominal assignment is not an actual firing opportunity. Give the
            # mate a grace period, then release only unshootable, uncovered lanes.
            def original_geometric_release(t):
                return (current is not None and self.range_to(pid,current)>70000
                        and self.range_to(mate,t)>70000
                        and self.range_to(mate,t)-self.range_to(pid,t)>10000
                        and self.time-self._mem(mate).shot_time>=self.cfg.launch_settle_s
                        and not self.in_air_on(t.name))
            eligible = [t for t in eligible if t.name != self.sort.get(mate)
                        or self.range_to(pid,t) < 40000
                        or original_geometric_release(t)
                        or (self.time-started >= POLICY['wait'] and not self._mate_covers(mate,t))]
        if eligible:
            target = min(eligible,key=lambda t:(self.in_air_on(t.name),self.range_to(pid,t),t.name))
        elif current is None or not self.visible(pid,current.name):
            target = min(visible,key=lambda t:(self.range_to(pid,t),t.name))
        else:
            return
        if target.name != self.sort.get(pid):
            self._event('opportunity_target',jet=pid,previous=self.sort.get(pid),
                        target=target.name,wait_s=self.time-started)
            self.sort[pid] = target.name

    def plan_independent(self, pid):
        if POLICY['abort'] and pid not in self.defending and pid not in self.preventive_out:
            threats = [t for t in self.known_tracks() if self.visible(pid,t.name)
                       and self.is_hot(t,pid) and self.range_to(pid,t) <= POLICY['abort']]
            if threats:
                nearest = min(threats,key=lambda t:self.range_to(pid,t))
                self.preventive_out[pid] = (nearest.name,self.time)
                self._event('preventive_out_enter',jet=pid,target=nearest.name,
                            range_m=self.range_to(pid,nearest))
        if pid in self.preventive_out and pid not in self.defending:
            target = self.preventive_out[pid][0]
            return Choice(M.EXTEND,D.AUTO,target,reason='hot enemy inside preventive escape range')
        return super().plan_independent(pid)

    def weapons_blocked(self, pid):
        return pid in self.defending or pid in self.preventive_out

    def commit(self, pid, choice, node):
        if POLICY.get('beam_until') and pid in self.defending and pid not in self.terminal_escape:
            reference=self.defense_reference.get(pid)
            if reference:
                return WallFlight.commit(self,pid,Choice(M.BEAM_DEFEND,self.outward(pid),reference,
                    reason='incoming: beam and descend before latched terminal escape'),node)
        if pid in self.preventive_out and pid not in self.defending:
            return WallFlight.commit(self,pid,choice,node)
        return super().commit(pid,choice,node)
'''


def build(name, abort=0, destination=None, baseline=SOURCE, wait=12, beam_until=0):
    dst = destination or ROOT/'experiments/cr710'/name
    if dst.exists(): raise FileExistsError(dst)
    shutil.copytree(baseline,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    old='split66_core' if baseline==SOURCE else 'economy35_core'
    package = name+'_core'; (dst/old).rename(dst/package)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace(old,package),encoding='utf-8')
    core=dst/package
    extension=TACTICS
    policy_module='policy'
    if baseline!=SOURCE:
        extension=extension.replace('from .enhanced import AdaptiveFlight as RecoveryFlight','from .economy import AdaptiveFlight as RecoveryFlight')
        # Preserve the frozen economy policy; use a distinct configuration module.
        extension=extension.replace('from .policy import POLICY','from .recovery_policy import POLICY')
        policy_module='recovery_policy'
    (core/'tactics.py').write_text(extension,encoding='utf-8')
    (core/(policy_module+'.py')).write_text('POLICY = '+repr(dict(abort=abort,reset=max(abort+10000,56000),wait=wait,beam_until=beam_until))+'\n',encoding='utf-8')
    p=core/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .tactics import AdaptiveFlight\n',encoding='utf-8')
    return dst


if __name__=='__main__':
    for name,abort in [('recover',0),('guard48',48000),('guard51',51000)]:
        print(build(name,abort))
