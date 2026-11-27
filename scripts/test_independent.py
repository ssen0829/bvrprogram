"""Behavior tests for per-jet attack scheduling, including real tree branches."""
import importlib.util
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
os.environ['BVR_TEST_AGENT'] = os.environ.get('BVR_INDEPENDENT_AGENT','releases/SkateGuard_v3_0_0/player.py')
sys.path.insert(0,str(ROOT/'scripts'))
from test_agent import fixture, Contracts, module


class Independent(unittest.TestCase):
    def setup_player(self):
        raw,obs=fixture()
        p=module.Player();p.reset(side='red',platforms=list(obs));p.step(obs)
        f=p.flight
        f.last_shot.clear();f.cycle_shots.clear()
        for mem in f.memory.values():mem.shot_time=-float('inf')
        return raw,obs,p,f

    def test_out_phase_still_runs_weapons(self):
        raw,obs,p,f=self.setup_player()
        phase=type(f.phase)
        f._set_phase(phase.OUT,'test old shared retreat')
        raw['time']+=1
        actions=p.step(obs)
        self.assertTrue(any(a['launch_select']==1 for a in actions.values()))

    def test_threatened_jet_does_not_disable_mate(self):
        raw,obs,p,f=self.setup_player()
        raw['blue']['blue_1_fox3_1']=dict(entity_type='missile',is_alive=1,target_platform_name='red_1',
            firing_platform='blue_1',pos=dict(latitude=48.83,longitude=2.08,altitude=9000),
            vel=dict(vel_east=-1000,vel_north=0,vel_up=0))
        raw['time']+=1
        a=p.step(obs)
        self.assertEqual(a['red_1']['launch_select'],0)
        self.assertEqual(a['red_1']['maneuver'],5)
        self.assertEqual(a['red_2']['launch_select'],1)

    def test_same_target_interval_and_pending_request(self):
        raw,obs,p,f=self.setup_player()
        target=f.sort['red_1']
        f.record_shot('red_1',target)
        self.assertFalse(f.shot_window('red_1')[0])
        f.time+=44
        self.assertFalse(f.shot_window('red_1')[0])
        f.time+=2
        self.assertTrue(f.shot_window('red_1')[0])

    def test_cold_target_requires_closer_range(self):
        raw,obs,p,f=self.setup_player()
        t=f.sorted_track('red_1')
        t.lon=2.65;t.lat=f.jets['red_1'].lat;t.heading=90
        self.assertGreater(f.range_to('red_1',t),42000)
        self.assertFalse(f.shot_window('red_1')[0])


if __name__ == '__main__':
    unittest.main()
