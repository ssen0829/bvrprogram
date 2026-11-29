"""Contracts for complementary firing roles without weakening safety gates."""
import os
import unittest
os.environ['BVR_TEMPO_AGENT']=os.environ.get('BVR_ROLE_AGENT','releases/SkateGuard_v3_12_0/player.py')
from test_tempo86 import TempoChecks
from test_focus import base


class RoleChecks(TempoChecks):
    def test_aged_support_releases_uncovered_radar_opportunity(self):
        # Pressure role deliberately prefers the nearest legal radar target;
        # releasing fixed support need not switch to the uncovered farther jet.
        f=self.missile(20)
        self.assertIsNone(f._support_target('red_1'))
        c=f.plan_independent('red_1')
        self.assertEqual(int(c.maneuver),1)
        self.assertTrue(f.visible('red_1',c.target))
        self.assertTrue(f.shot_window('red_1')[0])

    def role_fixture(self,side):
        raw,obs=base.fixture(side)
        p=base.module.Player();p.reset(side=side,platforms=list(obs));p.step(obs)
        f=p.flight;f.time=100;f.cycle_shots.clear();f.last_shot.clear();f.missiles.clear()
        f.launch_reservations.clear();f.tactical_withdrawal.clear();f.evasive_targets.clear()
        # Position tracks exactly 60 km ahead of each friendly aircraft.
        from importlib import import_module
        geometry=import_module(type(f).__module__.split('.')[0]+'.geo')
        enemy='blue'if side=='red'else'red'
        for number in (1,2):
            pid=f'{side}_{number}';target=f'{enemy}_{number}';jet=f.jets[pid]
            jet.heading=90 if side=='red' else 270
            track=f.tracks[target]
            track.lat,track.lon=geometry.destination(jet.lat,jet.lon,jet.heading,60000)
            track.alt=jet.alt;track.heading=(jet.heading+180)%360;track.speed=0
            f.sort[pid]=target;f.launched[pid]=0;f._mem(pid).shot_time=-float('inf')
        return f

    def test_pressure_role_can_fire_while_cover_role_preserves_ammo(self):
        for side in ('red','blue'):
            with self.subTest(side=side):
                f=self.role_fixture(side)
                self.assertTrue(f.shot_window(side+'_1')[0])
                self.assertFalse(f.shot_window(side+'_2')[0])

    def test_pressure_role_never_fires_on_shared_only_track(self):
        f=self.role_fixture('red');f.jets['red_1'].track_names=()
        self.assertFalse(f.shot_window('red_1')[0])

    def test_pressure_role_does_not_override_terminal_missile_defense(self):
        f=self.role_fixture('red')
        f.defending['red_1']=(f.time+10,{})
        f.defense_reference['red_1']='blue_1'
        f.threats['red_1']=[dict(closure_mps=1000,range_m=15000,ttc_s=15)]
        self.assertFalse(f.shot_window('red_1')[0])
        c=f.commit('red_1',f.plan_independent('red_1'),'terminal-test')
        self.assertEqual(int(c.maneuver),5)


del TempoChecks
if __name__=='__main__':unittest.main()
