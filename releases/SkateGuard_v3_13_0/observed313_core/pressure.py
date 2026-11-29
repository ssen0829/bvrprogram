from .focus import AdaptiveFlight as BaseFlight
from .flight import Choice
from .geo import ManeuverType as M, ManeuverDirection as D

POLICY = {'reservations': True, 'shootback': True, 'opening': {'red': 30, 'blue': 32}}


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
        if POLICY['opening'] and pid.endswith('_2') and self.time < POLICY['opening'].get(self.side,30) and pid not in self.defending:
            visible = [t for t in self.known_tracks() if self.visible(pid,t.name)]
            if visible and not self.launched.get(pid,0):
                target = min(visible,key=lambda t:self.range_to(pid,t))
                self.sort[pid] = target.name
                return Choice(M.OFFSET_APPROACH,self.outward(pid),target.name,
                              reason='opening: outward offset before commit')
        return super().plan_independent(pid)
