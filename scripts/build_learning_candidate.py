"""Within-episode response identification using only current own-radar tracks."""
from pathlib import Path
import sys
from build_cr84_candidates import build

CODE='''from .pressure import AdaptiveFlight as BaseFlight
from .flight import Choice
from .geo import ManeuverType as M, ManeuverDirection as D

GATE=GATE_VALUE
WITHDRAW=WITHDRAW_VALUE
PASSIVE_ONLY=PASSIVE_VALUE
INITIAL_ASPECT_MAX=ASPECT_VALUE


class AdaptiveFlight(BaseFlight):
    def reset(self):
        super().reset()
        self.response_probes = {}
        self.evasive_targets = set()
        self.response_evidence = {}
        self.tactical_withdrawal = {}
        self.observed_enemy_shooters = set()

    def update(self, obs, step_index):
        if not isinstance(obs,dict):return
        if self.step_index==step_index and self.time==float(obs.get('time') or 0):return
        super().update(obs,step_index)
        for threats in self.threats.values():
            self.observed_enemy_shooters.update(t['shooter'] for t in threats)
        for pid,(target,requested,initial_aspect,initial_range) in list(self.response_probes.items()):
            age=self.time-requested
            if age>35 or pid not in self.jets or target in self.kills:
                self.response_probes.pop(pid,None);continue
            track=self.tracks.get(target)
            confirmed=any(m.shooter==pid and m.target==target and m.launch_time>=requested-1
                          for m in self.missiles.values())
            if not confirmed:continue
            if PASSIVE_ONLY and target in self.observed_enemy_shooters:continue
            # Never classify coasted headings as a newly observed response.
            if not track or not self.visible(pid,target) or track.time!=self.time:continue
            aspect=self.aspect(track,pid)
            if (age>=4 and initial_aspect is not None and initial_aspect<=INITIAL_ASPECT_MAX
                    and aspect is not None and aspect>=110 and initial_range>40000):
                if target not in self.evasive_targets:
                    self._event('response_learned',jet=pid,target=target,
                                elapsed=age,from_aspect=initial_aspect,to_aspect=aspect)
                self.evasive_targets.add(target)
                self.response_evidence[target]=dict(time=self.time,shooter=pid,
                    requested=requested,initial_aspect=initial_aspect,current_aspect=aspect)
                self.response_probes.pop(pid,None)

    def _support_target(self,pid):
        target=super()._support_target(pid)
        if target in self.evasive_targets:
            track=self.tracks.get(target)
            if track and self.is_cold(track,pid) and self.range_to(pid,track)>45000:
                return None
        return target

    def _candidate_gate(self,pid,track):
        ok,reason=super()._candidate_gate(pid,track)
        if not ok:return ok,reason
        if track.name in self.evasive_targets and self.range_to(pid,track)>GATE:
            return False,'learned early evasion: close before another shot'
        return True,reason

    def record_shot(self,pid,target):
        track=self.tracks.get(target)
        if track:
            self.response_probes[pid]=(target,self.time,self.aspect(track,pid),self.range_to(pid,track))
            if WITHDRAW and target in self.evasive_targets and self.range_to(pid,track)<=GATE:
                self.tactical_withdrawal[pid]=(target,self.time+WITHDRAW)
                self._event('adaptive_withdrawal',jet=pid,target=target,until=self.time+WITHDRAW)
        super().record_shot(pid,target)

    def plan_independent(self,pid):
        saved=self.tactical_withdrawal.get(pid)
        if saved:
            target,until=saved
            if self.time<until and target not in self.kills:
                self.sort[pid]=target
                return Choice(M.EXTEND,D.AUTO,target,reason='learned evasive target: shoot and withdraw')
            self.tactical_withdrawal.pop(pid,None)
        return super().plan_independent(pid)
'''


def make(name,gate=44000,withdraw=35,passive_only=False,initial_aspect_max=15):
    dst=build(name)
    p=dst/(name+'_core')/'learned.py'
    p.write_text(CODE.replace('GATE_VALUE',str(gate)).replace('WITHDRAW_VALUE',str(withdraw))
                 .replace('PASSIVE_VALUE',str(passive_only))
                 .replace('ASPECT_VALUE',str(initial_aspect_max)),encoding='utf-8')
    return dst


if __name__=='__main__':
    make(sys.argv[1] if len(sys.argv)>1 else 'adaptive84')
