"""CR7.8 opening pressure and defense contract checks using real tree inputs."""
import os
os.environ['BVR_TEST_AGENT'] = os.environ.get('BVR_CR78_AGENT', 'experiments/cr78/staged68/player.py')
import unittest
import test_agent as base


class OpeningChecks(unittest.TestCase):
    def ready(self):
        raw, obs = base.fixture()
        player = base.module.Player(); player.reset(side='red', platforms=list(obs))
        player.step(obs)
        f = player.flight
        f.cycle_shots.clear(); f.last_shot.clear(); f.missiles.clear()
        for mem in f.memory.values():
            mem.shot_time = -float('inf')
        f.sort['red_1'] = 'blue_1'
        t = f.tracks['blue_1']
        t.lat = f.jets['red_1'].lat
        t.lon = 2.88; t.heading = 270
        self.assertGreater(f.range_to('red_1', t), 63000)
        self.assertLess(f.range_to('red_1', t), 66000)
        return raw, obs, player, f, t

    def test_first_headon_pressure_precedes_old_window(self):
        _, _, _, f, _ = self.ready()
        self.assertTrue(f.shot_window('red_1')[0])

    def test_followup_still_reserves_missiles(self):
        _, _, _, f, t = self.ready()
        f.launched['red_1'] = 1
        self.assertFalse(f.shot_window('red_1')[0])
        t.lon = 2.7
        self.assertTrue(f.shot_window('red_1')[0])

    def test_first_cold_and_crossing_gates_stay_conservative(self):
        _, _, _, f, t = self.ready()
        for heading in (0, 90):
            t.heading = heading
            self.assertFalse(f.shot_window('red_1')[0])

    def test_first_pressure_never_fires_through_missing_radar(self):
        _, _, _, f, _ = self.ready()
        f.jets['red_1'].track_names = ()
        self.assertFalse(f.shot_window('red_1')[0])

    def test_pending_launch_stays_blocked_inside_new_envelope(self):
        _, _, _, f, _ = self.ready()
        f.record_shot('red_1', 'blue_1')
        self.assertFalse(f.shot_window('red_1')[0])

    def test_no_enemy_aircraft_truth_changes_opening_action(self):
        raw, obs = base.fixture()
        for jet in raw['red'].values():
            for target in jet['targets'].values():
                target['target_longitude'] = 2.88
        p = base.module.Player(); p.reset(side='red', platforms=list(obs))
        first = p.step(obs)
        p.reset(side='red', platforms=list(obs))
        raw['blue']['blue_1'] = dict(entity_type='fighter', is_alive=1,
                                    pos=dict(latitude=0, longitude=0, altitude=0))
        self.assertEqual(p.step(obs), first)


if __name__ == '__main__':
    unittest.main()
