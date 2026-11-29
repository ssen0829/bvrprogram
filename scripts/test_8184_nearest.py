"""Check final nearest-policy geometry, original support and inherited guards."""
import math
import os
import unittest
from types import SimpleNamespace
os.environ['BVR_REVISION_AGENT']=os.environ.get('BVR_8184_AGENT','experiments/merge8184/nearest8184/player.py')
from test_revision85 import RevisionChecks


class NearestMergeChecks(RevisionChecks):
    def set_distance(self,f,target,metres):
        j=f.jets['red_1'];t=f.tracks[target];t.lat=j.lat
        t.lon=j.lon+metres/(111320*math.cos(math.radians(j.lat)));t.heading=270

    def test_nearest_eligible_target_keeps_geometry_even_when_covered_once(self):
        _,_,_,f=self.ready();self.set_distance(f,'blue_1',40000);self.set_distance(f,'blue_2',43000)
        f.missiles['mate']=SimpleNamespace(alive=True,target='blue_1',shooter='red_2',launch_time=f.time-50,pitbull=True)
        f._choose_attack_target('red_1');self.assertEqual(f.sort['red_1'],'blue_1')

    def test_covered_twice_still_switches_to_legal_other_target(self):
        _,_,_,f=self.ready();self.set_distance(f,'blue_1',40000);self.set_distance(f,'blue_2',43000)
        for n in ('a','b'):f.missiles[n]=SimpleNamespace(alive=True,target='blue_1',shooter='red_2',launch_time=f.time-50,pitbull=True)
        f._choose_attack_target('red_1');self.assertEqual(f.sort['red_1'],'blue_2')

    def test_first_follow_windows_preserve_cr81(self):
        _,_,_,f=self.ready();self.set_distance(f,'blue_1',60000)
        self.assertTrue(f.shot_window('red_1')[0])
        f.launched['red_1']=1;self.assertFalse(f.shot_window('red_1')[0])
        self.set_distance(f,'blue_1',52000);self.assertTrue(f.shot_window('red_1')[0])

    def test_cr84_support_does_not_release_at_18_seconds(self):
        _,_,_,f=self.ready();f.sort['red_1']='blue_2'
        f.missiles['own']=SimpleNamespace(alive=True,target='blue_1',shooter='red_1',launch_time=f.time-25,pitbull=False)
        self.assertEqual(f.plan_independent('red_1').target,'blue_1')
        f.missiles['own'].launch_time=f.time-36
        self.assertIsNone(f._support_target('red_1'))


if __name__=='__main__':unittest.main()
