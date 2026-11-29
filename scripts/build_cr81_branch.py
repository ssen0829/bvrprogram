"""Build minimal independent branches from actual CR8.1 / 3.6.0."""
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
GUARD='''"""Track unconfirmed shots in coverage counts without changing attack policy."""
from .focus import AdaptiveFlight as BaseFlight


class AdaptiveFlight(BaseFlight):
    def reset(self):
        super().reset()
        self.launch_reservations = {{}}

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
{economy}
'''
ECONOMY='''
    def _candidate_gate(self, pid, track):
        ok, reason = super()._candidate_gate(pid, track)
        if ok and self.launched.get(pid, 0) and self.missiles_left(pid) <= 2:
            if self.range_to(pid, track) > 48000:
                return False, 'last two rounds: close before follow-up'
        return ok, reason
'''


def main():
    for name,economy in (('guard81',''),('economy81',ECONOMY)):
        dst=ROOT/'experiments/cr81branch'/name;package=name+'_core'
        shutil.copytree(ROOT/'releases/SkateGuard_v3_6_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        (dst/'focus36_core').rename(dst/package)
        p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('focus36_core',package),encoding='utf-8')
        (dst/package/'guard.py').write_text(GUARD.format(economy=economy),encoding='utf-8')
        p=dst/package/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .guard import AdaptiveFlight\n',encoding='utf-8')
        print(dst)


if __name__=='__main__':main()
