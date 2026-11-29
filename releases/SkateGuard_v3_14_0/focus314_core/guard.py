"""Track unconfirmed shots in coverage counts without changing attack policy."""
from .focus import AdaptiveFlight as BaseFlight


class AdaptiveFlight(BaseFlight):
    def reset(self):
        super().reset()
        self.launch_reservations = {}

    def update(self, obs, step_index):
        super().update(obs, step_index)
        for pid, (target, requested) in list(self.launch_reservations.items()):
            confirmed = any(m.shooter == pid and m.target == target and m.launch_time >= requested-1
                            for m in self.missiles.values())
            if confirmed or self.time-requested >= self.cfg.launch_settle_s:
                self.launch_reservations.pop(pid, None)

    def record_shot(self, pid, target):
        super().record_shot(pid, target)
        self.launch_reservations[pid] = (target, self.time)

    def in_air_on(self, target):
        return super().in_air_on(target) + sum(t == target for t, when in self.launch_reservations.values())

