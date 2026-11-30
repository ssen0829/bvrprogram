"""Support experiment must preserve near-threat and committed escape behavior."""
import os
import unittest
from types import SimpleNamespace
os.environ['BVR_8184_AGENT']=os.environ.get('BVR_SUPPORT_GUARD_AGENT','experiments/cr87review/supportguard87/player.py')
from test_8184_nearest import NearestMergeChecks


class SupportGuardChecks(NearestMergeChecks):
    def support_fixture(self):
        _,_,_,f=self.ready();pid='red_1'
        f.defending[pid]=(f.time+10,{})
        f.defense_reference[pid]='blue_1'
        f.threats[pid]=[dict(closure_mps=800,range_m=55000,ttc_s=65)]
        f.missiles['own']=SimpleNamespace(alive=True,shooter=pid,target='blue_1',pitbull=False,launch_time=f.time-10)
        return f,pid

    def test_far_threat_can_keep_actual_own_support(self):
        f,pid=self.support_fixture();self.assertTrue(f.can_support_before_escape(pid))

    def test_near_threat_forces_escape(self):
        f,pid=self.support_fixture();f.threats[pid][0]['range_m']=44000
        self.assertFalse(f.can_support_before_escape(pid))

    def test_short_ttc_forces_escape_even_far_away(self):
        f,pid=self.support_fixture();f.threats[pid][0]['ttc_s']=40
        self.assertFalse(f.can_support_before_escape(pid))

    def test_no_mid_turn_switch_back_to_support(self):
        f,pid=self.support_fixture();f.escape_committed.add(pid)
        self.assertFalse(f.can_support_before_escape(pid))

    def test_no_support_on_mate_missile_or_lost_radar(self):
        f,pid=self.support_fixture();f.missiles['own'].shooter='red_2'
        self.assertFalse(f.can_support_before_escape(pid))
        f.missiles['own'].shooter=pid;f.visible=lambda *args:False
        self.assertFalse(f.can_support_before_escape(pid))

    def test_escape_commit_is_cleared_between_episodes(self):
        f,pid=self.support_fixture();f.escape_committed.add(pid);f.reset()
        self.assertFalse(f.escape_committed)


if __name__=='__main__':unittest.main()
