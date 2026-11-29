"""Regression checks for late counterfire and ammunition economy, using tree fixtures."""
import copy
import os
import unittest

os.environ['BVR_TEST_AGENT'] = os.environ.get('BVR_CR79_AGENT', 'releases/SkateGuard_v3_5_0/player.py')
import test_agent as base


class EconomyChecks(unittest.TestCase):
    def ready(self, side='red'):
        raw, obs = base.fixture(side)
        player = base.module.Player(); player.reset(side=side, platforms=list(obs))
        player.step(obs)
        f = player.flight; pid = side+'_1'; enemy = 'blue' if side=='red' else 'red'
        f.sort[pid] = enemy+'_1'
        f.cycle_shots.clear(); f.last_shot.clear(); f.missiles.clear()
        for mem in f.memory.values(): mem.shot_time = -float('inf')
        t = f.tracks[enemy+'_1']; t.lat = f.jets[pid].lat
        return raw, obs, player, f, pid, t

    def test_opening_preserved_but_51km_followup_rejected(self):
        _, _, _, f, pid, t = self.ready()
        t.lon = 2.87; t.heading = 270
        self.assertGreater(f.range_to(pid, t), 62000)
        self.assertTrue(f.shot_window(pid)[0])
        f.launched[pid] = 1; t.lon = 2.70
        self.assertGreater(f.range_to(pid, t), 50000)
        self.assertFalse(f.shot_window(pid)[0])

    def test_last_round_not_spent_at_46km(self):
        _, _, _, f, pid, t = self.ready()
        t.lon = 2.63; t.heading = 270
        f.jets[pid].missiles_left = 1
        self.assertGreater(f.range_to(pid, t), 44000)
        self.assertFalse(f.shot_window(pid)[0])
        t.lon = 2.45
        self.assertTrue(f.shot_window(pid)[0])

    def test_close_threat_keeps_full_escape_and_blocks_fire(self):
        for side in ('red', 'blue'):
            raw, obs = base.fixture(side); enemy = 'blue' if side=='red' else 'red'
            pid = side+'_1'
            raw[enemy]['incoming'] = dict(entity_type='missile', is_alive=1,
                target_platform_name=pid, firing_platform=enemy+'_1',
                pos=dict(latitude=48.83, longitude=2.08, altitude=9000),
                vel=dict(vel_east=-1000, vel_north=0, vel_up=0))
            player = base.module.Player(); player.reset(side=side, platforms=list(obs))
            a = player.step(obs)[pid]
            self.assertEqual(a['maneuver'], 5)
            self.assertEqual(a['launch_select'], 0)

    def test_distant_threat_keeps_original_full_defense(self):
        raw, obs = base.fixture()
        raw['blue']['incoming'] = dict(entity_type='missile', is_alive=1,
            target_platform_name='red_1', firing_platform='blue_1',
            pos=dict(latitude=48.83, longitude=2.75, altitude=9000),
            vel=dict(vel_east=-400, vel_north=0, vel_up=0))
        player = base.module.Player(); player.reset(side='red', platforms=list(obs))
        a = player.step(obs)['red_1']
        self.assertEqual(a['maneuver'], 5)
        self.assertEqual(a['launch_select'], 0)

    def test_one_confirmed_airborne_missile_covers_target(self):
        from types import SimpleNamespace
        _, _, _, f, pid, t = self.ready()
        t.lon = 2.63; t.heading = 270
        f.missiles['friendly'] = SimpleNamespace(alive=True, target=t.name)
        self.assertFalse(f.shot_window(pid)[0])

    def test_missing_radar_and_pending_request_never_fire(self):
        _, _, _, f, pid, t = self.ready()
        self.assertTrue(f.shot_window(pid)[0])
        f.record_shot(pid, t.name)
        self.assertFalse(f.shot_window(pid)[0])
        f._mem(pid).shot_time = -float('inf')
        f.jets[pid].track_names = ()
        self.assertFalse(f.shot_window(pid)[0])

    def test_reset_clears_latched_defense(self):
        _, obs, p, f, pid, _ = self.ready()
        f.hard_defense.add(pid)
        p.reset(side='red', platforms=list(obs))
        self.assertEqual(p.flight.hard_defense, set())


if __name__ == '__main__':
    unittest.main()
