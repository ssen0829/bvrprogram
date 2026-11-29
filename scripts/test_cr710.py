"""Reproduce reserved-lane starvation and pre-launch escape on controlled observations."""
import os
import unittest
from types import SimpleNamespace

os.environ['BVR_TEST_AGENT']=os.environ.get('BVR_CR710_AGENT','experiments/cr710/repair/player.py')
import test_agent as base


class TacticalChecks(unittest.TestCase):
    def wait_out(self,f):
        policy=f._choose_attack_target.__func__.__globals__.get('POLICY',{})
        f.time+=policy.get('wait',20)+1

    def ready(self):
        raw,obs=base.fixture()
        p=base.module.Player();p.reset(side='red',platforms=list(obs));p.step(obs)
        f=p.flight
        if hasattr(f,'preventive_out'): f.preventive_out.clear()
        f.sort.update(red_1='blue_1',red_2='blue_2')
        f.cycle_shots.clear(); f.last_shot.clear(); f.missiles.clear()
        for mem in f.memory.values():mem.shot_time=-float('inf')
        f.tracks['blue_1'].lon=2.94
        f.tracks['blue_2'].lon=2.7
        for track in f.tracks.values(): track.speed=0
        f.jets['red_2'].heading=270
        self.assertFalse(f._candidate_gate('red_1',f.tracks['blue_1'])[0])
        self.assertTrue(f._candidate_gate('red_1',f.tracks['blue_2'])[0])
        return raw,obs,p,f

    def test_unshootable_mate_lane_released_after_grace(self):
        _,_,_,f=self.ready()
        f._choose_attack_target('red_1')
        self.assertEqual(f.sort['red_1'],'blue_1')
        self.wait_out(f); f._choose_attack_target('red_1')
        self.assertEqual(f.sort['red_1'],'blue_2')
        self.assertTrue(f.shot_window('red_1')[0])

    def test_ready_mate_keeps_lane(self):
        _,_,_,f=self.ready();f.jets['red_2'].heading=90
        f._choose_attack_target('red_1');self.wait_out(f);f._choose_attack_target('red_1')
        self.assertEqual(f.sort['red_1'],'blue_1')

    def test_pending_mate_keeps_lane(self):
        _,_,_,f=self.ready();f._choose_attack_target('red_1');self.wait_out(f)
        f._mem('red_2').shot_time=f.time
        f._choose_attack_target('red_1')
        self.assertEqual(f.sort['red_1'],'blue_1')

    def test_airborne_coverage_keeps_lane(self):
        _,_,_,f=self.ready();f._choose_attack_target('red_1');self.wait_out(f)
        f.missiles['mate']=SimpleNamespace(alive=True,shooter='red_2',target='blue_2',pitbull=False,launch_time=f.time)
        f._choose_attack_target('red_1')
        self.assertEqual(f.sort['red_1'],'blue_1')

    def test_hot_close_enemy_triggers_escape_before_missile(self):
        policy=base.module._core.AdaptiveFlight.plan_independent.__globals__.get('POLICY',{})
        if not policy.get('abort'): self.skipTest('preventive escape not selected')
        raw,obs=base.fixture()
        p=base.module.Player();p.reset(side='red',platforms=list(obs))
        actions=p.step(obs)
        self.assertEqual(raw['blue'],{})
        for a in actions.values():
            self.assertEqual(a['maneuver'],5)
            self.assertEqual(a['launch_select'],0)

    def test_cold_enemy_does_not_trigger_preventive_escape(self):
        raw,obs=base.fixture()
        for jet in raw['red'].values():
            for t in jet['targets'].values():t['target_heading']=90
        p=base.module.Player();p.reset(side='red',platforms=list(obs));p.step(obs)
        self.assertFalse(p.flight.preventive_out)

    def test_reset_clears_episode_state(self):
        _,_,p,f=self.ready()
        f.opportunity_wait['red_1']=1;f.preventive_out['red_1']=('blue_1',1)
        p.reset(side='blue',platforms=['blue_1','blue_2'])
        self.assertFalse(p.flight.opportunity_wait)
        self.assertFalse(p.flight.preventive_out)


if __name__=='__main__':unittest.main()
