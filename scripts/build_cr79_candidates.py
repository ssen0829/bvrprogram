"""Build isolated weapon-economy hypotheses from the frozen CR7.8 baseline."""
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
POLICIES = {
    'terminal66': dict(first=66000, follow=50000, cross=46000, cold=30000,
                       reserve=42000, hard=60000, ttc=60, cap=2,
                       single_cover_above=42000),
    'hybrid66': dict(first=66000, follow=48000, cross=44000, cold=28000,
                     reserve=40000, hard=40000, ttc=38, cap=1),
    'reserve66': dict(first=66000, follow=48000, cross=44000, cold=28000,
                      reserve=40000, hard=60000, ttc=60, cap=1),
    'economy56': dict(first=56000, follow=48000, cross=42000, cold=28000,
                      reserve=40000, hard=60000, ttc=60, cap=1),
    'balanced60': dict(first=60000, follow=48000, cross=44000, cold=28000,
                       reserve=40000, hard=40000, ttc=38, cap=1),
    'pressure60': dict(first=60000, follow=52000, cross=46000, cold=30000,
                       reserve=44000, hard=45000, ttc=45, cap=2),
    # A deliberately late-firing local stress opponent, not any platform source.
    'late48': dict(first=48000, follow=44000, cross=40000, cold=28000,
                   reserve=38000, hard=40000, ttc=38, cap=2),
}

EXTENSION = '''"""Radar-based weapon economy and latched two-stage missile defense."""
from .enhanced import AdaptiveFlight as RecoveryFlight
from .flight import Choice, WallFlight
from .geo import ManeuverType as M
from .policy import POLICY


class AdaptiveFlight(RecoveryFlight):
    def reset(self):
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
            if any(t['closure_mps'] > 0 and
                   (t['range_m'] <= POLICY['hard'] or
                    (t['ttc_s'] is not None and t['ttc_s'] <= POLICY['ttc']))
                   for t in self.threats.get(pid, [])):
                if pid not in self.hard_defense:
                    self._event('hard_defense_enter', jet=pid,
                                reason='near missile: latch escape until defense exits')
                self.hard_defense.add(pid)

    def _soft_defense(self, pid):
        return (pid in self.defending and pid not in self.hard_defense
                and self.missiles_left(pid) > 0
                and any(self.visible(pid, t.name) for t in self.known_tracks()))

    def weapons_blocked(self, pid):
        return pid in self.defending and not self._soft_defense(pid)

    def _candidate_gate(self, pid, track):
        ok, reason = super()._candidate_gate(pid, track)
        if not ok:
            return ok, reason
        if (POLICY.get('single_cover_above', 0) and self.in_air_on(track.name) >= 1
                and self.range_to(pid, track) > POLICY['single_cover_above']):
            return False, 'weapon economy: distant target already covered'
        aspect = self.aspect(track, pid)
        if self.is_cold(track, pid):
            limit = POLICY['cold']
        elif aspect is not None and aspect <= 60:
            limit = POLICY['first'] if self.launched.get(pid, 0) == 0 else POLICY['follow']
        else:
            limit = POLICY['cross']
        if self.missiles_left(pid) <= 1:
            limit = min(limit, POLICY['reserve'])
        if self.range_to(pid, track) > limit:
            return False, 'weapon economy: close before spending scarce missile'
        return True, reason

    def plan_independent(self, pid):
        if self._soft_defense(pid):
            # Retain radar support/counterfire while a distant missile closes.
            # Close threats latch the original full escape, independently per jet.
            target = self._support_target(pid) or self.sort.get(pid)
            if not self.visible(pid, target):
                visible = [t for t in self.known_tracks() if self.visible(pid, t.name)]
                target = min(visible, key=lambda t: self.range_to(pid, t)).name
            self.sort[pid] = target
            return Choice(M.CRANK_SUPPORT, self.outward(pid), target,
                          reason='distant incoming: preserve radar and counterfire')
        return super().plan_independent(pid)

    def commit(self, pid, choice, node):
        if self._soft_defense(pid) and self.visible(pid, choice.target):
            return WallFlight.commit(self, pid, choice, node)
        return super().commit(pid, choice, node)
'''


def build(name, policy, destination=None):
    dst = destination or ROOT/'experiments/cr79'/name
    if dst.exists():
        raise FileExistsError(dst)
    shutil.copytree(ROOT/'releases/SkateGuard_v3_4_0', dst,
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    package = name + '_core'
    (dst/'split66_core').rename(dst/package)
    p = dst/'player.py'
    p.write_text(p.read_text(encoding='utf-8').replace('split66_core', package), encoding='utf-8')
    core = dst/package
    (core/'economy.py').write_text(EXTENSION, encoding='utf-8')
    (core/'policy.py').write_text('POLICY = '+repr(policy)+'\n', encoding='utf-8')
    p = core/'__init__.py'
    p.write_text(p.read_text(encoding='utf-8')+'\nfrom .economy import AdaptiveFlight\n', encoding='utf-8')
    # Keep the baseline's documented 45-second per-target interval.
    # The cap is team-wide and counts confirmed airborne missiles only.
    p = core/'settings.py'
    namespace = {}; exec(p.read_text(encoding='utf-8'), namespace)
    settings = namespace['SETTINGS']
    settings['wall']['max_in_air_per_target'] = policy['cap']
    p.write_text('SETTINGS = '+repr(settings)+'\n', encoding='utf-8')
    (dst/'TACTICS.md').write_text('CR7.9 experimental policy; baseline CR7.8.\n\n'+
        json.dumps(policy, indent=2)+'\nNo opponent-name or side-dependent policy.\n', encoding='utf-8')
    print(dst)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--candidate', choices=list(POLICIES))
    parser.add_argument('--destination', type=Path)
    parser.add_argument('--package-name')
    args = parser.parse_args()
    if args.candidate:
        build(args.package_name or args.candidate, POLICIES[args.candidate], args.destination)
    else:
        for name, policy in POLICIES.items():
            build(name, policy)
