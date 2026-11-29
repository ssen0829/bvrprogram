"""Check bounded initial counter-fire without overriding escape or radar legality."""
import math
import os
import unittest

os.environ['BVR_TEMPO_AGENT']=os.environ.get('BVR_REPLY_AGENT','experiments/reply88/replyfar/player.py')
from test_tempo86 import TempoChecks
from test_focus import base


class ReplyChecks(TempoChecks):
    def replying(self, side='red'):
        raw,obs=base.fixture(side);p=base.module.Player();p.reset(side=side,platforms=list(obs));p.step(obs)
        f=p.flight;pid=side+'_1';enemy=('blue'if side=='red'else'red')+'_1'
        f.missiles.clear();f.launch_reservations.clear();f.cycle_shots.clear();f.last_shot.clear();f.launched.clear()
        for mem in f.memory.values():mem.shot_time=-math.inf
        t=f.tracks[enemy];jet=f.jets[pid];t.lat=jet.lat;t.lon=jet.lon+62000/(111320*math.cos(math.radians(jet.lat)))
        t.heading=270;t.speed=300;f.sort[pid]=enemy
        threat=dict(name='incoming',shooter=enemy,range_m=50000,closure_mps=1000,ttc_s=50)
        f.threats[pid]=[threat];f.defending[pid]=(f.time+10,threat);f.defense_reference[pid]=enemy
        return p,f,pid,enemy

    def test_initial_reply_keeps_escape_on_both_sides(self):
        for side in ('red','blue'):
            with self.subTest(side=side):
                _,f,pid,target=self.replying(side)
                self.assertTrue(f.shot_window(pid)[0])
                choice=f.commit(pid,f.plan_independent(pid),'test')
                self.assertEqual(int(choice.maneuver),5)
                self.assertEqual(choice.target,target)

    def test_reply_never_opens_terminal_or_unknown_ttc(self):
        for distance,ttc in ((35000,50),(50000,35),(50000,None)):
            with self.subTest(distance=distance,ttc=ttc):
                _,f,pid,_=self.replying();f.threats[pid][0].update(range_m=distance,ttc_s=ttc)
                self.assertFalse(f.shot_window(pid)[0])

    def test_second_threat_overrides_safe_first_threat(self):
        _,f,pid,target=self.replying()
        f.threats[pid].append(dict(name='close',shooter=target,range_m=10000,closure_mps=1000,ttc_s=10))
        self.assertFalse(f.shot_window(pid)[0])

    def test_no_radar_no_reply(self):
        _,f,pid,_=self.replying();f.jets[pid].track_names=()
        self.assertFalse(f.shot_window(pid)[0])

    def test_only_initial_shot_can_use_reply_window(self):
        _,f,pid,_=self.replying();f.launched[pid]=1
        self.assertFalse(f.shot_window(pid)[0])

    def test_normal_engagement_keeps_baseline_defensive_gate(self):
        _,f,pid,target=self.replying();jet=f.jets[pid]
        f.tracks[target].lon=jet.lon+59000/(111320*math.cos(math.radians(jet.lat)))
        self.assertFalse(f.shot_window(pid)[0])

    def test_bounded_support_yields_to_urgent_threat(self):
        from types import SimpleNamespace
        _,f,pid,target=self.replying()
        if not hasattr(f,'reply_support'):self.skipTest('support ablation not enabled')
        f.record_shot(pid,target)
        f.missiles['reply']=SimpleNamespace(alive=True,shooter=pid,target=target,pitbull=False,launch_time=f.time)
        f.time+=1
        self.assertEqual(int(f.commit(pid,f.plan_independent(pid),'test').maneuver),3)
        f.threats[pid][0]['range_m']=44000
        self.assertEqual(int(f.commit(pid,f.plan_independent(pid),'test').maneuver),5)

    def test_bounded_support_expires_and_resets(self):
        from types import SimpleNamespace
        p,f,pid,target=self.replying()
        if not hasattr(f,'reply_support'):self.skipTest('support ablation not enabled')
        f.record_shot(pid,target)
        f.missiles['reply']=SimpleNamespace(alive=True,shooter=pid,target=target,pitbull=False,launch_time=f.time)
        f.time+=12
        self.assertEqual(int(f.commit(pid,f.plan_independent(pid),'test').maneuver),5)
        p.reset(side='blue');self.assertEqual(p.flight.reply_support,{})

    def test_cold_or_different_reference_cannot_reply(self):
        _,f,pid,target=self.replying();f.tracks[target].heading=90
        self.assertFalse(f.shot_window(pid)[0])
        f.tracks[target].heading=270;f.defense_reference[pid]=None
        self.assertFalse(f.shot_window(pid)[0])

    def test_pending_and_coverage_constraints_still_apply(self):
        from types import SimpleNamespace
        _,f,pid,target=self.replying();f.record_shot(pid,target)
        self.assertFalse(f.shot_window(pid)[0])
        _,f,pid,target=self.replying()
        for i in range(2):f.missiles[str(i)]=SimpleNamespace(alive=True,target=target)
        self.assertFalse(f.shot_window(pid)[0])


if __name__=='__main__':unittest.main()
