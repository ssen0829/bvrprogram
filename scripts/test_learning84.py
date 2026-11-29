"""Deterministic regressions for observable, episode-local opponent response memory."""
import os
import unittest
os.environ['BVR_FOCUS_AGENT']=os.environ.get('BVR_LEARNING_AGENT','releases/SkateGuard_v3_9_1/player.py')
from test_focus import FocusChecks


class LearningChecks(FocusChecks):
    def setup_probe(self,confirmed=True,visible=True,initial_heading=270):
        raw,obs,p,f=self.ready()
        f.response_probes.clear();f.evasive_targets.clear();f.response_evidence.clear()
        f.tracks['blue_1'].lon=2.63
        f.tracks['blue_1'].heading=initial_heading
        f.record_shot('red_1','blue_1')
        if confirmed:
            raw['red']['red_1_fox3_1']=dict(entity_type='missile',is_alive=1,
                firing_platform='red_1',target_platform_name='blue_1',time_since_creation=5,
                active_track_count=0)
        for jet in ('red_1','red_2'):
            raw['red'][jet]['targets']['blue_1']['target_heading']=90
            raw['red'][jet]['targets']['blue_1']['target_longitude']=2.63
        if not visible:raw['red']['red_1']['targets']={}
        raw['time']=110
        return raw,obs,p,f

    def test_confirmed_launch_and_new_visible_evasion_are_recorded(self):
        raw,obs,p,f=self.setup_probe();p.step(obs)
        self.assertEqual(f.evasive_targets,{'blue_1'})
        self.assertEqual(f.response_evidence['blue_1']['time'],110)
        self.assertTrue(any(e['event']=='response_learned'for e in p.last_events))

    def test_failed_launch_request_does_not_teach_response(self):
        raw,obs,p,f=self.setup_probe(confirmed=False);p.step(obs)
        self.assertEqual(f.evasive_targets,set())

    def test_target_already_firing_is_not_misclassified_as_passive(self):
        raw,obs,p,f=self.setup_probe()
        raw['blue']['blue_1_fox3_1']=dict(entity_type='missile',is_alive=1,
            firing_platform='blue_1',target_platform_name='red_2',
            pos=dict(latitude=48.86,longitude=2.55,altitude=9000),
            vel=dict(vel_east=-1000,vel_north=0,vel_up=0))
        p.step(obs)
        self.assertIn('blue_1',f.observed_enemy_shooters)
        self.assertEqual(f.evasive_targets,set())

    def test_non_headon_target_is_not_learned_as_confirmed_evasion(self):
        raw,obs,p,f=self.setup_probe(initial_heading=240);p.step(obs)
        self.assertEqual(f.evasive_targets,set())

    def test_shared_or_coasted_track_does_not_teach_without_own_radar(self):
        raw,obs,p,f=self.setup_probe(visible=False);p.step(obs)
        self.assertEqual(f.evasive_targets,set())

    def test_old_probe_does_not_label_unrelated_later_turn(self):
        raw,obs,p,f=self.setup_probe();raw['time']=140;p.step(obs)
        self.assertEqual(f.evasive_targets,set())

    def test_learning_is_not_carried_across_reset(self):
        raw,obs,p,f=self.setup_probe();p.step(obs);f.reset()
        self.assertEqual(f.evasive_targets,set())
        self.assertEqual(f.response_probes,{})
        self.assertEqual(f.response_evidence,{})

    def test_learned_target_requires_closer_followup(self):
        _,_,_,f=self.ready();f.evasive_targets={'blue_1'}
        f.tracks['blue_1'].lon=2.63;f.tracks['blue_1'].heading=270
        f.launched['red_1']=1
        self.assertGreater(f.range_to('red_1',f.tracks['blue_1']),44000)
        self.assertLess(f.range_to('red_1',f.tracks['blue_1']),48000)
        self.assertFalse(f.shot_window('red_1')[0])
        f.tracks['blue_1'].lon=2.55
        self.assertTrue(f.shot_window('red_1')[0])

    def test_unknown_target_keeps_baseline_window(self):
        _,_,_,f=self.ready();f.tracks['blue_1'].lon=2.63
        f.launched['red_1']=1
        self.assertTrue(f.shot_window('red_1')[0])


if __name__=='__main__':unittest.main()
