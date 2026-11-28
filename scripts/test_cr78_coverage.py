"""Regress the large-gap target reservation seen in CR7.7 platform evidence."""
import os
os.environ['BVR_TEST_AGENT'] = os.environ.get('BVR_CR78_AGENT', 'experiments/cr78/split66/player.py')
from types import SimpleNamespace
import unittest
import test_agent as base


class SplitCoverageChecks(unittest.TestCase):
    def ready(self):
        raw, obs = base.fixture()
        player = base.module.Player(); player.reset(side='red', platforms=list(obs)); player.step(obs)
        f = player.flight
        f.last_shot.clear(); f.cycle_shots.clear(); f.missiles.clear()
        for mem in f.memory.values(): mem.shot_time = -float('inf')
        f.sort.update(red_1='blue_1', red_2='blue_2')
        f.tracks['blue_1'].lon = 3.1
        f.tracks['blue_2'].lon = 2.8
        f.jets['red_2'].lon = 1.7
        self.assertGreater(f.range_to('red_1', f.tracks['blue_1']), 70000)
        self.assertGreater(f.range_to('red_2', f.tracks['blue_2']), 70000)
        self.assertTrue(f._candidate_gate('red_1', f.tracks['blue_2'])[0])
        return f

    def test_large_gap_releases_legal_nearer_target(self):
        f = self.ready(); f.plan_independent('red_1')
        self.assertEqual(f.sort['red_1'], 'blue_2')
        self.assertTrue(f.shot_window('red_1')[0])

    def test_pending_mate_request_preserves_target(self):
        f = self.ready(); f._mem('red_2').shot_time = f.time
        f.plan_independent('red_1')
        self.assertEqual(f.sort['red_1'], 'blue_1')

    def test_in_air_target_coverage_preserves_assignment(self):
        f = self.ready()
        f.missiles['mate'] = SimpleNamespace(alive=True, shooter='red_2', target='blue_2',
                                            pitbull=False, launch_time=f.time-10)
        f.plan_independent('red_1')
        self.assertEqual(f.sort['red_1'], 'blue_1')

    def test_normal_lanes_keep_initial_coverage(self):
        f = self.ready(); f.jets['red_2'].lon = 2.0
        f.plan_independent('red_1')
        self.assertEqual(f.sort['red_1'], 'blue_1')

    def test_shorter_assigned_lane_is_not_abandoned(self):
        f = self.ready(); f.tracks['blue_1'].lon = 2.95
        self.assertLess(f.range_to('red_1', f.tracks['blue_1']), 70000)
        f.plan_independent('red_1')
        self.assertEqual(f.sort['red_1'], 'blue_1')


if __name__ == '__main__':
    unittest.main()
