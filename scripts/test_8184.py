"""Bounded geometry/coverage trade-off and inherited radar/defense regressions."""
import math
import os
import unittest
from types import SimpleNamespace
os.environ['BVR_REVISION_AGENT']=os.environ.get('BVR_8184_AGENT','experiments/merge8184/balanced8184/player.py')
from test_revision85 import RevisionChecks


class MergeChecks(RevisionChecks):
    def scene(self,near=40000,far=43000):
        _,_,_,f=self.ready();pid='red_1';j=f.jets[pid]
        for target,distance in [('blue_1',near),('blue_2',far)]:
            t=f.tracks[target];t.lat=j.lat;t.lon=j.lon+distance/(111320*math.cos(math.radians(j.lat)));t.heading=270
        f.missiles['covered']=SimpleNamespace(alive=True,target='blue_1',shooter='red_2',launch_time=f.time-50,pitbull=True)
        return f

    def test_coverage_can_choose_nearly_equivalent_geometry(self):
        f=self.scene();f._choose_attack_target('red_1')
        self.assertEqual(f.sort['red_1'],'blue_2')

    def test_coverage_cannot_pull_shooter_to_far_target(self):
        f=self.scene(far=47000);f._choose_attack_target('red_1')
        self.assertEqual(f.sort['red_1'],'blue_1')

    def test_first_and_follow_retain_cr81_window(self):
        f=self.scene(near=60000,far=70000);f.missiles.clear();f.sort['red_1']='blue_1'
        self.assertTrue(f.shot_window('red_1')[0])
        f=self.scene(near=52000,far=70000);f.missiles.clear();f.sort['red_1']='blue_1';f.launched['red_1']=1
        self.assertTrue(f.shot_window('red_1')[0])

    def test_recent_actual_missile_still_has_35_second_support(self):
        f=self.scene();f.missiles.clear();f.sort['red_1']='blue_2'
        f.missiles['own']=SimpleNamespace(alive=True,target='blue_1',shooter='red_1',launch_time=f.time-25,pitbull=False)
        self.assertEqual(f._support_target('red_1'),'blue_1')
        self.assertEqual(f.plan_independent('red_1').target,'blue_1')


if __name__=='__main__':unittest.main()
