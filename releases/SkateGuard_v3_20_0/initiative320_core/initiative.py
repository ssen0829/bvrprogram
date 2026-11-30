"""Confirmed first-volley geometry, episode-local and side-symmetric."""
from .learned import AdaptiveFlight as BaseFlight


class AdaptiveFlight(BaseFlight):
    def reset(self):
        super().reset()
        self.opening_probe=None
        self.opening_profile_locked=False
        self.opening_headon=False

    def update(self,obs,step_index):
        if not isinstance(obs,dict):return
        if self.step_index==step_index and self.time==float(obs.get('time')or 0):return
        super().update(obs,step_index)
        if self.opening_probe is None:return
        pid,target,requested,aspect=self.opening_probe
        confirmed=any(m.shooter==pid and m.target==target and m.launch_time>=requested-1
                      for m in self.missiles.values())
        if confirmed:
            self.opening_profile_locked=True
            self.opening_headon=aspect is not None and aspect<=15
            self._event('opening_geometry_confirmed',jet=pid,target=target,aspect=aspect,headon=self.opening_headon)
            self.opening_probe=None
        elif self.time-requested>=self.cfg.launch_settle_s:
            self.opening_probe=None

    def record_shot(self,pid,target):
        if not self.opening_profile_locked and self.opening_probe is None:
            track=self.tracks.get(target)
            if track and self.visible(pid,target):
                self.opening_probe=(pid,target,self.time,self.aspect(track,pid))
        super().record_shot(pid,target)
