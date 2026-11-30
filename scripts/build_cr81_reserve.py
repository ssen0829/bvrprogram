"""Keep the final missile for a closer opportunity; original CR8.1 parent."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]

def main():
    dst=ROOT/'experiments/cr81counter/final44';pkg='cr81_final44_core'
    shutil.copytree(ROOT/'releases/SkateGuard_v3_6_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'focus36_core').rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('focus36_core',pkg),encoding='utf-8')
    (dst/pkg/'reserve.py').write_text('''from .focus import AdaptiveFlight as BaseFlight

class AdaptiveFlight(BaseFlight):
    def _candidate_gate(self,pid,track):
        ok,reason=super()._candidate_gate(pid,track)
        if not ok:return ok,reason
        if self.missiles_left(pid)==1 and self.range_to(pid,track)>44000:
            return False,'last missile: close inside 44km before firing'
        return True,reason
''',encoding='utf-8')
    p=dst/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .reserve import AdaptiveFlight\n',encoding='utf-8')

if __name__=='__main__':main()
