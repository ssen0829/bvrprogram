"""Behavioral regression fixtures for the three isolated CR8.1 changes."""
import importlib.util
import math
import os
from pathlib import Path
from types import SimpleNamespace
import unittest
from test_agent import fixture

ROOT=Path(__file__).resolve().parents[1]

def ready(name):
    folder=ROOT/'experiments/cr81refine'/name
    if name=='support25' and os.environ.get('BVR_SUPPORT25_AGENT'):
        folder=(ROOT/os.environ['BVR_SUPPORT25_AGENT']).parent
    if name=='baseline':folder=ROOT/'releases/SkateGuard_v3_6_0'
    spec=importlib.util.spec_from_file_location('refine_'+name,folder/'player.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    raw,obs=fixture();p=m.Player();p.reset(side='red',platforms=list(obs));p.step(obs)
    f=p.flight;f.cycle_shots.clear();f.last_shot.clear();f.missiles.clear()
    for mem in f.memory.values():mem.shot_time=-math.inf
    f.sort.update(red_1='blue_1',red_2='blue_2')
    for t in f.tracks.values():t.speed=0
    return f

def distance(f,metres):
    j=f.jets['red_1'];t=f.tracks['blue_1'];t.lat=j.lat
    t.lon=j.lon+metres/(111320*math.cos(math.radians(j.lat)));t.heading=270

class RefineChecks(unittest.TestCase):
    def test_follow58_recovers_hot_56km_window_that_original_rejects(self):
        for name,expected in [('baseline',False),('follow58',True)]:
            f=ready(name);distance(f,56000);f.launched['red_1']=1
            self.assertEqual(f.shot_window('red_1')[0],expected,name)

    def test_follow58_does_not_expand_first_cold_or_crossing_envelopes(self):
        f=ready('follow58');distance(f,63000)
        self.assertFalse(f.shot_window('red_1')[0]);distance(f,56000)
        f.tracks['blue_1'].heading=90;self.assertFalse(f.shot_window('red_1')[0])
        f.tracks['blue_1'].heading=0;self.assertFalse(f.shot_window('red_1')[0])

    def test_interval35_recovers_40second_opportunity_that_original_rejects(self):
        for name,expected in [('baseline',False),('interval35',True)]:
            f=ready(name);distance(f,50000);f.launched['red_1']=1
            f.last_shot['red_1','blue_1']=f.time-40
            self.assertEqual(f.shot_window('red_1')[0],expected,name)

    def test_interval35_still_blocks_premature_followup(self):
        f=ready('interval35');distance(f,50000);f.launched['red_1']=1
        f.last_shot['red_1','blue_1']=f.time-30
        self.assertFalse(f.shot_window('red_1')[0])

    def test_support25_releases_at_30_seconds_where_original_keeps_support(self):
        for name,expected in [('baseline','blue_1'),('support25',None)]:
            f=ready(name)
            f.missiles['own']=SimpleNamespace(alive=True,shooter='red_1',target='blue_1',
                pitbull=False,launch_time=f.time-30)
            self.assertEqual(f._support_target('red_1'),expected,name)

    def test_each_branch_changes_exactly_one_tactical_source(self):
        parent=ROOT/'releases/SkateGuard_v3_6_0/focus36_core'
        for name,changed in [('follow58','focus.py'),('interval35','focus.py'),('support25','enhanced.py')]:
            folder=ROOT/'experiments/cr81refine'/name/('refine81_'+name+'_core')
            diffs=[p.name for p in parent.glob('*.py') if p.read_bytes()!=(folder/p.name).read_bytes()]
            self.assertEqual(diffs,[changed])

if __name__=='__main__':unittest.main()
