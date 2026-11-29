"""Regression tests for coverage-aware targets and follow-up ammunition gates."""
import os
import unittest
from types import SimpleNamespace

os.environ['BVR_FOCUS_AGENT'] = os.environ.get('BVR_CR82_AGENT', 'releases/SkateGuard_v3_7_0/player.py')
from test_focus import FocusChecks


class CR82Checks(FocusChecks):
    def test_uncovered_legal_target_precedes_closer_covered_target(self):
        _, _, _, f = self.ready()
        f.tracks['blue_1'].lon = 2.4
        f.tracks['blue_2'].lon = 2.5
        f.missiles['mate'] = SimpleNamespace(alive=True, target='blue_1',
            shooter='red_2', pitbull=True, launch_time=f.time-10)
        self.assertTrue(f._candidate_gate('red_1', f.tracks['blue_2'])[0])
        f._choose_attack_target('red_1')
        self.assertEqual(f.sort['red_1'], 'blue_2')

    def test_follow_up_waits_inside_48km(self):
        _, _, _, f = self.ready()
        t = f.tracks['blue_1']
        t.lon = 2.69
        f.launched['red_1'] = 1
        self.assertGreater(f.range_to('red_1', t), 48000)
        self.assertLess(f.range_to('red_1', t), 54000)
        self.assertFalse(f.shot_window('red_1')[0])
        t.lon = 2.6
        self.assertTrue(f.shot_window('red_1')[0])


if __name__ == '__main__':
    unittest.main()
