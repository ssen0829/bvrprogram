"""Defense trigger changes must retain urgent escape, raw threat and reset guards."""
import os
import unittest
os.environ['BVR_8184_AGENT']=os.environ.get('BVR_DEFENSE48_AGENT','experiments/cr88/defense48/player.py')
from test_8184_nearest import NearestMergeChecks


class Defense48Checks(NearestMergeChecks):
    def incoming_fixture(self,distance):
        import math
        raw,obs,p,f=self.ready()
        jet=raw['red']['red_1'];lat=jet['pos']['latitude'];lon=jet['pos']['longitude']
        raw['blue']['blue_1_fox3_1']=dict(entity_type='missile',is_alive=1,
            firing_platform='blue_1',target_platform_name='red_1',time_since_creation=1,
            pos=dict(latitude=lat,longitude=lon+distance/(111320*math.cos(math.radians(lat))),altitude=9000),
            vel=dict(vel_east=-300,vel_north=0,vel_up=0),speed=300)
        raw['time']+=1;p.step(obs)
        return raw,obs,p,f

    def test_distant_slow_closure_does_not_force_early_escape(self):
        _,_,_,f=self.incoming_fixture(55000)
        self.assertNotIn('red_1',f.defending)

    def test_48km_crossing_still_forces_escape(self):
        _,_,_,f=self.incoming_fixture(47000)
        self.assertIn('red_1',f.defending)
        d=next(d for d in f.decisions if d['pid']=='red_1')if f.decisions else None
        # Player drains decisions, so inspect committed state as well.
        self.assertEqual(f._mem('red_1').choice.maneuver.name,'EXTEND')

    def test_short_ttc_forces_escape_even_at_long_range(self):
        raw,obs,p,f=self.incoming_fixture(55000)
        raw['blue']['blue_1_fox3_1']['vel']['vel_east']=-1500
        raw['time']+=1;p.step(obs)
        self.assertIn('red_1',f.defending)

    def test_near_missile_overrides_support(self):
        _,_,_,f=self.incoming_fixture(15000)
        self.assertIn('red_1',f.defending)
        self.assertEqual(f._mem('red_1').choice.maneuver.name,'EXTEND')
        self.assertFalse(f.shot_window('red_1')[0])

    def test_reset_clears_threat_hold_and_escape_reference(self):
        _,_,_,f=self.incoming_fixture(15000);f.reset()
        self.assertFalse(f.defending);self.assertFalse(f.threats);self.assertFalse(f.defense_reference)


if __name__=='__main__':unittest.main()
