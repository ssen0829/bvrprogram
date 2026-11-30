"""Observable launch profiles must be fresh, confirmed, side-symmetric and local."""
import importlib.util
import math
import os
from pathlib import Path
import unittest
from test_agent import fixture
ROOT=Path(__file__).resolve().parents[1]
AGENT=ROOT/os.environ.get('BVR_REPLY_AGENT','experiments/reply321/range/player.py')
spec=importlib.util.spec_from_file_location('reply321_tested',AGENT)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


class ReplyChecks(unittest.TestCase):
    def ready(self,side='red'):
        raw,obs=fixture(side);enemy='blue'if side=='red'else'red'
        p=module.Player();p.reset(side=side,platforms=list(obs));p.step(obs)
        f=p.flight;pid=side+'_1';target=enemy+'_1'
        f.missiles.clear();f.last_shot.clear();f.cycle_shots.clear();f.launch_reservations.clear();f.retry_after.clear()
        f.response_probes.clear();f.launched.clear()
        for m in f.memory.values():m.shot_time=-math.inf
        f.sort[pid]=target
        for j in raw[side].values():
            j['targets'][target]['target_longitude']=2.66
            j['targets'][target]['target_heading']=270
        raw['time']=110
        raw[enemy][target+'_fox3_1']=dict(entity_type='missile',is_alive=1,firing_platform=target,
            target_platform_name=pid,time_since_creation=1)
        return raw,obs,p,f,pid,target

    def test_fresh_launch_and_own_radar_teach_on_both_sides(self):
        for side in('red','blue'):
            raw,obs,p,f,pid,target=self.ready(side);p.step(obs)
            self.assertIn(target,f.reply_profiles)
            self.assertTrue(any(e['event']=='reply_profile'for e in p.last_events))

    def test_old_missile_does_not_teach(self):
        raw,obs,p,f,pid,target=self.ready();raw['blue'][target+'_fox3_1']['time_since_creation']=10;p.step(obs)
        self.assertFalse(f.reply_profiles)

    def test_missing_missile_age_does_not_teach(self):
        raw,obs,p,f,pid,target=self.ready();raw['blue'][target+'_fox3_1'].pop('time_since_creation');p.step(obs)
        self.assertFalse(f.reply_profiles)

    def test_shared_radar_only_does_not_teach(self):
        raw,obs,p,f,pid,target=self.ready();raw['red'][pid]['targets']={};p.step(obs)
        self.assertFalse(f.reply_profiles)

    def test_no_enemy_aircraft_raw_fallback(self):
        raw,obs,p,f,pid,target=self.ready()
        for j in raw['red'].values():j['targets']={}
        raw['blue'][target]=dict(entity_type='fighter',pos=dict(latitude=48.83,longitude=2.66,altitude=9000))
        p.step(obs);self.assertFalse(f.reply_profiles)

    def test_close_ambush_does_not_widen_followup(self):
        raw,obs,p,f,pid,target=self.ready()
        for j in raw['red'].values():j['targets'][target]['target_longitude']=2.3
        p.step(obs);self.assertFalse(f.reply_profiles)

    def test_duplicate_frame_or_missile_cannot_duplicate_profile(self):
        raw,obs,p,f,pid,target=self.ready();p.step(obs);before=dict(f.reply_profiles)
        f.drain_events();f.update(raw,f.step_index)
        self.assertEqual(f.reply_profiles,before);self.assertFalse(f.drain_events())
        raw['time']+=1;p.step(obs)
        self.assertFalse(any(e['event']=='reply_profile'for e in p.last_events))

    def test_reset_clears_profile_and_seen_missiles(self):
        raw,obs,p,f,pid,target=self.ready();p.step(obs);self.assertTrue(f.reply_profiles)
        p.reset(side='blue');self.assertFalse(p.flight.reply_profiles);self.assertFalse(p.flight.reply_missiles_seen)

    def gate_ready(self):
        raw,obs,p,f,pid,target=self.ready();p.step(obs)
        f.cycle_shots.clear();f.launch_reservations.clear();f.missiles.clear();f.last_shot.clear();f.retry_after.clear()
        for m in f.memory.values():m.shot_time=-math.inf
        f.tracks[target].speed=0;f.tracks[target].time=f.time
        f.sort[pid]=target;f.launched[pid]=1
        return f,pid,target

    def test_only_confirmed_profile_widens_followup(self):
        f,pid,target=self.gate_ready();self.assertTrue(f.shot_window(pid)[0])
        f.reply_profiles.clear();self.assertFalse(f.shot_window(pid)[0])

    def test_learning_evasion_gate_keeps_priority(self):
        f,pid,target=self.gate_ready();f.evasive_targets.add(target)
        self.assertFalse(f.shot_window(pid)[0])

    def test_first_shot_not_widened(self):
        f,pid,target=self.gate_ready();f.launched[pid]=0
        f.tracks[target].lon=2.82
        self.assertFalse(f.shot_window(pid)[0])

    def test_terminal_defense_stays_in_force(self):
        f,pid,target=self.gate_ready();f.defending[pid]=(f.time+10,{})
        f.defense_reference[pid]=target;f.threats[pid]=[dict(closure_mps=1000,range_m=10000,ttc_s=10)]
        self.assertFalse(f.shot_window(pid)[0])


if __name__=='__main__':unittest.main()
