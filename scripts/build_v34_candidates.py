"""Build isolated staged-defense hypotheses from the frozen CR7.7 source.

These are local experiments, not reconstructions of unavailable opponents.
"""
import argparse
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
EXTENSION = '''

    def _soft_defense(self, pid):
        return (pid in self.defending and pid not in self.hard_defense
                and self.missiles_left(pid) > 0
                and any(self.visible(pid, t.name) for t in self.known_tracks()))

    def weapons_blocked(self, pid):
        return pid in self.defending and not self._soft_defense(pid)

    def plan_independent(self, pid):
        if not self._soft_defense(pid):
            return super().plan_independent(pid)
        visible = [t for t in self.known_tracks() if self.visible(pid, t.name)]
        support = self._support_target(pid)
        pending = self.time - self._mem(pid).shot_time < self.cfg.launch_settle_s
        if support:
            self.sort[pid] = support
        elif not pending:
            eligible = [t for t in visible if self._candidate_gate(pid, t)[0]]
            shooter = self.defending[pid][1].get('shooter')
            target = min(eligible or visible, key=lambda t: (
                t.name != shooter, self.in_air_on(t.name), self.range_to(pid, t), t.name))
            if self.sort.get(pid) != target.name:
                self._event('counterpressure_target', jet=pid,
                            previous=self.sort.get(pid), target=target.name)
            self.sort[pid] = target.name
        target = self.sort.get(pid)
        if not self.visible(pid, target):
            return super().plan_independent(pid)
        return Choice(M.CRANK_SUPPORT, self.outward(pid), target,
                      reason='distant incoming: offset while retaining counterpressure')

    def commit(self, pid, choice, node):
        if self._soft_defense(pid) and self.visible(pid, choice.target):
            return WallFlight.commit(self, pid, choice, node)
        return super().commit(pid, choice, node)
'''


