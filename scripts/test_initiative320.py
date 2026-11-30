"""Regressions for first-shot initiative without widening every weapon gate."""
import importlib.util
import math
import os
from pathlib import Path
import unittest
from test_agent import fixture
ROOT=Path(__file__).resolve().parents[1]
PATH=ROOT/os.environ.get('BVR_INITIATIVE_AGENT','experiments/initiative320/teamheadon/player.py')
spec=importlib.util.spec_from_file_location('initiative320_tested',PATH)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class InitiativeChecks(unittest.TestCase):
    def ready(self,side='red',distance=60000):
        raw,obs=fixture(side);enemy='blue'if side=='red'else'red'
        p=module.Player();p.reset(side=side,platforms=list(obs));p.step(obs);f=p.flight
        f.cycle_shots.clear();f.missiles.clear();f.last_shot.clear();f.launch_reservations.clear()
        f.retry_after.clear();f.launched.clear();f.evasive_targets.clear()
        if hasattr(f,'opening_probe'):
            f.opening_probe=None;f.opening_profile_locked=False;f.opening_headon=False
        for m in f.memory.values():m.shot_time=-math.inf
        pid=side+'_1';target=enemy+'_1';f.sort[pid]=target
        j=f.jets[pid];t=f.tracks[target]
        geo=next(c.range_to.__globals__['geo'] for c in type(f).__mro__ if 'range_to' in c.__dict__)
        t.lat,t.lon=geo.destination(j.lat,j.lon,90,distance)
        t.alt=j.alt;t.heading=270;t.speed=0;t.time=f.time
        return p,f,pid,t

    def test_first_hot_shot_60km_on_both_sides(self):
        for side in('red','blue'):
            with self.subTest(side=side):
                _,f,pid,_=self.ready(side)
                self.assertTrue(f.shot_window(pid)[0])

    def test_first_hot_shot_outside_62km_is_rejected(self):
        _,f,pid,_=self.ready(distance=63000)
        self.assertFalse(f.shot_window(pid)[0])

    def test_followup_range_stays_48km(self):
        _,f,pid,_=self.ready(distance=50000);f.launched[pid]=1
        self.assertFalse(f.shot_window(pid)[0])

    def test_cold_target_cannot_use_long_first_shot(self):
        _,f,pid,t=self.ready();t.heading=90
        self.assertFalse(f.shot_window(pid)[0])

    def test_launch_pending_still_blocks(self):
        _,f,pid,t=self.ready();f.record_shot(pid,t.name)
        self.assertFalse(f.shot_window(pid)[0])

    def test_terminal_defense_still_blocks(self):
        _,f,pid,t=self.ready(distance=40000)
        f.defending[pid]=(f.time+10,{})
        f.defense_reference[pid]=t.name
        f.threats[pid]=[dict(closure_mps=1000,range_m=15000,ttc_s=15)]
        self.assertFalse(f.shot_window(pid)[0])

    def test_off_radar_long_shot_is_rejected(self):
        _,f,pid,_=self.ready();f.jets[pid].track_names=()
        self.assertFalse(f.shot_window(pid)[0])

    def test_oblique_opening_keeps_parent_range(self):
        _,f,pid,t=self.ready();t.heading=240
        self.assertFalse(f.shot_window(pid)[0])

    def test_confirmed_headon_profile_can_help_unfired_wingman(self):
        for side in('red','blue'):
            _,f,pid,t=self.ready(side);f.opening_headon=True;f.opening_profile_locked=True
            mate=f.mate(pid);f.launched[mate]=1;t.heading=240
            self.assertTrue(f.shot_window(pid)[0])

    def test_unconfirmed_profile_cannot_help_wingman(self):
        _,f,pid,t=self.ready();mate=f.mate(pid);f.launched[mate]=1
        f.opening_probe=(mate,t.name,f.time,0);t.heading=240
        self.assertFalse(f.shot_window(pid)[0])

    def test_oblique_profile_cannot_help_wingman(self):
        _,f,pid,t=self.ready();f.opening_profile_locked=True;f.opening_headon=False
        f.launched[f.mate(pid)]=1;t.heading=240
        self.assertFalse(f.shot_window(pid)[0])

    def test_confirmed_profile_is_reset_between_sides(self):
        p,f,_,_=self.ready();f.opening_headon=True;f.opening_profile_locked=True
        p.reset(side='blue')
        self.assertFalse(p.flight.opening_headon)
        self.assertFalse(p.flight.opening_profile_locked)
        self.assertIsNone(p.flight.opening_probe)

    def test_no_learning_from_a_failed_first_launch(self):
        p,f,pid,t=self.ready();f.record_shot(pid,t.name)
        raw,_=fixture();raw['time']=f.time+f.cfg.launch_settle_s+1
        f.update(raw,p.step_index)
        self.assertFalse(f.opening_profile_locked)
        self.assertFalse(f.opening_headon)
        self.assertIsNone(f.opening_probe)

    def test_missile_confirmation_locks_observed_geometry(self):
        p,f,pid,t=self.ready();f.record_shot(pid,t.name)
        raw,_=fixture();raw['time']=f.time+1
        raw['red']['red_1_fox3_1']=dict(entity_type='missile',is_alive=1,
            firing_platform=pid,target_platform_name=t.name,time_since_creation=1,active_track_count=0)
        f.update(raw,p.step_index)
        self.assertTrue(f.opening_profile_locked)
        self.assertTrue(f.opening_headon)
        self.assertIsNone(f.opening_probe)


if __name__=='__main__':unittest.main()
