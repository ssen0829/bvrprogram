"""Share a confirmed opening geometry profile, not an opponent identity."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]


def main():
    dst=ROOT/'experiments/initiative320/teamheadon';pkg='initiative320_teamheadon_core'
    shutil.copytree(ROOT/'experiments/initiative320/headon62',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    old='initiative320_headon62_core';(dst/old).rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace(old,pkg),encoding='utf-8')
    p=dst/pkg/'focus.py';s=p.read_text(encoding='utf-8')
    old='first_limit=62000 if aspect is not None and aspect<=15 else FIRST'
    new="first_limit=62000 if getattr(self,'opening_headon',False) or (not any(self.launched.values()) and aspect is not None and aspect<=15) else FIRST"
    assert old in s;p.write_text(s.replace(old,new),encoding='utf-8')
    (dst/pkg/'initiative.py').write_text('''"""Confirmed first-volley geometry, episode-local and side-symmetric."""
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
''',encoding='utf-8')
    p=dst/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .initiative import AdaptiveFlight\n',encoding='utf-8')


if __name__=='__main__':main()
