"""Evidence-gated role selection, fresh own radar, contradiction and reset checks."""
import math
import os
import unittest

os.environ['BVR_TEMPO_AGENT']=os.environ.get('BVR_OBSERVED_AGENT','experiments/reply88/opening_pressure/player.py')
from test_tempo86 import TempoChecks
from test_focus import base


class ObservedPressureChecks(TempoChecks):
    def set_range(self,f,pid,target,metres):
        t=f.tracks[target];j=f.jets[pid];t.lat=j.lat
        t.lon=j.lon+metres/(111320*math.cos(math.radians(j.lat)));t.heading=270;t.speed=300

    def test_no_evidence_preserves_normal_first_shot_gate(self):
        _,_,_,f=self.ready();self.set_range(f,'red_1','blue_1',60000)
        self.assertFalse(f.pressure_role('red_1'))
        self.assertFalse(f.shot_window('red_1')[0])

    def test_observed_close_launch_enables_lead_role_only(self):
        _,_,_,f=self.ready();f.launch_profiles={'blue_2':dict(range_m=55000)}
        for pid in ('red_1','red_2'):
            target=f.sort[pid];self.set_range(f,pid,target,60000)
            self.assertEqual(f.shot_window(pid)[0],pid.endswith('_1'))

    def test_observed_long_launch_revokes_pressure_role(self):
        _,_,_,f=self.ready();f.launch_profiles['blue_2']=dict(range_m=55000)
        self.assertTrue(f.pressure_role('red_1'))
        f.launch_profiles['blue_1']=dict(range_m=61000)
        self.assertFalse(f.pressure_role('red_1'))

    def feed(self,age=1,radar=True,start=None):
        raw,obs=base.fixture()
        for snap in raw['red'].values():
            for target in snap['targets'].values():target['target_longitude']=2.75
        if not radar:raw['red']['red_1']['targets']={}
        raw['blue']['shot']=dict(entity_type='missile',firing_platform='blue_1',
            target_platform_name='red_1',time_since_creation=age,is_alive=1,
            pos=dict(latitude=48.83,longitude=2.7,altitude=9000),
            vel=dict(vel_east=-500,vel_north=0,vel_up=0))
        p=base.module.Player();p.reset(side='red',platforms=list(obs))
        if start is not None:p.flight.first_exchange_time=start
        p.step(obs)
        return raw,obs,p,p.flight

    def test_fresh_radar_launch_profile_is_recorded_once(self):
        raw,obs,p,f=self.feed();self.assertIn('blue_1',f.launch_profiles)
        self.assertTrue(f.pressure_role('red_1'));saved=dict(f.launch_profiles['blue_1'])
        raw['time']+=1;raw['blue']['shot']['time_since_creation']=2;p.step(obs)
        self.assertEqual(f.launch_profiles['blue_1'],saved)
        count=len(f.events);f.update(raw,f.step_index);self.assertEqual(len(f.events),count)

    def test_late_or_unknown_age_does_not_invent_launch_range(self):
        for age in (20,None):
            with self.subTest(age=age):
                _,_,_,f=self.feed(age=age);self.assertEqual(f.launch_profiles,{})

    def test_victim_own_radar_is_required_for_profile(self):
        _,_,_,f=self.feed(radar=False)
        self.assertEqual(f.launch_profiles,{})

    def test_late_retaliation_cannot_reclassify_opening(self):
        _,_,_,f=self.feed(start=0)
        self.assertEqual(f.launch_profiles,{})

    def test_opening_launch_still_registers_before_window_closes(self):
        _,_,_,f=self.feed(start=50)
        self.assertIn('blue_1',f.launch_profiles)

    def test_profile_does_not_leak_across_reset(self):
        _,_,p,f=self.feed();self.assertTrue(f.launch_profiles)
        p.reset(side='blue')
        self.assertEqual(p.flight.launch_profiles,{})
        self.assertEqual(p.flight.profile_missiles_seen,set())
        self.assertIsNone(p.flight.first_exchange_time)


if __name__=='__main__':unittest.main()
