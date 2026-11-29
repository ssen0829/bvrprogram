"""Evidence-driven support cancellation and shoot-and-withdraw hypotheses."""
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]
CODE='''from .pressure import AdaptiveFlight as BaseFlight
from .flight import Choice
from .geo import ManeuverType as M, ManeuverDirection as D

POLICY=POLICY_VALUE


class AdaptiveFlight(BaseFlight):
    def reset(self):
        super().reset()
        self.tactical_withdrawal = {}

    def _support_target(self, pid):
        target=super()._support_target(pid)
        if POLICY['release_cold'] and target:
            track=self.tracks.get(target)
            if track and self.is_cold(track,pid) and self.range_to(pid,track)>45000:
                return None
        return target

    def record_shot(self, pid, target):
        super().record_shot(pid,target)
        track=self.tracks.get(target)
        if POLICY['withdraw'] and track and self.range_to(pid,track)<=POLICY['withdraw_range']:
            self.tactical_withdrawal[pid]=(target,self.time+POLICY['withdraw'])
            self._event('shot_withdrawal',jet=pid,target=target,until=self.time+POLICY['withdraw'])

    def plan_independent(self, pid):
        saved=self.tactical_withdrawal.get(pid)
        if saved:
            target,until=saved
            if self.time<until and target not in self.kills:
                self.sort[pid]=target
                return Choice(M.EXTEND,D.AUTO,target,reason='shoot-and-withdraw: preserve launch escape')
            self.tactical_withdrawal.pop(pid,None)
        return super().plan_independent(pid)
'''


def build(name, *, release_cold=True, withdraw=0, first=58000, follow=48000):
    dst=ROOT/'experiments/cr84'/name
    if dst.exists():raise FileExistsError(dst)
    shutil.copytree(ROOT/'releases/SkateGuard_v3_8_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    package=name+'_core';(dst/'pressure38_core').rename(dst/package)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('pressure38_core',package),encoding='utf-8')
    p=dst/package/'focus.py';p.write_text(p.read_text(encoding='utf-8').replace('FIRST=58000',f'FIRST={first}').replace('FOLLOW=48000',f'FOLLOW={follow}'),encoding='utf-8')
    (dst/package/'learned.py').write_text(CODE.replace('POLICY_VALUE',repr(dict(
        release_cold=release_cold,withdraw=withdraw,withdraw_range=50000))),encoding='utf-8')
    p=dst/package/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .learned import AdaptiveFlight\n',encoding='utf-8')
    print(dst)
    return dst


if __name__=='__main__':
    build('coldrelease84')
    build('shootskate84',withdraw=35)
    build('closeescape84',withdraw=35,first=48000,follow=46000)
