"""Verify CR8.1 first two shots retain their envelope, reserving the last two."""
import math
import os
import unittest

os.environ['BVR_CR81_AGENT']=os.environ.get('BVR_CR81_ECONOMY_AGENT','experiments/cr81branch/economy81/player.py')
from test_cr81_branch import CR81BranchChecks


class EconomyChecks(CR81BranchChecks):
    def window(self,range_m,launched,left):
        _,_,_,f=self.ready();pid='red_1';t=f.tracks['blue_1'];j=f.jets[pid]
        t.lat=j.lat;t.lon=j.lon+range_m/(111320*math.cos(math.radians(j.lat)));t.heading=270
        f.launched[pid]=launched;j.missiles_left=left
        return f.shot_window(pid)[0]

    def test_initial_and_second_shot_keep_cr81_envelopes(self):
        self.assertTrue(self.window(60000,0,4))
        self.assertTrue(self.window(52000,1,3))

    def test_last_two_rounds_wait_for_closer_opportunity(self):
        self.assertFalse(self.window(51000,2,2))
        self.assertFalse(self.window(51000,3,1))
        self.assertTrue(self.window(46000,2,2))
        self.assertTrue(self.window(46000,3,1))


if __name__=='__main__':unittest.main()
