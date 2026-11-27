"""Behavior tests for per-jet attack scheduling, including real tree branches."""
import importlib.util
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
os.environ['BVR_TEST_AGENT'] = os.environ.get('BVR_INDEPENDENT_AGENT','releases/SkateGuard_v3_1_0/player.py')
sys.path.insert(0,str(ROOT/'scripts'))
from test_agent import fixture, Contracts, module


class Independent(unittest.TestCase):
    def setup_player(self):
        raw,obs=fixture()
        # Test weapon scheduling outside the optional 45 km abort line, but inside
        # the effective launch range of current candidates (3.3 uses 50 km head-on).
        for jet in raw['red'].values():
            for target in jet['targets'].values():target['target_longitude']=2.66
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

    def test_cached_escape_survives_radar_loss(self):
        raw,obs,p,f=self.setup_player()
        if not hasattr(f,'defense_reference'):
            self.skipTest('older candidate has no cached defense fix')
        raw['blue']['blue_1_fox3_1']=dict(entity_type='missile',is_alive=1,target_platform_name='red_1',
            firing_platform='blue_1',pos=dict(latitude=48.83,longitude=2.08,altitude=9000),
            vel=dict(vel_east=-1000,vel_north=0,vel_up=0))
        raw['time']+=1;p.step(obs)
        self.assertEqual(f.defense_reference['red_1'],'blue_1')
        raw['red']['red_1']['targets']={}
        obs['red_1']['obs']['targets']=[]
        raw['time']+=10
        a=p.step(obs)['red_1']
        self.assertEqual(a['maneuver'],5)
        self.assertEqual(a['target_select'],10)
        self.assertEqual(a['launch_select'],0)
        self.assertEqual(a['direction'],0)
        p.reset(side='red',platforms=list(obs))
        self.assertEqual(p.flight.defense_reference,{})

    def test_unarmed_aircraft_escapes(self):
        raw,obs,p,f=self.setup_player()
        if 'winchester: survive' not in str(module._core.AdaptiveFlight.plan_independent.__code__.co_consts):
            self.skipTest('older candidate has no unarmed disengagement')
        raw['red']['red_1']['weapons']['fox3']['count']=0
        raw['time']+=1
        a=p.step(obs)['red_1']
        self.assertEqual(a['maneuver'],5)
        self.assertEqual(a['launch_select'],0)

    def test_local_abort_is_per_jet(self):
        raw,obs,p,f=self.setup_player()
        if not hasattr(f,'local_abort'):
            self.skipTest('candidate has no per-jet abort')
        f.local_abort.clear()
        for track in f.tracks.values():track.lon=2.5
        f.jets['red_2'].lon=0.99
        f.defending.clear()
        first=f.plan_independent('red_1')
        second=f.plan_independent('red_2')
        self.assertEqual(first.maneuver,5)
        self.assertIn('red_1',f.local_abort)
        self.assertNotIn('red_2',f.local_abort)
        self.assertNotEqual(second.maneuver,5)


if __name__ == '__main__':
    unittest.main()
