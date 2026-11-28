"""Verify official termination and CR7.8 behavior during missile-only endgames."""
import os
os.environ['BVR_TEST_AGENT'] = os.environ.get('BVR_TERMINAL_AGENT', 'releases/SkateGuard_v3_4_0/player.py')
import unittest
from unittest.mock import patch
from bvr_env.re2v2.utils.events_manager import EventsManager
from bvr_env.re2v2.utils.constant import Config
import test_agent as base


class OfficialTermination(unittest.TestCase):
    def setUp(self):
        self.manager = EventsManager()
        self.patch = patch.object(Config, 'SPRINT_ON', False)
        self.patch.start(); self.addCleanup(self.patch.stop)

    def test_surviving_unarmed_planes_do_not_end_match(self):
        data = dict(time=100, red={'red_1': {}}, blue={'blue_1': {}})
        self.assertFalse(self.manager.is_game_over(data))

    def test_last_aircraft_loss_waits_for_airborne_missile(self):
        for side in ('red', 'blue'):
            other = 'blue' if side == 'red' else 'red'
            data = dict(time=100)
            data[side] = {f'{side}_1_fox3_1': {}}
            data[other] = {f'{other}_1': {}}
            self.assertFalse(self.manager.is_game_over(data))
            data[side].clear()
            self.assertTrue(self.manager.is_game_over(data))

    def test_both_sides_missiles_only_can_continue(self):
        data = dict(time=100, red={'red_1_fox3_1': {}}, blue={'blue_1_fox3_1': {}})
        self.assertFalse(self.manager.is_game_over(data))

    def test_installed_time_boundary_is_strictly_greater(self):
        data = dict(time=Config.GAME_OVER_TIME, red={'red_1': {}}, blue={'blue_1': {}})
        self.assertFalse(self.manager.is_game_over(data))
        data['time'] += 1
        self.assertTrue(self.manager.is_game_over(data))


class AgentEndgame(unittest.TestCase):
    def test_confirmed_enemy_aircraft_losses_do_not_disable_defense(self):
        raw, obs = base.fixture()
        player = base.module.Player(); player.reset(side='red', platforms=list(obs)); player.step(obs)
        raw['time'] += 1
        raw['hits'] = {f'red_1_fox3_{i}': dict(firing_platform='red_1', target_name=f'blue_{i}')
                       for i in (1, 2)}
        for name, snap in obs.items():
            raw['red'][name]['targets'] = {}
            snap['obs']['targets'] = []
        raw['blue']['blue_1_fox3_1'] = dict(entity_type='missile', is_alive=1,
            target_platform_name='red_1', firing_platform='blue_1',
            pos=dict(latitude=48.83, longitude=2.08, altitude=9000),
            vel=dict(vel_east=-1000, vel_north=0, vel_up=0))
        actions = player.step(obs)
        self.assertEqual(player.flight.kills, {'blue_1', 'blue_2'})
        self.assertIn('red_1', player.flight.defending)
        self.assertEqual(actions['red_1']['maneuver'], 5)
        self.assertEqual(actions['red_1']['launch_select'], 0)

    def test_unarmed_live_aircraft_continue_survival_actions(self):
        raw, obs = base.fixture()
        for jet in raw['red'].values(): jet['weapons']['fox3']['count'] = 0
        player = base.module.Player(); player.reset(side='red', platforms=list(obs))
        actions = player.step(obs)
        self.assertEqual(set(actions), {'red_1', 'red_2'})
        for action in actions.values():
            base.validate_action(action)
            self.assertEqual(action['maneuver'], 5)
            self.assertEqual(action['launch_select'], 0)

    def test_own_aircraft_loss_does_not_erase_airborne_missile(self):
        raw, obs = base.fixture()
        player = base.module.Player(); player.reset(side='red', platforms=list(obs)); player.step(obs)
        raw['time'] += 1
        raw['red'].clear()
        raw['red']['red_1_fox3_1'] = dict(entity_type='missile', is_alive=1,
            firing_platform='red_1', target_platform_name='blue_1', time_since_creation=10)
        self.assertEqual(player.step(obs), {})
        self.assertTrue(player.flight.missiles['red_1_fox3_1'].alive)


if __name__ == '__main__':
    unittest.main()
