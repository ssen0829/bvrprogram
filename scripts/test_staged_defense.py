"""Synthetic checks for the distant-incoming starvation hypothesis.

These recreate gate interactions, not a closed-loop replay of platform matches.
"""
import os
os.environ['BVR_TEST_AGENT'] = os.environ.get('BVR_STAGED_AGENT', 'experiments/staged34/stage35/player.py')
import copy
import unittest
import test_agent as base


class StagedDefenseChecks(unittest.TestCase):
    def ready(self, near=False):
        raw, obs = base.fixture()
        raw['blue']['blue_1_fox3_1'] = dict(entity_type='missile', is_alive=1,
            target_platform_name='red_1', firing_platform='blue_1',
            pos=dict(latitude=48.83, longitude=2.03 if near else 2.75, altitude=9000),
            vel=dict(vel_east=-450, vel_north=0, vel_up=0))
        p = base.module.Player()
        p.reset(side='red', platforms=list(obs))
        actions = p.step(obs)
        return raw, obs, p, actions

    def test_distant_incoming_retains_legal_countershot(self):
        _, _, p, actions = self.ready()
        self.assertIn('red_1', p.flight.defending)
        self.assertEqual(actions['red_1']['maneuver'], 3)  # CRANK_SUPPORT
        self.assertEqual(actions['red_1']['launch_select'], 1)

    def test_near_incoming_still_blocks_weapons(self):
        _, _, p, actions = self.ready(near=True)
        self.assertEqual(actions['red_1']['maneuver'], 5)
        self.assertEqual(actions['red_1']['launch_select'], 0)

    def test_hard_escape_latches_when_radial_closure_reverses(self):
        raw, obs, p, _ = self.ready(near=True)
        missile = raw['blue']['blue_1_fox3_1']
        missile['pos']['longitude'] = 2.75
        missile['vel']['vel_east'] = 500
        raw['time'] += 1
        actions = p.step(obs)
        self.assertEqual(actions['red_1']['maneuver'], 5)
        self.assertEqual(actions['red_1']['launch_select'], 0)

    def test_no_radar_never_uses_enemy_truth_for_countershot(self):
        raw, obs = base.fixture()
        raw['red']['red_1']['targets'] = {}
        obs['red_1']['obs']['targets'] = []
        raw['blue']['blue_1_fox3_1'] = dict(entity_type='missile', is_alive=1,
            target_platform_name='red_1', firing_platform='blue_1',
            pos=dict(latitude=48.83, longitude=2.75, altitude=9000),
            vel=dict(vel_east=-450, vel_north=0, vel_up=0))
        p = base.module.Player(); p.reset(side='red', platforms=list(obs))
        action = p.step(obs)['red_1']
        self.assertEqual(action['launch_select'], 0)
        self.assertEqual(action['target_select'], 10)

    def test_hard_latch_clears_after_threat_and_on_reset(self):
        raw, obs, p, _ = self.ready(near=True)
        if not hasattr(p.flight, 'hard_defense'):
            self.skipTest('baseline has no staged-defense latch')
        self.assertIn('red_1', p.flight.hard_defense)
        raw['blue'].clear(); raw['time'] += 12
        p.step(obs)
        self.assertEqual(p.flight.hard_defense, set())
        p.flight.hard_defense.add('red_1')
        p.reset(side='red', platforms=list(obs))
        self.assertEqual(p.flight.hard_defense, set())

    def test_duplicate_flight_update_preserves_latch_and_events(self):
        raw, _, p, _ = self.ready(near=True)
        f = p.flight
        if not hasattr(f, 'hard_defense'):
            self.skipTest('baseline has no staged-defense latch')
        before = copy.deepcopy((f.hard_defense, f.defending, f.events))
        f.update(raw, p.step_index - 1)
        self.assertEqual((f.hard_defense, f.defending, f.events), before)


if __name__ == '__main__':
    unittest.main()
