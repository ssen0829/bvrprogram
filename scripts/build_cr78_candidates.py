"""Rebuild CR7.8 pressure/defense candidates from frozen CR7.7 sources."""
import argparse
from pathlib import Path
from build_v34_candidates import build

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-root', default='experiments/cr78')
    parser.add_argument('--split-coverage', action='store_true')
    args = parser.parse_args()
    if args.split_coverage:
        name = 'split66'
        dst = ROOT / args.output_root / name
        build(dst, name, 35000, 35, coverage=True)
        core = dst / (name + '_core')
        p = core / 'adaptive.py'
        text = p.read_text(encoding='utf-8').replace(
            'limit = 35000 if self.is_cold(track,pid) else (62000 if aspect is not None and aspect <= 60 else 54000)',
            'limit = 35000 if self.is_cold(track,pid) else ((66000 if self.launched.get(pid,0) == 0 else 62000) if aspect is not None and aspect <= 60 else 54000)')
        p.write_text(text, encoding='utf-8')
        p = core / 'enhanced.py'
        text = (ROOT / 'releases/SkateGuard_v3_3_0/cooperate33_core/enhanced.py').read_text(encoding='utf-8')
        old = '            eligible = [t for t in eligible if t.name != self.sort.get(mate) or self.range_to(pid,t) < 40000]'
        new = '''            def uncovered_split(track):
                # Release only a large geometric mismatch, rather than every
                # temporarily unavailable mate window. Keep normal two-lane coverage.
                current = self.sorted_track(pid)
                pending = self.time-self._mem(mate).shot_time < self.cfg.launch_settle_s
                covered = any(m.alive and m.target == track.name for m in self.missiles.values())
                mate_range = self.range_to(mate, track)
                own_range = self.range_to(pid, track)
                return (current is not None and self.range_to(pid, current) > 70000
                        and mate_range > 70000 and mate_range-own_range > 10000
                        and not pending and not covered)
            eligible = [t for t in eligible if t.name != self.sort.get(mate)
                        or self.range_to(pid,t) < 40000 or uncovered_split(t)]'''
        assert old in text
        p.write_text(text.replace(old, new), encoding='utf-8')
        print(dst)
        return
    for name, first_range, staged in [('pressure66', 66000, False),
                                      ('staged66', 66000, True),
                                      ('staged68', 68000, True)]:
        dst = ROOT / args.output_root / name
        build(dst, name, 35000, 35, coverage=True)
        core = dst / (name + '_core')
        p = core / 'adaptive.py'
        text = p.read_text(encoding='utf-8')
        old = 'limit = 35000 if self.is_cold(track,pid) else (62000 if aspect is not None and aspect <= 60 else 54000)'
        new = ('limit = 35000 if self.is_cold(track,pid) else '
               f'(({first_range} if self.launched.get(pid,0) == 0 else 62000) '
               'if aspect is not None and aspect <= 60 else 54000)')
        assert old in text
        p.write_text(text.replace(old, new), encoding='utf-8')
        if not staged:
            (core / 'enhanced.py').write_text((ROOT / 'releases/SkateGuard_v3_3_0/cooperate33_core/enhanced.py').read_text(encoding='utf-8'), encoding='utf-8')
        print(dst)


if __name__ == '__main__':
    main()
