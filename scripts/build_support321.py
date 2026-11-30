"""Keep 3.19 weapons gates; retain live radar support only for a hot target."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]


def main():
    dst=ROOT/'experiments/reply321/support';pkg='reply321_support_core'
    shutil.copytree(ROOT/'releases/SkateGuard_v3_19_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'profile319_core').rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('profile319_core',pkg),encoding='utf-8')
    (dst/pkg/'support.py').write_text('''from .learned import AdaptiveFlight as BaseFlight


class AdaptiveFlight(BaseFlight):
    def _support_target(self,pid):
        target=super()._support_target(pid)
        if target:return target
        if pid in self.defending:return None
        flying=[m for m in self.missiles.values()if m.alive and m.shooter==pid and not m.pitbull
                and 35<=self.time-m.launch_time<48]
        for m in sorted(flying,key=lambda m:-m.launch_time):
            track=self.tracks.get(m.target)
            if (track and track.time==self.time and self.visible(pid,m.target)and m.target not in self.kills
                    and self.is_hot(track,pid)and self.range_to(pid,track)>35000):
                return m.target
        return None
''',encoding='utf-8')
    p=dst/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .support import AdaptiveFlight\n',encoding='utf-8')


if __name__=='__main__':main()
