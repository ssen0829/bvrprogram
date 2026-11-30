"""Distinguish an ammunition hypothesis from an interface bug fix."""
import os
import unittest
os.environ['BVR_8184_AGENT']=os.environ.get('BVR_DISCIPLINE_AGENT','experiments/cr87review/reserve87/player.py')
from test_8184_nearest import NearestMergeChecks


class DisciplineChecks(NearestMergeChecks):
    def test_opening_pair_keeps_existing_envelope(self):
        _,_,_,f=self.ready();self.set_distance(f,'blue_1',52000)
        f.launched['red_1']=1
        self.assertTrue(f.shot_window('red_1')[0])

    def test_final_two_are_not_spent_at_52km(self):
        _,_,_,f=self.ready();self.set_distance(f,'blue_1',52000)
        f.launched['red_1']=2;f.missiles_left=lambda pid:2
        self.assertFalse(f.shot_window('red_1')[0])
        self.set_distance(f,'blue_1',44000)
        self.assertTrue(f.shot_window('red_1')[0])

    def test_close_shot_still_needs_radar(self):
        _,_,_,f=self.ready();self.set_distance(f,'blue_1',44000)
        f.launched['red_1']=2;f.missiles_left=lambda pid:2
        f.visible=lambda *args:False
        self.assertFalse(f.shot_window('red_1')[0])


if __name__=='__main__':unittest.main()
