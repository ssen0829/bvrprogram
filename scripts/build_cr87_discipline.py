"""One bounded ammunition-discipline hypothesis and an explicitly synthetic proxy."""
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]


def clone(name):
    dest=ROOT/'experiments/cr87review'/name
    shutil.copytree(ROOT/'releases/SkateGuard_v3_15_0',dest,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    pkg=name+'_core';(dest/'merge315_core').rename(dest/pkg)
    p=dest/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('merge315_core',pkg),encoding='utf-8')
    return dest,pkg


def main():
    dest,pkg=clone('reserve87')
    (dest/pkg/'discipline.py').write_text('''"""Reserve the final two rounds for closer own-radar opportunities."""
from .revision import AdaptiveFlight as BaseFlight


class AdaptiveFlight(BaseFlight):
    def _candidate_gate(self,pid,track):
        ok,reason=super()._candidate_gate(pid,track)
        if not ok:return ok,reason
        # Preserve the opening/suppression pair; constrain only scarce follow-ups.
        # No inferred opponent identity, online labels or platform score required.
        if self.launched.get(pid,0)>=2 and self.missiles_left(pid)<=2:
            if self.range_to(pid,track)>45000:
                return False,'discipline: reserve final two rounds inside 45 km'
        return True,reason
''',encoding='utf-8')
    p=dest/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .discipline import AdaptiveFlight\n',encoding='utf-8')
    dest,pkg=clone('hold48proxy87')
    p=dest/pkg/'focus.py';p.write_text(p.read_text(encoding='utf-8').replace('FIRST=62000','FIRST=50000').replace('FOLLOW=54000','FOLLOW=48000'),encoding='utf-8')
    p=dest/pkg/'enhanced.py';p.write_text(p.read_text(encoding='utf-8').replace('SUPPORT_S = 35','SUPPORT_S = 48'),encoding='utf-8')
    p=dest/pkg/'pressure.py';p.write_text(p.read_text(encoding='utf-8').replace("'opening': 35","'opening': 0"),encoding='utf-8')
    p=dest/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .pressure import AdaptiveFlight\n',encoding='utf-8')
    (dest/'PROXY_NOTICE.md').write_text('Synthetic delayed-fire / longer-support stress opponent. NOT source or reconstruction of any leaderboard player; no equivalence claim. Built from CR8.7 with 50/48 km gates, 48s support, no offset opening or passive-learning layer.\n',encoding='utf-8')


if __name__=='__main__':main()
