"""Close-shot withdrawal is confirmed, bounded and episode-local."""
import os
import unittest
from types import SimpleNamespace
os.environ['BVR_8184_AGENT']=os.environ.get('BVR_SKATE_AGENT','experiments/cr88/close_skate/player.py')
from test_8184_nearest import NearestMergeChecks


class SkateChecks(NearestMergeChecks):
    def close_shot(self):
        _,_,_,f=self.ready();self.set_distance(f,'blue_1',44000)
        f.record_shot('red_1','blue_1');return f

    def test_confirmed_close_shot_skates(self):
        f=self.close_shot();f.missiles['own']=SimpleNamespace(shooter='red_1',target='blue_1',launch_time=f.time,alive=True,pitbull=False)
        self.assertEqual(f.plan_independent('red_1').reason,'confirmed close shot: bounded 25s skate')

    def test_failed_request_does_not_create_escape(self):
        f=self.close_shot();self.assertNotEqual(f.plan_independent('red_1').reason,'confirmed close shot: bounded 25s skate')

    def test_far_launch_keeps_normal_support(self):
        _,_,_,f=self.ready();f.close_shots.clear();self.set_distance(f,'blue_1',52000);f.record_shot('red_1','blue_1')
        self.assertNotIn('red_1',f.close_shots)

    def test_skate_expires_and_resets(self):
        f=self.close_shot();f.time+=26;f.plan_independent('red_1');self.assertNotIn('red_1',f.close_shots)
        f.close_shots['red_1']=('blue_1',f.time);f.reset();self.assertFalse(f.close_shots)


if __name__=='__main__':unittest.main()