def build(dst, name, range_m, ttc_s, coverage=False, counter_only=False):
    if dst.exists():
        raise FileExistsError(dst)
    shutil.copytree(ROOT / 'releases/SkateGuard_v3_3_0', dst,
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    package = name + '_core'
    (dst / 'cooperate33_core').rename(dst / package)
    for p in (dst / 'player.py',):
        p.write_text(p.read_text(encoding='utf-8').replace('cooperate33_core', package), encoding='utf-8')
    core = dst / package
    p = core / 'adaptive.py'
    text = p.read_text(encoding='utf-8')
    # A virtual hook avoids temporarily mutating the shared defensive state.
    text = text.replace("    def shot_window(self, pid):\n        if pid in self.defending:",
        "    def weapons_blocked(self, pid):\n        return pid in self.defending\n\n"
        "    def shot_window(self, pid):\n        if self.weapons_blocked(pid):")
    p.write_text(text, encoding='utf-8')
    p = core / 'enhanced.py'
    text = p.read_text(encoding='utf-8')
    # Keep the complete existing class and extend it explicitly.
    text += "\n\nclass StagedFlight(AdaptiveFlight):\n"
    text += '''    def reset(self):
        super().reset()
        self.hard_defense = set()

    def update(self, obs, step_index):
        if not isinstance(obs, dict):
            return
        if self.step_index == step_index and self.time == float(obs.get('time') or 0):
            return
        super().update(obs, step_index)
        self.hard_defense.intersection_update(self.defending)
        for pid in self.defending:
            urgent = any(t['closure_mps'] > 0 and
                         (t['range_m'] <= __RANGE__ or
                          (t['ttc_s'] is not None and t['ttc_s'] <= __TTC__))
                         for t in self.threats.get(pid, []))
            if urgent and pid not in self.hard_defense:
                self.hard_defense.add(pid)
                self._event('hard_defense_enter', jet=pid,
                            reason='near incoming: latch escape until defense exits')
'''.replace('__RANGE__', str(range_m)).replace('__TTC__', str(ttc_s))
    extension = EXTENSION
    if coverage:
        extension = extension.replace("            shooter = self.defending[pid][1].get('shooter')\n"
            "            target = min(eligible or visible, key=lambda t: (\n"
            "                t.name != shooter, self.in_air_on(t.name), self.range_to(pid, t), t.name))",
            """            mate = self.mate(pid)
            current = self.sort.get(pid)
            if self.launched.get(pid, 0) == 0 and mate and self.missiles_left(mate) > 0 and mate not in self.hard_defense:
                eligible = [t for t in eligible if t.name != self.sort.get(mate)
                            or self.range_to(pid, t) < 40000]
            target = min(eligible, key=lambda t: (self.in_air_on(t.name),
                t.name != current, self.range_to(pid, t), t.name)) if eligible else next(
                    (t for t in visible if t.name == current),
                    min(visible, key=lambda t: (self.range_to(pid, t), t.name)))""")
    if counter_only:
        # Isolate weapon gating from changing the flight path or allocation.
        extension = EXTENSION.split('    def plan_independent', 1)[0]
    text += extension + '\n\nAdaptiveFlight = StagedFlight\n'
    p.write_text(text, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-root', default='experiments/staged34')
    parser.add_argument('--coverage', action='store_true')
    parser.add_argument('--counter-only', action='store_true')
    parser.add_argument('--early-pressure', action='store_true')
    parser.add_argument('--reachable-coverage', action='store_true')
    args = parser.parse_args()
    if args.reachable_coverage:
        name = 'pressureopen' if args.early_pressure else 'opencover'
        dst = ROOT / args.output_root / name
        build(dst, name, 35000, 35, counter_only=True)
        core = dst / (name + '_core')
        p = core / 'enhanced.py'
        original = (ROOT / 'releases/SkateGuard_v3_3_0/cooperate33_core/enhanced.py').read_text(encoding='utf-8')
        old = "            eligible = [t for t in eligible if t.name != self.sort.get(mate) or self.range_to(pid,t) < 40000]"
        new = """            def mate_can_cover(track):
                if track.name != self.sort.get(mate):
                    return False
                pending = self.time-self._mem(mate).shot_time < self.cfg.launch_settle_s
                supporting = any(m.alive and m.shooter == mate and m.target == track.name
                                 for m in self.missiles.values())
                return pending or supporting or self._candidate_gate(mate, track)[0]
            eligible = [t for t in eligible if self.range_to(pid,t) < 40000
                        or not mate_can_cover(t)]"""
        if old not in original:
            raise ValueError('CR7.7 coverage rule changed')
        p.write_text(original.replace(old, new), encoding='utf-8')
        if args.early_pressure:
            p = core / 'adaptive.py'
            text = p.read_text(encoding='utf-8').replace(
                'limit = 35000 if self.is_cold(track,pid) else (62000 if aspect is not None and aspect <= 60 else 54000)',
                'limit = 35000 if self.is_cold(track,pid) else ((68000 if self.launched.get(pid,0) == 0 else 62000) if aspect is not None and aspect <= 60 else 54000)')
            p.write_text(text, encoding='utf-8')
        print(dst)
        return
    if args.early_pressure:
        dst = ROOT / args.output_root / 'pressure68'
        build(dst, 'pressure68', 35000, 35, counter_only=True)
        core = dst / 'pressure68_core'
        # Use the original full-defense class: isolate only the first-shot gate.
        p = core / 'enhanced.py'
        original = (ROOT / 'releases/SkateGuard_v3_3_0/cooperate33_core/enhanced.py').read_text(encoding='utf-8')
        p.write_text(original, encoding='utf-8')
        p = core / 'adaptive.py'
        text = p.read_text(encoding='utf-8')
        text = text.replace('limit = 35000 if self.is_cold(track,pid) else (62000 if aspect is not None and aspect <= 60 else 54000)',
            "limit = 35000 if self.is_cold(track,pid) else ((68000 if self.launched.get(pid,0) == 0 else 62000) if aspect is not None and aspect <= 60 else 54000)")
        p.write_text(text, encoding='utf-8')
        print(dst)
        return
    for name, range_m, ttc in [('stage35', 35000, 35), ('stage45', 45000, 45)]:
        if args.coverage:
            name = name.replace('stage', 'stagecover')
        if args.counter_only:
            name = name.replace('stage', 'counter')
        dst = ROOT / args.output_root / name
        build(dst, name, range_m, ttc, args.coverage, args.counter_only)
        print(dst)


if __name__ == '__main__':
    main()
