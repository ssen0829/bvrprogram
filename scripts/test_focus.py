"""Behavioral checks for own-radar opportunity selection and bounded follow-ups."""
import os
import unittest
from types import SimpleNamespace
os.environ['BVR_TEST_AGENT']=os.environ.get('BVR_FOCUS_AGENT','releases/SkateGuard_v3_6_0/player.py')
import test_agent as base


class FocusChecks(unittest.TestCase):
    def ready(self):
        raw,obs=base.fixture();p=base.module.Player();p.reset(side='red',platforms=list(obs));p.step(obs)
        f=p.flight;f.cycle_shots.clear();f.last_shot.clear();f.missiles.clear()
        if hasattr(f,'launch_reservations'):f.launch_reservations.clear()
        for mem in f.memory.values():mem.shot_time=-float('inf')
        f.sort.update(red_1='blue_1',red_2='blue_2')
        for t in f.tracks.values():t.speed=0
        return raw,obs,p,f

    def test_legal_near_target_not_blocked_by_nominal_lane(self):
        _,_,_,f=self.ready()
        f.tracks['blue_1'].lon=2.94;f.tracks['blue_2'].lon=2.69
        f._choose_attack_target('red_1')
        self.assertEqual(f.sort['red_1'],'blue_2')
        self.assertTrue(f.shot_window('red_1')[0])

    def test_short_interval_only_inside_close_envelope(self):
        _,_,_,f=self.ready();t=f.tracks['blue_1'];t.lon=2.5
        f.launched['red_1']=1;f.last_shot['red_1',t.name]=f.time-20
        self.assertTrue(f.shot_window('red_1')[0])
        t.lon=2.69
        self.assertFalse(f.shot_window('red_1')[0])

    def test_pending_request_still_blocks_repeat(self):
        _,_,_,f=self.ready();f.record_shot('red_1','blue_1')
        self.assertFalse(f.shot_window('red_1')[0])

    def test_two_confirmed_airborne_missiles_block_third(self):
        _,_,_,f=self.ready()
        for i in range(2):f.missiles[str(i)]=SimpleNamespace(alive=True,target='blue_1')
        self.assertFalse(f.shot_window('red_1')[0])

    def test_single_airborne_missile_does_not_block_second(self):
        _,_,_,f=self.ready()
        f.missiles['mate']=SimpleNamespace(alive=True,target='blue_1')
        self.assertTrue(f.shot_window('red_1')[0])

    def test_last_round_can_use_legal_46km_window(self):
        _,_,_,f=self.ready();f.tracks['blue_1'].lon=2.63
        f.jets['red_1'].missiles_left=1
        self.assertGreater(f.range_to('red_1',f.tracks['blue_1']),45000)
        self.assertTrue(f.shot_window('red_1')[0])

    def test_own_radar_required_even_with_shared_track(self):
        _,_,_,f=self.ready();f.jets['red_1'].track_names=()
        self.assertFalse(f.shot_window('red_1')[0])

    def test_support_uses_actual_missile_target(self):
        _,_,_,f=self.ready();f.sort['red_1']='blue_2'
        f.missiles['own']=SimpleNamespace(alive=True,shooter='red_1',target='blue_1',
                                        pitbull=False,launch_time=f.time-10)
        self.assertEqual(f.plan_independent('red_1').target,'blue_1')


if __name__=='__main__':unittest.main()
