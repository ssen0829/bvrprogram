"""Create isolated first-response ablations; preserve the published baseline."""
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
REPLY='''"""One initial counter-shot while retaining the defensive escape maneuver."""
from .revision import AdaptiveFlight as BaseFlight
from .adaptive import AdaptiveFlight as WeaponFlight

REPLY_RANGE = {limit}


class AdaptiveFlight(BaseFlight):
    def _initial_reply(self, pid, track):
        if self.launched.get(pid, 0) or pid not in self.defending or track is None:
            return False
        if track.name != self.defense_reference.get(pid) or not self.visible(pid, track.name):
            return False
        aspect = self.aspect(track, pid)
        if aspect is None or aspect > 60 or self.range_to(pid, track) > REPLY_RANGE:
            return False
        threats = [t for t in self.threats.get(pid, []) if t['closure_mps'] > 0]
        if not threats or not any(t.get('shooter') == track.name for t in threats):
            return False
        # An unknown TTC is not permission to counter-fire. Never suppress defense.
        return all(t['range_m'] > 35000 and t.get('ttc_s') is not None and t['ttc_s'] > 35
                   for t in threats)

    def weapons_blocked(self, pid):
        if self._initial_reply(pid, self.sorted_track(pid)):
            return False
        return super().weapons_blocked(pid)

    def _candidate_gate(self, pid, track):
        if not self._initial_reply(pid, track):
            return super()._candidate_gate(pid, track)
        old = self.sort.get(pid)
        self.sort[pid] = track.name
        try:
            ok, reason = WeaponFlight.shot_window(self, pid)
        finally:
            if old is None: self.sort.pop(pid, None)
            else: self.sort[pid] = old
        return (True, 'reply: initial counter-shot, escape retained') if ok else (ok, reason)

    def record_shot(self, pid, target):
        if self._initial_reply(pid, self.tracks.get(target)):
            self._event('initial_reply', jet=pid, target=target, range_m=self.range_to(pid,self.tracks[target]))
        super().record_shot(pid, target)
'''


def main():
    for limit in (64000,66000):
        name='reply'+str(limit//1000)
        dst=ROOT/'experiments/reply88'/name
        shutil.copytree(ROOT/'releases/SkateGuard_v3_11_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        package=name+'_core';(dst/'tempo311_core').rename(dst/package)
        p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('tempo311_core',package),encoding='utf-8')
        (dst/package/'reply.py').write_text(REPLY.format(limit=limit),encoding='utf-8')
        p=dst/package/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .reply import AdaptiveFlight\n',encoding='utf-8')
        print(dst)


if __name__=='__main__':main()
