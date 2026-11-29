"""Radar-based weapon economy and latched two-stage missile defense."""
from .enhanced import AdaptiveFlight as RecoveryFlight
from .flight import Choice, WallFlight
from .geo import ManeuverType as M
from .policy import POLICY


class AdaptiveFlight(RecoveryFlight):
    def reset(self):
        super().reset()
        self.hard_defense = set()

    def update(self, obs, step_index):
        if not isinstance(obs, dict):
            return
        if self.step_index == step_index and self.time == float(obs.get('time') or 0):
            return
        super().update(obs, step_index)
        self.hard_defense.intersection_update(self.defending)
        for pid in self.defending:
            if any(t['closure_mps'] > 0 and
                   (t['range_m'] <= POLICY['hard'] or
                    (t['ttc_s'] is not None and t['ttc_s'] <= POLICY['ttc']))
                   for t in self.threats.get(pid, [])):
                if pid not in self.hard_defense:
                    self._event('hard_defense_enter', jet=pid,
                                reason='near missile: latch escape until defense exits')
                self.hard_defense.add(pid)

    def _soft_defense(self, pid):
        return (pid in self.defending and pid not in self.hard_defense
                and self.missiles_left(pid) > 0
                and any(self.visible(pid, t.name) for t in self.known_tracks()))

    def weapons_blocked(self, pid):
        return pid in self.defending and not self._soft_defense(pid)

    def _candidate_gate(self, pid, track):
        ok, reason = super()._candidate_gate(pid, track)
        if not ok:
            return ok, reason
        aspect = self.aspect(track, pid)
        if self.is_cold(track, pid):
            limit = POLICY['cold']
        elif aspect is not None and aspect <= 60:
            limit = POLICY['first'] if self.launched.get(pid, 0) == 0 else POLICY['follow']
        else:
            limit = POLICY['cross']
        if self.missiles_left(pid) <= 1:
            limit = min(limit, POLICY['reserve'])
        if self.range_to(pid, track) > limit:
            return False, 'weapon economy: close before spending scarce missile'
        return True, reason

    def plan_independent(self, pid):
        if self._soft_defense(pid):
            # Retain radar support/counterfire while a distant missile closes.
            # Close threats latch the original full escape, independently per jet.
            target = self._support_target(pid) or self.sort.get(pid)
            if not self.visible(pid, target):
                visible = [t for t in self.known_tracks() if self.visible(pid, t.name)]
                target = min(visible, key=lambda t: self.range_to(pid, t)).name
            self.sort[pid] = target
            return Choice(M.CRANK_SUPPORT, self.outward(pid), target,
                          reason='distant incoming: preserve radar and counterfire')
        return super().plan_independent(pid)

    def commit(self, pid, choice, node):
        if self._soft_defense(pid) and self.visible(pid, choice.target):
            return WallFlight.commit(self, pid, choice, node)
        return super().commit(pid, choice, node)
