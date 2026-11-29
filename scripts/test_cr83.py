"""Regressions for launch reservations and defensive reference-safe weapons."""
import os
import unittest
from types import SimpleNamespace

os.environ['BVR_FOCUS_AGENT']=os.environ.get('BVR_CR83_AGENT','releases/SkateGuard_v3_8_0/player.py')
from test_focus import FocusChecks


class CR83Checks(FocusChecks):
    def test_pending_mate_request_counts_toward_coverage(self):
        _,_,_,f=self.ready()
        f.missiles['confirmed']=SimpleNamespace(alive=True,target='blue_1',shooter='red_2',
            launch_time=f.time-20,pitbull=True)
        f.record_shot('red_2','blue_1')
        self.assertEqual(f.in_air_on('blue_1'),2)
        self.assertFalse(f.shot_window('red_1')[0])

    def test_same_frame_two_requests_leave_no_room_for_third(self):
        _,_,_,f=self.ready()
        f.record_shot('red_1','blue_1');f.record_shot('red_2','blue_1')
        self.assertEqual(f.in_air_on('blue_1'),2)

    def test_confirmation_does_not_double_count_reservation(self):
        _,_,_,f=self.ready();f.record_shot('red_2','blue_1')
        f.missiles['confirmed']=SimpleNamespace(alive=True,target='blue_1',shooter='red_2',
            launch_time=f.time,pitbull=False)
        f._settle_reservations()
        self.assertEqual(f.in_air_on('blue_1'),1)
        self.assertNotIn('red_2',f.launch_reservations)

    def test_failed_request_releases_reservation_after_settlement(self):
        _,_,_,f=self.ready();f.record_shot('red_2','blue_1')
        f.time+=f.cfg.launch_settle_s;f._settle_reservations()
        self.assertEqual(f.in_air_on('blue_1'),0)

    def test_reset_clears_reservations(self):
        _,_,_,f=self.ready();f.record_shot('red_1','blue_1');f.reset()
        self.assertEqual(f.launch_reservations,{})

    def defense(self):
        _,_,_,f=self.ready()
        f.defending['red_1']=(f.time+10,{})
        f.defense_reference['red_1']='blue_1'
        f.threats['red_1']=[dict(closure_mps=600,range_m=40000,ttc_s=66)]
        return f

    def test_early_defensive_shot_keeps_same_reference(self):
        f=self.defense()
        self.assertTrue(f.shot_window('red_1')[0])
        choice=f.plan_independent('red_1')
        committed=f.commit('red_1',choice,'test')
        self.assertEqual(committed.target,f.sort['red_1'])
        self.assertEqual(int(committed.maneuver),5)

    def test_defensive_launch_cannot_change_escape_reference(self):
        f=self.defense();f.sort['red_1']='blue_2'
        self.assertFalse(f.shot_window('red_1')[0])

    def test_urgent_missile_blocks_defensive_launch(self):
        f=self.defense();f.threats['red_1'][0]['ttc_s']=10
        self.assertFalse(f.shot_window('red_1')[0])

    def test_only_second_ship_offsets_during_opening(self):
        _,_,_,f=self.ready();f.time=10
        self.assertEqual(int(f.plan_independent('red_2').maneuver),2)
        self.assertEqual(int(f.plan_independent('red_1').maneuver),1)

    def test_opening_offset_ends_at_35_seconds(self):
        _,_,_,f=self.ready();f.time=35
        self.assertEqual(int(f.plan_independent('red_2').maneuver),1)

    def test_opening_cannot_override_incoming_defense(self):
        f=self.defense();f.time=10
        f.defending['red_2']=(f.time+10,{})
        f.defense_reference['red_2']='blue_2'
        choice=f.plan_independent('red_2')
        actual=f.commit('red_2',choice,'opening-regression')
        self.assertEqual(int(actual.maneuver),5)


if __name__=='__main__':unittest.main()
