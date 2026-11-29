"""Condition the earlier role ablation on observed opponent launch behavior."""
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PROFILE='''"""Episode-local opponent launch profile; no identity or hidden-aircraft lookup."""
from .revision import AdaptiveFlight as BaseFlight


class AdaptiveFlight(BaseFlight):
    def reset(self):
        super().reset()
        self.launch_profiles = {}
        self.profile_missiles_seen = set()

    def pressure_role(self, pid):
        profiles = list(self.launch_profiles.values())
        return (pid.endswith('_1') and bool(profiles)
                and all(40000 <= p['range_m'] <= 58000 for p in profiles))

    def update(self, obs, step_index):
        if not isinstance(obs, dict): return
        if self.step_index == step_index and self.time == float(obs.get('time') or 0): return
        super().update(obs, step_index)
        enemy = 'blue' if self.side == 'red' else 'red'
        for name, missile in (obs.get(enemy) or {}).items():
            if not isinstance(missile, dict) or missile.get('entity_type') != 'missile': continue
            if name in self.profile_missiles_seen: continue
            self.profile_missiles_seen.add(name)
            age = missile.get('time_since_creation')
            shooter = missile.get('firing_platform')
            victim = missile.get('target_platform_name')
            # Late sightings cannot establish the launch envelope. Require the
            # victim's own fresh radar track, not the raw enemy aircraft block.
            if age is None or not 0 <= float(age) <= 3 or shooter in self.launch_profiles: continue
            track = self.tracks.get(shooter)
            if (victim not in self.jets or not track or track.time != self.time
                    or not self.visible(victim, shooter)): continue
            distance = self.range_to(victim, track)
            self.launch_profiles[shooter] = dict(time=self.time,range_m=distance,missile=name,age_s=float(age))
            self._event('opponent_launch_profile', shooter=shooter, victim=victim,
                        range_m=distance, missile=name, age_s=float(age))
'''


def main():
    dst=ROOT/'experiments/reply88/observed_pressure';package='observed_pressure_core'
    shutil.copytree(ROOT/'releases/SkateGuard_v3_12_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'roles312_core').rename(dst/package)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('roles312_core',package),encoding='utf-8')
    p=dst/package/'focus.py';p.write_text(p.read_text(encoding='utf-8').replace("pid.endswith('_1')",'self.pressure_role(pid)'),encoding='utf-8')
    (dst/package/'profile.py').write_text(PROFILE,encoding='utf-8')
    p=dst/package/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .profile import AdaptiveFlight\n',encoding='utf-8')
    print(dst)


if __name__=='__main__':main()
