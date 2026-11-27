"""Verify escape-cache assumptions against the installed official planner."""
import unittest
from bvr_env.re2v2.utils.maneuvers import Maneuvers
from bvr_env.re2v2.utils.maneuver_presets import MANEUVER_PRESETS
from bvr_env.re2v2.utils.constant import ManeuverType as M
from elo_score import elo_delta


class OfficialContracts(unittest.TestCase):
    def test_defensive_reference_outlives_offensive_cache(self):
        planner=Maneuvers(None,platform_names=['red_1'])
        planner._update_target_cache('red_1',{'targets':{'blue_1':{
            'target_latitude':48.8,'target_longitude':2.5,'target_altitude':9000}}},100)
        planner._last_target['red_1']='blue_1'
        self.assertIsNone(planner._target_snapshot('red_1','blue_1',200,MANEUVER_PRESETS[M.FAST_APPROACH]))
        self.assertIsNotNone(planner._target_snapshot('red_1','blue_1',200,MANEUVER_PRESETS[M.EXTEND]))
        self.assertEqual(planner._resolve_maneuver_target('red_1',MANEUVER_PRESETS[M.EXTEND],None,200),'blue_1')

    def test_competition_examples(self):
        self.assertEqual(elo_delta(2,0),24)
        self.assertEqual(elo_delta(1,0),16)
        self.assertEqual(elo_delta(2,1),16)
        self.assertEqual(elo_delta(1,1),0)
        self.assertEqual(elo_delta(0,2),-24)
        self.assertAlmostEqual(elo_delta(1,0,1500,1700),24.311901652734647)


if __name__ == '__main__':unittest.main()
