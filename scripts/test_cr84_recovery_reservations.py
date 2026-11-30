"""Preserve launch reservations and counterfire with deliberate opening change."""
import os
import unittest
os.environ['BVR_CR83_AGENT']=os.environ.get('BVR_RECOVERY_AGENT','experiments/cr84recovery/opening0/player.py')
from test_cr83 import CR83Checks

class RecoveryReservationChecks(CR83Checks):
    def test_only_second_ship_offsets_during_opening(self):
        # Original expectation required the deliberately removed offset.
        raw,obs,p,f=self.ready();f.time=10
        self.assertNotEqual(int(f.plan_independent('red_1').maneuver),2)
        self.assertNotEqual(int(f.plan_independent('red_2').maneuver),2)

del CR83Checks
if __name__=='__main__':unittest.main()
