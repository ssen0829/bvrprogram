"""Regression checks for episode-local response adaptation, on both sides."""
import importlib.util
import math
import os
from pathlib import Path
import unittest
from test_agent import fixture

ROOT = Path(__file__).resolve().parents[1]
AGENT = ROOT/os.environ.get('BVR_RESPONSE_AGENT', 'experiments/response319/profile/player.py')
spec = importlib.util.spec_from_file_location('response319_tested', AGENT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ResponseChecks(unittest.TestCase):
    def probe(self, side='red', confirmed=True, visible=True, initial_heading=240, age=10, active=True, shots_before=0, first_aspect=None):
        enemy = 'blue' if side=='red' else 'red'
        pid, target = side+'_1', enemy+'_1'
        raw, obs = fixture(side)
        p = module.Player();p.reset(side=side, platforms=list(obs));p.step(obs)
        f = p.flight
        f.missiles.clear();f.last_shot.clear();f.cycle_shots.clear();f.launch_reservations.clear()
        f.response_probes.clear();f.evasive_targets.clear();f.response_evidence.clear()
        if hasattr(f,'response_first_aspects'):f.response_first_aspects.clear()
        if first_aspect is not None:f.response_first_aspects[target]=first_aspect
        f.launched.clear();f.launched[pid]=shots_before
        for mem in f.memory.values():mem.shot_time=-math.inf
        f.sort.update({side+'_1':enemy+'_1',side+'_2':enemy+'_2'})
        f.tracks[target].lon=2.63;f.tracks[target].heading=initial_heading
        f.record_shot(pid,target)
        if confirmed:
            raw[side][pid+'_fox3_1']=dict(entity_type='missile',is_alive=1,firing_platform=pid,
                target_platform_name=target,time_since_creation=age,active_track_count=0)
        if active:
            f.observed_enemy_shooters.add(target)
        for jet in (side+'_1',side+'_2'):
            raw[side][jet]['targets'][target]['target_heading']=90
            raw[side][jet]['targets'][target]['target_longitude']=2.63
        if not visible:raw[side][pid]['targets']={}
        raw['time']=100+age
        p.step(obs)
        return raw,obs,p,f,pid,target

    def test_active_evasive_opponent_is_learned_on_both_sides(self):
        for side in ('red','blue'):
            with self.subTest(side=side):
                _,_,p,f,_,target=self.probe(side)
                self.assertIn(target,f.evasive_targets)
                self.assertTrue(any(e['event']=='response_learned'for e in p.last_events))

    def test_failed_launch_cannot_teach(self):
        *_,f,_,target=self.probe(confirmed=False)
        self.assertNotIn(target,f.evasive_targets)

    def test_shared_or_stale_track_cannot_teach(self):
        *_,f,_,target=self.probe(visible=False)
        self.assertNotIn(target,f.evasive_targets)

    def test_expired_probe_cannot_teach(self):
        *_,f,_,target=self.probe(age=40)
        self.assertNotIn(target,f.evasive_targets)

    def test_already_cold_target_does_not_teach(self):
        *_,f,_,target=self.probe(initial_heading=90)
        self.assertNotIn(target,f.evasive_targets)

    def test_too_early_turn_does_not_teach(self):
        *_,f,_,target=self.probe(age=2)
        self.assertNotIn(target,f.evasive_targets)

    def test_new_policy_does_not_force_fixed_withdrawal(self):
        _,_,_,f,pid,target=self.probe()
        f.tracks[target].lon=2.55
        f.record_shot(pid,target)
        self.assertNotIn(pid,f.tactical_withdrawal)

    def test_reset_discards_opponent_memory_on_side_change(self):
        _,_,p,f,_,_=self.probe()
        self.assertTrue(f.evasive_targets)
        p.reset(side='blue')
        self.assertFalse(p.flight.evasive_targets)
        self.assertFalse(p.flight.response_evidence)
        self.assertFalse(p.flight.response_probes)
        self.assertFalse(p.flight.observed_enemy_shooters)
        self.assertFalse(p.flight.response_first_aspects)

    def test_only_identified_target_gets_tighter_envelope(self):
        _,_,_,f,pid,target=self.probe()
        f.defending.clear();f.cycle_shots.clear();f.launch_reservations.clear();f.missiles.clear()
        f.retry_after.clear();f.last_shot.clear();f.time=200
        f._mem(pid).shot_time=-math.inf
        f.tracks[target].heading=270;f.tracks[target].lon=2.63
        f.tracks[target].speed=0;f.tracks[target].time=f.time
        f.sort[pid]=target;f.launched[pid]=1
        self.assertFalse(f.shot_window(pid)[0])
        f.evasive_targets.clear()
        self.assertTrue(f.shot_window(pid)[0])

    def test_duplicate_update_does_not_duplicate_learning_event(self):
        raw,_,_,f,_,_=self.probe()
        f.drain_events();f.update(raw,f.step_index)
        self.assertFalse(any(e['event']=='response_learned'for e in f.drain_events()))

    def test_symmetric_active_exchange_keeps_baseline(self):
        *_,f,_,target=self.probe(initial_heading=270)
        self.assertNotIn(target,f.evasive_targets)

    def test_initial_frontal_profile_is_preserved_in_later_volley(self):
        *_,f,_,target=self.probe(shots_before=1,first_aspect=0)
        self.assertNotIn(target,f.evasive_targets)

    def test_oblique_profile_can_learn_from_later_volley(self):
        *_,f,_,target=self.probe(shots_before=1,first_aspect=30)
        self.assertIn(target,f.evasive_targets)
        self.assertEqual(f.response_first_aspects[target],30)

    def test_passive_profile_retains_original_withdrawal(self):
        _,_,_,f,pid,target=self.probe(initial_heading=270,active=False)
        self.assertIn(target,f.evasive_targets)
        f.tracks[target].lon=2.55
        f.record_shot(pid,target)
        self.assertIn(pid,f.tactical_withdrawal)


if __name__=='__main__':unittest.main()
