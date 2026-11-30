"""Allow hot follow-ups while retaining cold/aspect/radar and coverage gates."""
import os
import unittest
os.environ['BVR_8184_AGENT']=os.environ.get('BVR_FOLLOW62_AGENT','experiments/cr88/follow62/player.py')
from test_8184_nearest import NearestMergeChecks


class FollowChecks(NearestMergeChecks):
    def test_first_follow_windows_preserve_cr81(self):
        # Deliberate policy change: hot follow-up reaches 62km, not the old 54km.
        _,_,_,f=self.ready();self.set_distance(f,'blue_1',60000)
        self.assertTrue(f.shot_window('red_1')[0]);f.launched['red_1']=1
        self.assertTrue(f.shot_window('red_1')[0])
        self.set_distance(f,'blue_1',63000);self.assertFalse(f.shot_window('red_1')[0])

    def test_hot_followup_60km_legal_without_pending_or_coverage(self):
        _,_,_,f=self.ready();self.set_distance(f,'blue_1',60000);f.launched['red_1']=1
        self.assertTrue(f.shot_window('red_1')[0])

    def test_cold_followup_does_not_inherit_long_range(self):
        _,_,_,f=self.ready();self.set_distance(f,'blue_1',60000);f.launched['red_1']=1
        f.tracks['blue_1'].heading=90
        self.assertFalse(f.shot_window('red_1')[0])

    def test_crossing_followup_stays_inside_46km(self):
        _,_,_,f=self.ready();self.set_distance(f,'blue_1',50000);f.launched['red_1']=1
        f.tracks['blue_1'].heading=0
        self.assertFalse(f.shot_window('red_1')[0])

    def test_60km_followup_keeps_45_second_interval(self):
        _,_,_,f=self.ready();self.set_distance(f,'blue_1',60000);f.launched['red_1']=1
        f.last_shot['red_1','blue_1']=f.time-40
        self.assertFalse(f.shot_window('red_1')[0])
        f.last_shot['red_1','blue_1']=f.time-46
        self.assertTrue(f.shot_window('red_1')[0])


del NearestMergeChecks

if __name__=='__main__':unittest.main()
