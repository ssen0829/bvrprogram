"""Restrict role learning to the first missile exchange, not late chase shots."""
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def main():
    dst=ROOT/'experiments/reply88/opening_pressure';package='opening_pressure_core'
    shutil.copytree(ROOT/'experiments/reply88/observed_pressure',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'observed_pressure_core').rename(dst/package)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('observed_pressure_core',package),encoding='utf-8')
    p=dst/package/'profile.py';text=p.read_text(encoding='utf-8')
    text=text.replace('self.profile_missiles_seen = set()','self.profile_missiles_seen = set()\n        self.first_exchange_time = None')
    text=text.replace("enemy = 'blue'",'''if self.first_exchange_time is None and self.missiles:
            self.first_exchange_time = min(m.launch_time for m in self.missiles.values())
        enemy = 'blue' ''').replace("'blue'  if","'blue' if")
    text=text.replace('distance = self.range_to(victim, track)', '''launch_time = self.time - float(age)
            if self.first_exchange_time is None:
                self.first_exchange_time = launch_time
            # Late close-range chase/retaliation shots do not characterize the
            # opening exchange and must not activate a new offensive role.
            if launch_time - self.first_exchange_time > 60: continue
            distance = self.range_to(victim, track)''')
    p.write_text(text,encoding='utf-8')


if __name__=='__main__':main()
