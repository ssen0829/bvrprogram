"""Ensure optional extended support never replaces missile defense or stale radar."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from test_agent import fixture
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('support321_tested',ROOT/'experiments/reply321/support/player.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class SupportChecks(unittest.TestCase):
    def ready(self,side='red'):
        raw,obs=fixture(side);p=module.Player();p.reset(side=side,platforms=list(obs));p.step(obs)
        f=p.flight;pid=side+'_1';target=('blue'if side=='red'else'red')+'_1'
        f.time=150;f.defending.clear();f.missiles.clear();f.evasive_targets.clear()
        t=f.tracks[target];t.time=f.time;t.speed=0;t.heading=270;t.lon=2.63
        m=SimpleNamespace(alive=True,shooter=pid,target=target,pitbull=False,launch_time=110)
        f.missiles['test']=m
        return f,pid,target,t,m

    def test_hot_target_receives_40s_support_both_sides(self):
        for side in('red','blue'):
            f,pid,target,_,_=self.ready(side);self.assertEqual(f._support_target(pid),target)

    def test_cold_target_does_not_extend_support(self):
        f,pid,_,t,_=self.ready();t.heading=90
        self.assertIsNone(f._support_target(pid))

    def test_no_own_radar(self):
        f,pid,_,_,_=self.ready();f.jets[pid].track_names=()
        self.assertIsNone(f._support_target(pid))

    def test_coasted_track_is_not_extended(self):
        f,pid,_,t,_=self.ready();t.time=f.time-1
        self.assertIsNone(f._support_target(pid))

    def test_expired_missile_is_not_supported(self):
        f,pid,_,_,m=self.ready();m.alive=False
        self.assertIsNone(f._support_target(pid))

    def test_autonomous_missile_needs_no_extra_support(self):
        f,pid,_,_,m=self.ready();m.pitbull=True
        self.assertIsNone(f._support_target(pid))

    def test_defense_prevents_extended_support(self):
        f,pid,_,_,_=self.ready();f.defending[pid]=(160,{})
        self.assertIsNone(f._support_target(pid))

    def test_support_deadline_48s(self):
        f,pid,_,_,m=self.ready();m.launch_time=f.time-48
        self.assertIsNone(f._support_target(pid))

    def test_dead_target_is_not_supported(self):
        f,pid,target,_,_=self.ready();f.kills.add(target)
        self.assertIsNone(f._support_target(pid))


if __name__=='__main__':unittest.main()
