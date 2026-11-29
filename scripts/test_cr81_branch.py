"""CR8.1 branch: pending coverage must prevent a third airborne/pending shot."""
import os
import unittest
from types import SimpleNamespace

os.environ['BVR_FOCUS_AGENT']=os.environ.get('BVR_CR81_AGENT','experiments/cr81branch/guard81/player.py')
from test_focus import FocusChecks


class CR81BranchChecks(FocusChecks):
    def test_pending_request_prevents_third_shot_before_telemetry(self):
        _,_,_,f=self.ready()
        f.missiles['actual']=SimpleNamespace(alive=True,target='blue_1',shooter='red_1',launch_time=f.time-20,pitbull=True)
        f.record_shot('red_1','blue_1');f.sort['red_2']='blue_1'
        self.assertEqual(f.in_air_on('blue_1'),2)
        self.assertFalse(f.shot_window('red_2')[0])

    def test_confirmation_replaces_reservation_without_double_count(self):
        raw,obs,p,f=self.ready();f.record_shot('red_1','blue_1')
        raw['red']['red_1_fox3_1']=dict(entity_type='missile',firing_platform='red_1',target_platform_name='blue_1',is_alive=1,
            time_since_creation=1,active_track_count=0,pos=dict(latitude=48.83,longitude=2.1,altitude=9000))
        raw['time']+=1;p.step(obs)
        self.assertNotIn('red_1',f.launch_reservations)
        self.assertEqual(f.in_air_on('blue_1'),1)

    def test_expired_request_and_episode_reset_release_reservations(self):
        raw,obs,p,f=self.ready();f.record_shot('red_1','blue_1')
        raw['time']+=7;p.step(obs)
        self.assertNotIn('red_1',f.launch_reservations)
        f.record_shot('red_2','blue_2');p.reset(side='blue')
        self.assertEqual(p.flight.launch_reservations,{})


if __name__=='__main__':unittest.main()
