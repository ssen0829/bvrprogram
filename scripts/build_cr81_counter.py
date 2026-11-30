"""Test reference-safe defensive counterfire on original CR8.1 branches."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]

def main():
    for name,version,old in [('counter35','SkateGuard_v3_6_0','focus36_core'),
                             ('counter25','SkateGuard_v3_17_0','refined317_core')]:
        dst=ROOT/'experiments/cr81counter'/name;pkg='cr81_'+name+'_core'
        shutil.copytree(ROOT/'releases'/version,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        (dst/old).rename(dst/pkg)
        p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace(old,pkg),encoding='utf-8')
        (dst/pkg/'counter.py').write_text('''from .focus import AdaptiveFlight as BaseFlight

class AdaptiveFlight(BaseFlight):
    def weapons_blocked(self,pid):
        if pid not in self.defending:return False
        reference=self.defense_reference.get(pid)
        if not reference or self.sort.get(pid)!=reference or not self.visible(pid,reference):return True
        track=self.sorted_track(pid)
        if track is None or self.range_to(pid,track)>46000:return True
        return any(t['closure_mps']>0 and (t['range_m']<20000 or
            (t['ttc_s'] is not None and t['ttc_s']<20))for t in self.threats.get(pid,[]))
''',encoding='utf-8')
        p=dst/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .counter import AdaptiveFlight\n',encoding='utf-8')

if __name__=='__main__':main()
