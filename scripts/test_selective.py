"""Check observable-aspect firing gates with actual tree inputs."""
import os
os.environ['BVR_INDEPENDENT_AGENT'] = os.environ.get(
    'BVR_SELECTIVE_AGENT', 'releases/SkateGuard_v3_2_0/player.py')
import test_independent as baseline
import unittest


class AspectGates(unittest.TestCase):
    setup_player = baseline.Independent.setup_player
    def ready(self):
        raw, obs, player, flight = self.setup_player()
        flight.sort['red_1'] = 'blue_1'
        flight.retry_after.clear()
        flight.defending.clear()
        track = flight.tracks['blue_1']
        return raw, obs, player, flight, track

    def test_hot_pressure_but_no_long_crossing_shot(self):
        _, _, _, flight, track = self.ready()
        track.lon = 2.8
        track.heading = 270
        self.assertGreater(flight.range_to('red_1', track), 54000)
        self.assertLess(flight.range_to('red_1', track), 62000)
        self.assertTrue(flight.shot_window('red_1')[0])
        track.heading = 0
        self.assertFalse(flight.shot_window('red_1')[0])

    def test_cold_target_must_enter_short_envelope(self):
        _, _, _, flight, track = self.ready()
        track.heading = 90
        track.lon = 2.54
        self.assertGreater(flight.range_to('red_1', track), 35000)
        self.assertLess(flight.range_to('red_1', track), 42000)
        self.assertFalse(flight.shot_window('red_1')[0])
        track.lon = 2.4
        self.assertTrue(flight.shot_window('red_1')[0])


if __name__ == '__main__':
    unittest.main()
