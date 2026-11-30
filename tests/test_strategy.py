"""CR8.7 strategy regressions, flattened to avoid inherited duplicate execution."""
import math
import unittest
from types import SimpleNamespace
import test_contracts as base

class StrategyTests(unittest.TestCase):

    def ready(self):
        raw, obs = base.fixture()
        p = base.module.Player()
        p.reset(side='red', platforms=list(obs))
        p.step(obs)
        f = p.flight
        f.cycle_shots.clear()
        f.last_shot.clear()
        f.missiles.clear()
        if hasattr(f, 'launch_reservations'):
            f.launch_reservations.clear()
        for mem in f.memory.values():
            mem.shot_time = -float('inf')
        f.sort.update(red_1='blue_1', red_2='blue_2')
        for t in f.tracks.values():
            t.speed = 0
        return (raw, obs, p, f)

    def test_legal_near_target_not_blocked_by_nominal_lane(self):
        _, _, _, f = self.ready()
        f.tracks['blue_1'].lon = 2.94
        f.tracks['blue_2'].lon = 2.69
        f._choose_attack_target('red_1')
        self.assertEqual(f.sort['red_1'], 'blue_2')
        self.assertTrue(f.shot_window('red_1')[0])

    def test_short_interval_only_inside_close_envelope(self):
        _, _, _, f = self.ready()
        t = f.tracks['blue_1']
        t.lon = 2.5
        f.launched['red_1'] = 1
        f.last_shot['red_1', t.name] = f.time - 20
        self.assertTrue(f.shot_window('red_1')[0])
        t.lon = 2.69
        self.assertFalse(f.shot_window('red_1')[0])

    def test_pending_request_still_blocks_repeat(self):
        _, _, _, f = self.ready()
        f.record_shot('red_1', 'blue_1')
        self.assertFalse(f.shot_window('red_1')[0])

    def test_two_confirmed_airborne_missiles_block_third(self):
        _, _, _, f = self.ready()
        for i in range(2):
            f.missiles[str(i)] = SimpleNamespace(alive=True, target='blue_1')
        self.assertFalse(f.shot_window('red_1')[0])

    def test_single_airborne_missile_does_not_block_second(self):
        _, _, _, f = self.ready()
        f.missiles['mate'] = SimpleNamespace(alive=True, target='blue_1')
        self.assertTrue(f.shot_window('red_1')[0])

    def test_last_round_can_use_legal_46km_window(self):
        _, _, _, f = self.ready()
        f.tracks['blue_1'].lon = 2.63
        f.jets['red_1'].missiles_left = 1
        self.assertGreater(f.range_to('red_1', f.tracks['blue_1']), 45000)
        self.assertTrue(f.shot_window('red_1')[0])

    def test_own_radar_required_even_with_shared_track(self):
        _, _, _, f = self.ready()
        f.jets['red_1'].track_names = ()
        self.assertFalse(f.shot_window('red_1')[0])

    def test_support_uses_actual_missile_target(self):
        _, _, _, f = self.ready()
        f.sort['red_1'] = 'blue_2'
        f.missiles['own'] = SimpleNamespace(alive=True, shooter='red_1', target='blue_1', pitbull=False, launch_time=f.time - 10)
        self.assertEqual(f.plan_independent('red_1').target, 'blue_1')

    def setup_probe(self, confirmed=True, visible=True, initial_heading=270):
        raw, obs, p, f = self.ready()
        f.response_probes.clear()
        f.evasive_targets.clear()
        f.response_evidence.clear()
        f.tracks['blue_1'].lon = 2.63
        f.tracks['blue_1'].heading = initial_heading
        f.record_shot('red_1', 'blue_1')
        if confirmed:
            raw['red']['red_1_fox3_1'] = dict(entity_type='missile', is_alive=1, firing_platform='red_1', target_platform_name='blue_1', time_since_creation=5, active_track_count=0)
        for jet in ('red_1', 'red_2'):
            raw['red'][jet]['targets']['blue_1']['target_heading'] = 90
            raw['red'][jet]['targets']['blue_1']['target_longitude'] = 2.63
        if not visible:
            raw['red']['red_1']['targets'] = {}
        raw['time'] = 110
        return (raw, obs, p, f)

    def test_confirmed_launch_and_new_visible_evasion_are_recorded(self):
        raw, obs, p, f = self.setup_probe()
        p.step(obs)
        self.assertEqual(f.evasive_targets, {'blue_1'})
        self.assertEqual(f.response_evidence['blue_1']['time'], 110)
        self.assertTrue(any((e['event'] == 'response_learned' for e in p.last_events)))

    def test_failed_launch_request_does_not_teach_response(self):
        raw, obs, p, f = self.setup_probe(confirmed=False)
        p.step(obs)
        self.assertEqual(f.evasive_targets, set())

    def test_target_already_firing_is_not_misclassified_as_passive(self):
        raw, obs, p, f = self.setup_probe()
        raw['blue']['blue_1_fox3_1'] = dict(entity_type='missile', is_alive=1, firing_platform='blue_1', target_platform_name='red_2', pos=dict(latitude=48.86, longitude=2.55, altitude=9000), vel=dict(vel_east=-1000, vel_north=0, vel_up=0))
        p.step(obs)
        self.assertIn('blue_1', f.observed_enemy_shooters)
        self.assertEqual(f.evasive_targets, set())

    def test_non_headon_target_is_not_learned_as_confirmed_evasion(self):
        raw, obs, p, f = self.setup_probe(initial_heading=240)
        p.step(obs)
        self.assertEqual(f.evasive_targets, set())

    def test_shared_or_coasted_track_does_not_teach_without_own_radar(self):
        raw, obs, p, f = self.setup_probe(visible=False)
        p.step(obs)
        self.assertEqual(f.evasive_targets, set())

    def test_old_probe_does_not_label_unrelated_later_turn(self):
        raw, obs, p, f = self.setup_probe()
        raw['time'] = 140
        p.step(obs)
        self.assertEqual(f.evasive_targets, set())

    def test_learning_is_not_carried_across_reset(self):
        raw, obs, p, f = self.setup_probe()
        p.step(obs)
        f.reset()
        self.assertEqual(f.evasive_targets, set())
        self.assertEqual(f.response_probes, {})
        self.assertEqual(f.response_evidence, {})

    def test_learned_target_requires_closer_followup(self):
        _, _, _, f = self.ready()
        f.evasive_targets = {'blue_1'}
        f.tracks['blue_1'].lon = 2.63
        f.tracks['blue_1'].heading = 270
        f.launched['red_1'] = 1
        self.assertGreater(f.range_to('red_1', f.tracks['blue_1']), 44000)
        self.assertLess(f.range_to('red_1', f.tracks['blue_1']), 48000)
        self.assertFalse(f.shot_window('red_1')[0])
        f.tracks['blue_1'].lon = 2.55
        self.assertTrue(f.shot_window('red_1')[0])

    def test_unknown_target_keeps_baseline_window(self):
        _, _, _, f = self.ready()
        f.tracks['blue_1'].lon = 2.63
        f.launched['red_1'] = 1
        self.assertTrue(f.shot_window('red_1')[0])

    def test_new_enemy_launch_revokes_passive_response_memory(self):
        raw, obs, p, f = self.setup_probe()
        p.step(obs)
        self.assertIn('blue_1', f.evasive_targets)
        f.tactical_withdrawal['red_1'] = ('blue_1', f.time + 35)
        raw['blue']['blue_1_fox3_1'] = dict(entity_type='missile', is_alive=1, firing_platform='blue_1', target_platform_name='red_2', pos=dict(latitude=48.86, longitude=2.55, altitude=9000), vel=dict(vel_east=-1000, vel_north=0, vel_up=0))
        raw['time'] += 1
        p.step(obs)
        self.assertNotIn('blue_1', f.evasive_targets)
        self.assertNotIn('blue_1', f.response_evidence)
        self.assertNotIn('red_1', f.tactical_withdrawal)
        self.assertTrue(any((e['event'] == 'response_revised' for e in p.last_events)))

    def test_different_enemy_launch_does_not_revoke_wrong_target(self):
        raw, obs, p, f = self.setup_probe()
        p.step(obs)
        raw['blue']['blue_2_fox3_1'] = dict(entity_type='missile', is_alive=1, firing_platform='blue_2', target_platform_name='red_2', pos=dict(latitude=48.86, longitude=2.55, altitude=9000), vel=dict(vel_east=-1000, vel_north=0, vel_up=0))
        raw['time'] += 1
        p.step(obs)
        self.assertIn('blue_1', f.evasive_targets)

    def set_distance(self, f, target, metres):
        j = f.jets['red_1']
        t = f.tracks[target]
        t.lat = j.lat
        t.lon = j.lon + metres / (111320 * math.cos(math.radians(j.lat)))
        t.heading = 270

    def test_nearest_eligible_target_keeps_geometry_even_when_covered_once(self):
        _, _, _, f = self.ready()
        self.set_distance(f, 'blue_1', 40000)
        self.set_distance(f, 'blue_2', 43000)
        f.missiles['mate'] = SimpleNamespace(alive=True, target='blue_1', shooter='red_2', launch_time=f.time - 50, pitbull=True)
        f._choose_attack_target('red_1')
        self.assertEqual(f.sort['red_1'], 'blue_1')

    def test_covered_twice_still_switches_to_legal_other_target(self):
        _, _, _, f = self.ready()
        self.set_distance(f, 'blue_1', 40000)
        self.set_distance(f, 'blue_2', 43000)
        for n in ('a', 'b'):
            f.missiles[n] = SimpleNamespace(alive=True, target='blue_1', shooter='red_2', launch_time=f.time - 50, pitbull=True)
        f._choose_attack_target('red_1')
        self.assertEqual(f.sort['red_1'], 'blue_2')

    def test_first_follow_windows_preserve_cr81(self):
        _, _, _, f = self.ready()
        self.set_distance(f, 'blue_1', 60000)
        self.assertTrue(f.shot_window('red_1')[0])
        f.launched['red_1'] = 1
        self.assertFalse(f.shot_window('red_1')[0])
        self.set_distance(f, 'blue_1', 52000)
        self.assertTrue(f.shot_window('red_1')[0])

    def test_cr84_support_does_not_release_at_18_seconds(self):
        _, _, _, f = self.ready()
        f.sort['red_1'] = 'blue_2'
        f.missiles['own'] = SimpleNamespace(alive=True, target='blue_1', shooter='red_1', launch_time=f.time - 25, pitbull=False)
        self.assertEqual(f.plan_independent('red_1').target, 'blue_1')
        f.missiles['own'].launch_time = f.time - 36
        self.assertIsNone(f._support_target('red_1'))
