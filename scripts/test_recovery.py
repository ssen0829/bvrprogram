"""Regression cases for radar recovery, opportunity targeting and support."""
import os
os.environ['BVR_TEST_AGENT'] = os.environ.get('BVR_RECOVERY_AGENT', 'releases/SkateGuard_v3_3_0/player.py')
import copy
from types import SimpleNamespace
import unittest
import test_agent as base


class RecoveryChecks(unittest.TestCase):
    def ready(self):
        raw,obs = base.fixture()
        p=base.module.Player();p.reset(side='red',platforms=list(obs));p.step(obs)
        f=p.flight
        f.last_shot.clear();f.cycle_shots.clear();f.missiles.clear()
        for mem in f.memory.values():mem.shot_time=-float('inf')
        return raw,obs,p,f

    def test_blocked_assignment_uses_other_valid_radar_target(self):
        _,_,_,f=self.ready()
        f.sort['red_1']='blue_1'
        f.last_shot['red_1','blue_1']=f.time
        f.plan_independent('red_1')
        self.assertEqual(f.sort['red_1'],'blue_2')
        self.assertTrue(f.shot_window('red_1')[0])

    def test_support_stays_on_own_missile_target(self):
        _,_,_,f=self.ready()
        f.sort['red_1']='blue_2'
        f.missiles['own']=SimpleNamespace(alive=True,shooter='red_1',target='blue_1',
                                         pitbull=False,launch_time=f.time-10)
        choice=f.plan_independent('red_1')
        self.assertEqual(choice.target,'blue_1')
        self.assertEqual(f.sort['red_1'],'blue_1')

    def test_unconfirmed_request_does_not_retarget(self):
        _,_,_,f=self.ready()
        f.sort['red_1']='blue_1';f.record_shot('red_1','blue_1')
        f.plan_independent('red_1')
        self.assertEqual(f.sort['red_1'],'blue_1')
        self.assertFalse(f.shot_window('red_1')[0])

    def test_followup_envelope_preserves_first_pressure_shot(self):
        _,_,_,f=self.ready()
        if not base.module._core.AdaptiveFlight.__module__.endswith('.enhanced'):
            self.skipTest('baseline does not implement follow-up gate')
        import sys
        if not sys.modules[type(f).__module__].QUALITY:
            self.skipTest('recovery-only ablation has no follow-up gate')
        f.sort['red_1']='blue_1'
        track=f.tracks['blue_1'];track.lon=2.8;track.heading=270
        self.assertTrue(f.shot_window('red_1')[0])
        f.launched['red_1']=1
        self.assertFalse(f.shot_window('red_1')[0])
        self.assertEqual(f.weapon_gates['red_1']['reason'],'reserve follow-up for effective envelope')
        track.lon=2.7
        self.assertTrue(f.shot_window('red_1')[0])

    def test_initial_coverage_only_released_when_mate_defends(self):
        _,_,_,f=self.ready()
        f.sort.update(red_1='blue_1',red_2='blue_2')
        f.tracks['blue_1'].lon=3.0
        f.tracks['blue_2'].lon=2.7
        f.plan_independent('red_1')
        self.assertEqual(f.sort['red_1'],'blue_1')
        f.defending['red_2']=(f.time+10,{})
        f.plan_independent('red_1')
        self.assertEqual(f.sort['red_1'],'blue_2')

    def test_reacquired_defensive_reference_is_retained(self):
        raw,obs=base.fixture()
        original=copy.deepcopy(raw['red']['red_1']['targets'])
        raw['red']['red_1']['targets']={};obs['red_1']['obs']['targets']=[]
        raw['blue']['blue_1_fox3_1']=dict(entity_type='missile',is_alive=1,target_platform_name='red_1',
            firing_platform='blue_1',pos=dict(latitude=48.83,longitude=2.08,altitude=9000),
            vel=dict(vel_east=-1000,vel_north=0,vel_up=0))
        p=base.module.Player();p.reset(side='red',platforms=list(obs));p.step(obs)
        self.assertFalse(p.flight.defense_reference.get('red_1'))
        raw['time']+=1
        raw['red']['red_1']['targets']=original
        obs['red_1']['obs']['targets']=[dict(name=n) for n in original]
        p.step(obs)
        self.assertEqual(p.flight.defense_reference['red_1'],'blue_1')
        raw['time']+=10
        raw['red']['red_1']['targets']={};obs['red_1']['obs']['targets']=[]
        action=p.step(obs)['red_1']
        self.assertEqual(action['maneuver'],5)
        self.assertEqual(action['direction'],0)
        self.assertEqual(action['launch_select'],0)
        p.reset(side='red',platforms=list(obs))
        self.assertEqual(p.flight.last_radar_reference,{})


if __name__=='__main__':unittest.main()
