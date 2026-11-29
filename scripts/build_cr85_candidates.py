"""Revoke response classifications contradicted by new observable missile evidence."""
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]
EXT='''from .learned import AdaptiveFlight as BaseFlight


class AdaptiveFlight(BaseFlight):
    def update(self,obs,step_index):
        if not isinstance(obs,dict):return
        if self.step_index==step_index and self.time==float(obs.get('time') or 0):return
        super().update(obs,step_index)
        contradicted=self.evasive_targets & self.observed_enemy_shooters
        for target in sorted(contradicted):
            self.evasive_targets.discard(target)
            self.response_evidence.pop(target,None)
            self._event('response_revised',target=target,reason='observed target firing')
        for pid,(target,until) in list(self.tactical_withdrawal.items()):
            if target in contradicted:
                self.tactical_withdrawal.pop(pid,None)
                self._event('adaptive_withdrawal_revised',jet=pid,target=target)
'''


def build(name,first=None,follow=None):
    dst=ROOT/'experiments/cr85'/name
    shutil.copytree(ROOT/'releases/SkateGuard_v3_9_1',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    package=name+'_core';(dst/'learner391_core').rename(dst/package)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('learner391_core',package),encoding='utf-8')
    (dst/package/'revision.py').write_text(EXT,encoding='utf-8')
    p=dst/package/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .revision import AdaptiveFlight\n',encoding='utf-8')
    if first:
        p=dst/package/'focus.py';p.write_text(p.read_text(encoding='utf-8').replace('FIRST=58000',f'FIRST={first}').replace('FOLLOW=48000',f'FOLLOW={follow}'),encoding='utf-8')
    print(dst)
    return dst


if __name__=='__main__':build('revision85')
