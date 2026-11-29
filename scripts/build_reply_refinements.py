"""Narrow counter-fire to genuinely long-range attacks; add a bounded support trial."""
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CRANK='''
    def reset(self):
        super().reset()
        self.reply_support = {}

    def record_shot(self, pid, target):
        if self._initial_reply(pid, self.tracks.get(target)):
            self.reply_support[pid] = (target, self.time)
        super().record_shot(pid, target)

    def commit(self, pid, choice, node):
        from .flight import Choice, WallFlight
        from .geo import ManeuverType as M
        target, requested = self.reply_support.get(pid, (None, -float('inf')))
        threats = [t for t in self.threats.get(pid, []) if t['closure_mps'] > 0]
        confirmed = any(m.alive and m.shooter == pid and m.target == target
                        and m.launch_time >= requested - 1 for m in self.missiles.values())
        if (pid in self.defending and target == self.defense_reference.get(pid)
                and self.visible(pid, target) and confirmed and self.time-requested < 12
                and threats and all(t['range_m'] > 45000 and t.get('ttc_s') is not None
                                    and t['ttc_s'] > 40 for t in threats)):
            return WallFlight.commit(self, pid, Choice(M.CRANK_SUPPORT, self.outward(pid), target,
                reason='reply: bounded radar support while missile remains distant'), node)
        return super().commit(pid, choice, node)
'''


def copy(src,dst,old,new):
    shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/old).rename(dst/new)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace(old,new),encoding='utf-8')


def main():
    for name in ('replyfar','replycrank'):
        dst=ROOT/'experiments/reply88'/name
        copy(ROOT/'experiments/reply88/reply64',dst,'reply64_core',name+'_core')
        p=dst/(name+'_core')/'reply.py';text=p.read_text(encoding='utf-8')
        text=text.replace('self.range_to(pid, track) > REPLY_RANGE','not 60000 < self.range_to(pid, track) <= REPLY_RANGE')
        if name=='replycrank':text+=CRANK
        p.write_text(text,encoding='utf-8')
    dst=ROOT/'experiments/reply88/long67support55'
    copy(ROOT/'experiments/cr83/offset66proxy',dst,'offset66proxy_core','long67support55_core')
    pkg=dst/'long67support55_core'
    p=pkg/'focus.py';p.write_text(p.read_text(encoding='utf-8').replace('FIRST=66000','FIRST=68000').replace('FOLLOW=54000','FOLLOW=62000'),encoding='utf-8')
    p=pkg/'adaptive.py';p.write_text(p.read_text(encoding='utf-8').replace('66000 if','68000 if').replace('else 62000','else 64000'),encoding='utf-8')
    p=pkg/'enhanced.py';p.write_text(p.read_text(encoding='utf-8').replace('SUPPORT_S = 35','SUPPORT_S = 55'),encoding='utf-8')
    p=pkg/'pressure.py';p.write_text(p.read_text(encoding='utf-8').replace("'opening': 35","'opening': 0"),encoding='utf-8')
    (dst/'STRESS_SCENARIO.md').write_text('Handwritten long-range shooting stress policy: 68/62 km, 55s support, no opening offset. Motivated by match 9549/9544; not opponent source or a verified v5 reproduction.\n',encoding='utf-8')


if __name__=='__main__':main()
