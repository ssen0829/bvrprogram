"""Contradicting observations must revise episode-local target classifications."""
import os
import unittest
os.environ['BVR_LEARNING_AGENT']=os.environ.get('BVR_REVISION_AGENT','releases/SkateGuard_v3_10_0/player.py')
from test_learning84 import LearningChecks


class RevisionChecks(LearningChecks):
    def test_new_enemy_launch_revokes_passive_response_memory(self):
        raw,obs,p,f=self.setup_probe();p.step(obs)
        self.assertIn('blue_1',f.evasive_targets)
        f.tactical_withdrawal['red_1']=('blue_1',f.time+35)
        raw['blue']['blue_1_fox3_1']=dict(entity_type='missile',is_alive=1,
            firing_platform='blue_1',target_platform_name='red_2',
            pos=dict(latitude=48.86,longitude=2.55,altitude=9000),
            vel=dict(vel_east=-1000,vel_north=0,vel_up=0))
        raw['time']+=1;p.step(obs)
        self.assertNotIn('blue_1',f.evasive_targets)
        self.assertNotIn('blue_1',f.response_evidence)
        self.assertNotIn('red_1',f.tactical_withdrawal)
        self.assertTrue(any(e['event']=='response_revised'for e in p.last_events))

    def test_different_enemy_launch_does_not_revoke_wrong_target(self):
        raw,obs,p,f=self.setup_probe();p.step(obs)
        raw['blue']['blue_2_fox3_1']=dict(entity_type='missile',is_alive=1,
            firing_platform='blue_2',target_platform_name='red_2',
            pos=dict(latitude=48.86,longitude=2.55,altitude=9000),
            vel=dict(vel_east=-1000,vel_north=0,vel_up=0))
        raw['time']+=1;p.step(obs)
        self.assertIn('blue_1',f.evasive_targets)


if __name__=='__main__':unittest.main()
