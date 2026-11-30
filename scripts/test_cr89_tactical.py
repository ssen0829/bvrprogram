"""Targeted tactical regressions. CR8.8 fails the boundary repro."""
import importlib.util
import os
from pathlib import Path
from types import SimpleNamespace
import unittest
os.environ['BVR_TEST_AGENT']='releases/SkateGuard_v3_16_0/player.py'
from test_agent import fixture

ROOT=Path(__file__).resolve().parents[1]

def flight(branch):
    path=ROOT/'experiments/cr89'/branch/'player.py'
    spec=importlib.util.spec_from_file_location('trial_'+branch,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    raw,obs=fixture();p=module.Player();p.reset(side='red',platforms=list(obs));p.step(obs)
    f=p.flight;f.missiles.clear();f.launch_reservations.clear()
    for mem in f.memory.values():mem.shot_time=-float('inf')
    return f,module._core

class TacticalChecks(unittest.TestCase):
    def boundary(self):
        f,c=flight('boundary');pid='red_1'
        f.defending[pid]=(f.time+10,{})
        f.defense_reference[pid]='blue_1';f.threats[pid]=[]
        f._room=lambda jet,heading,speed: 5 if 260<heading%360<280 else 100
        return f,c,pid

    def test_cached_defense_uses_lateral_escape_before_boundary(self):
        f,c,pid=self.boundary()
        choice=c.Choice(c.flight._M.FAST_APPROACH,target='blue_1')
        result=f.commit(pid,choice,'regression')
        self.assertEqual(int(result.maneuver),4)
        self.assertIn('boundary escape',result.reason)

    def test_terminal_threat_preserves_immediate_extend(self):
        f,c,pid=self.boundary()
        f.threats[pid]=[dict(closure_mps=900,range_m=24000,ttc_s=26)]
        result=f.commit(pid,c.Choice(c.flight._M.FAST_APPROACH,target='blue_1'),'regression')
        self.assertEqual(int(result.maneuver),5)

    def terminal(self,age=40,distance=25000):
        f,c=flight('terminal');track=f.tracks['blue_1']
        from math import cos,radians
        f.missiles['own']=SimpleNamespace(name='own',alive=True,shooter='red_1',
            target='blue_1',pitbull=False,launch_time=f.time-age)
        f.raw['red']['own']=dict(pos=dict(latitude=track.lat,
            longitude=track.lon-distance/(111320*cos(radians(track.lat)))))
        return f

    def test_nonterminal_missile_can_receive_support_after_35_seconds(self):
        f=self.terminal();self.assertEqual(f._support_target('red_1'),'blue_1')

    def test_seeker_range_releases_support_even_before_35_seconds(self):
        f=self.terminal(age=20,distance=14000)
        self.assertIsNone(f._support_target('red_1'))

    def test_stale_position_uses_bounded_time_fallback(self):
        f=self.terminal();f.raw['red'].pop('own')
        self.assertIsNone(f._support_target('red_1'))

    def test_observed_active_seeker_releases_support(self):
        f=self.terminal();f.missiles['own'].pitbull=True
        self.assertIsNone(f._support_target('red_1'))

    def notch(self):
        f,c=flight('notch');pid='red_1'
        f.defending[pid]=(f.time+10,{})
        f.defense_reference[pid]='blue_1'
        f.threats[pid]=[dict(closure_mps=900,range_m=50000,ttc_s=55)]
        return f,c,pid

    def test_far_threat_uses_lateral_defense(self):
        f,c,pid=self.notch()
        result=f.commit(pid,c.Choice(c.flight._M.FAST_APPROACH,target='blue_1'),'regression')
        self.assertEqual(int(result.maneuver),4)

    def test_terminal_escape_does_not_switch_back_to_beam(self):
        f,c,pid=self.notch();t=f.threats[pid][0];t['range_m']=34000
        choice=c.Choice(c.flight._M.FAST_APPROACH,target='blue_1')
        self.assertEqual(int(f.commit(pid,choice,'regression').maneuver),5)
        t['range_m']=50000
        self.assertEqual(int(f.commit(pid,choice,'regression').maneuver),5)
        f.reset();self.assertFalse(f.terminal_escape)

    def energy(self):
        f,c=flight('energy');pid='red_1';track=f.tracks['blue_1']
        from math import cos,radians
        jet=f.jets[pid];track.lat=jet.lat
        track.lon=jet.lon+60000/(111320*cos(radians(jet.lat)))
        track.heading=270;jet.heading=90;jet.speed=310
        f.launched[pid]=1;f.last_shot.clear();f.cycle_shots.clear()
        return f,pid,track

    def test_low_altitude_60km_followup_waits_for_better_energy(self):
        f,pid,track=self.energy();f.jets[pid].alt=4000
        self.assertFalse(f._candidate_gate(pid,track)[0])

    def test_high_fast_shooter_retains_60km_opportunity(self):
        f,pid,track=self.energy();f.jets[pid].alt=9000
        self.assertTrue(f._candidate_gate(pid,track)[0])

if __name__=='__main__':unittest.main()
