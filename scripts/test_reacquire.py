"""Regression checks for stale-track steering and safe endgame pursuit."""
import sys
import unittest
import os
import importlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
candidate = os.environ.get('BVR_REACQUIRE_CANDIDATE', 'recovery45')
candidate_folder = ROOT/'experiments/candidates'/candidate
if not candidate_folder.exists() and candidate == 'recovery45':
    candidate_folder = ROOT/'releases/SkateGuard_v2_2_0'
sys.path.insert(0, str(candidate_folder))
adaptive = importlib.import_module(candidate+'_core.adaptive')
AdaptiveFlight, AgentConfig = adaptive.AdaptiveFlight, adaptive.AgentConfig
WallConfig = importlib.import_module(candidate+'_core.config').WallConfig
Choice = importlib.import_module(candidate+'_core.flight').Choice
geo = importlib.import_module(candidate+'_core.geo')
M, D = geo.ManeuverType, geo.ManeuverDirection
picture = importlib.import_module(candidate+'_core.picture')
Jet, Track = picture.Jet, picture.Track


class Reacquire(unittest.TestCase):
    def flight(self):
        f = AdaptiveFlight('red', WallConfig(out_policy='skate'), AgentConfig())
        f.time = 200
        f.jets['red_1'] = Jet('red_1',1,48.8,2,9000,90,300,('blue_1',),4)
        f.jets['red_2'] = Jet('red_2',2,48.9,2,9000,90,300,('blue_1',),4)
        f.tracks['blue_1'] = Track('blue_1',48.8,2.8,9000,270,300,200)
        f.sort = {'red_1':'blue_1','red_2':'blue_1'}
        f.lateral = {'red_1':-4000,'red_2':4000}
        return f

    def test_resteer_instead_of_flying_with_target_45_degrees_off(self):
        f = self.flight()
        f.jets['red_1'].heading = 45
        f._mem('red_1').choice = Choice(M.CLIMB_POSITION,D.AUTO)
        self.assertEqual(f.plan_blind_turn('red_1').maneuver,M.ZONE_RESET)
        f.jets['red_1'].heading = 90
        self.assertEqual(f.plan_blind_turn('red_1').maneuver,M.CLIMB_POSITION)

    def test_pursuit_requires_confirmed_kill_and_own_radar(self):
        f = self.flight()
        f.kills.add('blue_2')
        self.assertEqual(f.plan_keep_wall('red_1').maneuver,M.FAST_APPROACH)
        f.jets['red_1'].track_names = ()
        self.assertFalse(f.visible('red_1','blue_1'))
        # No launch permission is introduced by pursuit.
        self.assertFalse(f.shot_window('red_1')[0])

    def test_incoming_defense_overrides_pursuit(self):
        f = self.flight()
        f.kills.add('blue_2')
        t = dict(name='blue_1_fox3_1',shooter='blue_1',range_m=5000)
        f.defending['red_1'] = (220,t)
        f.threats['red_1'] = [t]
        result = f.commit('red_1',f.plan_keep_wall('red_1'),'test')
        self.assertEqual(result.maneuver,M.EXTEND)
        self.assertFalse(f.shot_window('red_1')[0])

    @unittest.skipUnless(candidate.startswith(('recovery','repair')), 'per-jet radar recovery')
    def test_shared_track_cannot_keep_expired_own_cache_alive(self):
        f = self.flight()
        f.jets['red_1'].track_names = ()
        f._mem('red_1').choice = Choice(M.FAST_APPROACH,D.AUTO,'blue_1')
        f.radar_lost_since['red_1'] = 190
        # Mate still sees the target: shared track age is zero.
        self.assertEqual(f.tracks['blue_1'].age(f.time),0)
        self.assertIsNotNone(f.plan_lost('red_1').maneuver)
        self.assertIn('cache expired',f.plan_lost('red_1').reason)

    @unittest.skipUnless(candidate.startswith(('recovery','repair')), 'per-jet radar recovery')
    def test_reset_clears_per_jet_search_timing(self):
        f = self.flight()
        f.radar_lost_since['red_1'] = 190
        f.reset()
        self.assertEqual(f.radar_lost_since,{})

    @unittest.skipIf(candidate == 'reacquire70', 'candidate has no cold-target launch gate')
    def test_cold_target_gate_keeps_head_on_range(self):
        f = self.flight()
        f.cfg = WallConfig(out_policy='skate',skate_shot_range_m=70000)
        self.assertEqual(f.launch_limit('red_1'),70000)
        f.tracks['blue_1'].heading = 90
        self.assertEqual(f.launch_limit('red_1'),48000)


if __name__ == '__main__':
    unittest.main()
