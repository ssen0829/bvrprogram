"""Reproduce the six report-driven ablations without overwriting any candidate."""
import argparse
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
SPECS = {
    'range54': (54000, 60000, 60, False, False),
    'geometry54': (54000, 60000, 60, True, False),
    'pulse54': (54000, 60000, 60, True, True),
    'entry54': (54000, 35000, 32, False, False),
    'counter58': (58000, 45000, 40, False, False),
    'selective62': (62000, 60000, 60, True, False),
}


def build(name, output):
    shot, defense, ttc, geometry, pulse = SPECS[name]
    dst = output / name
    if dst.exists():
        raise FileExistsError(f'Refusing to overwrite {dst}')
    shutil.copytree(ROOT / 'releases/SkateGuard_v3_1_0', dst,
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    package = name + '_core'
    (dst / 'balanced62_core').rename(dst / package)
    entry = dst / 'player.py'
    entry.write_text(entry.read_text(encoding='utf-8').replace('balanced62_core', package), encoding='utf-8')
    adaptive = dst / package / 'adaptive.py'
    text = adaptive.read_text(encoding='utf-8')
    limit = f'limit = 42000 if self.is_cold(track,pid) else {shot}'
    if geometry:
        cold, crossing = (35000, 54000) if name == 'selective62' else (38000, 50000)
        limit = ('aspect = self.aspect(track,pid)\n        '
                 f'limit = {cold} if self.is_cold(track,pid) else '
                 f'({shot} if aspect is not None and aspect <= 60 else {crossing})')
    text = text.replace('limit = 42000 if self.is_cold(track,pid) else 62000', limit)
    if pulse:
        text = text.replace('self.time-m.launch_time < 35', 'self.time-m.launch_time < 15')
        old = '        if self.missiles_left(pid) <= 0:\n            return Choice(M.EXTEND,D.AUTO,track.name,'
        text = text.replace(old, "        if flying and any(self.time-m.launch_time < 40 for m in flying):\n            return Choice(M.EXTEND,D.AUTO,track.name,reason='pulse: disengage after short support')\n" + old, 1)
    adaptive.write_text(text, encoding='utf-8')
    settings = dst / package / 'settings.py'
    text = settings.read_text(encoding='utf-8')
    for key, before, after in [('threat_range_m', 60000, defense),
                               ('urgent_range_m', 60000, defense), ('threat_ttc_s', 60, ttc)]:
        text = text.replace(f"'{key}': {before}", f"'{key}': {after}")
    settings.write_text(text, encoding='utf-8')
    print(dst)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-root', default='experiments/candidates')
    parser.add_argument('--names', nargs='+', choices=list(SPECS), default=list(SPECS))
    args = parser.parse_args()
    for name in args.names:
        build(name, ROOT / args.output_root)


if __name__ == '__main__':
    main()
