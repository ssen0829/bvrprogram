"""Detect an opening assignment blocking a reachable, uncovered radar target."""
import os
os.environ['BVR_TEST_AGENT'] = os.environ.get('BVR_COVERAGE_AGENT', 'experiments/staged34/opencover/player.py')
from types import SimpleNamespace
import unittest
import test_agent as base


class ReachableCoverageChecks(unittest.TestCase):
    def ready(self):
        raw, obs = base.fixture()
        p = base.module.Player(); p.reset(side='red', platforms=list(obs)); p.step(obs)
        f = p.flight
        f.last_shot.clear(); f.cycle_shots.clear(); f.missiles.clear()
        for mem in f.memory.values():
            mem.shot_time = -float('inf')
        f.sort.update(red_1='blue_1', red_2='blue_2')
        f.tracks['blue_1'].lon = 3.0
        f.tracks['blue_2'].lon = 2.7
        f.jets['red_2'].lon = 1.5
        self.assertTrue(f._candidate_gate('red_1', f.tracks['blue_2'])[0])
        self.assertFalse(f._candidate_gate('red_2', f.tracks['blue_2'])[0])
        return f

    def test_far_mate_does_not_reserve_reachable_opportunity(self):
        f = self.ready()
        f.plan_independent('red_1')
        self.assertEqual(f.sort['red_1'], 'blue_2')
        self.assertTrue(f.shot_window('red_1')[0])

    def test_pending_mate_request_keeps_assignment(self):
        f = self.ready()
        f._mem('red_2').shot_time = f.time
        f.plan_independent('red_1')
        self.assertEqual(f.sort['red_1'], 'blue_1')

    def test_mate_missile_keeps_coverage(self):
        f = self.ready()
        f.missiles['mate'] = SimpleNamespace(alive=True, shooter='red_2', target='blue_2',
                                           pitbull=False, launch_time=f.time-10)
        f.plan_independent('red_1')
        self.assertEqual(f.sort['red_1'], 'blue_1')

    def test_other_target_missile_does_not_block_opportunity(self):
        f = self.ready()
        f.missiles['mate'] = SimpleNamespace(alive=True, shooter='red_2', target='blue_1',
                                           pitbull=False, launch_time=f.time-10)
        f.plan_independent('red_1')
        self.assertEqual(f.sort['red_1'], 'blue_2')


if __name__ == '__main__':
    unittest.main()
