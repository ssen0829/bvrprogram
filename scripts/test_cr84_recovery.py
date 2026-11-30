"""Regression checks for CR8.4 ablations and bounded coverage assignment."""
import importlib.util
import math
import os
from pathlib import Path
from types import SimpleNamespace
import unittest
from test_agent import fixture
ROOT=Path(__file__).resolve().parents[1]

def ready(name):
    folder=ROOT/'experiments/cr84recovery'/name
    if name=='opening0' and os.environ.get('BVR_RECOVERY_AGENT'):
        folder=(ROOT/os.environ['BVR_RECOVERY_AGENT']).parent
    spec=importlib.util.spec_from_file_location('recovery_'+name,folder/'player.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    raw,obs=fixture();p=m.Player();p.reset(side='red',platforms=list(obs));p.step(obs)
    f=p.flight;f.cycle_shots.clear();f.last_shot.clear();f.missiles.clear();f.launch_reservations.clear()
    for mem in f.memory.values():mem.shot_time=-math.inf
    f.sort.update(red_1='blue_1',red_2='blue_2')
    return raw,obs,p,f

class RecoveryChecks(unittest.TestCase):
    def test_no_opening_offset_at_early_contact(self):
        raw,obs,p,f=ready('opening0');raw['time']=10;p.step(obs)
        self.assertFalse(any('opening:'in d['reason']for d in p.last_decisions))

    def test_opening_change_preserves_reset_and_legal_actions(self):
        raw,obs,p,f=ready('opening0');raw['time']=10
        from package import validate_action
        for action in p.step(obs).values():validate_action(action)
        p.reset(side='blue');self.assertEqual(p.step_index,0)
        self.assertFalse(p.flight.missiles);self.assertFalse(p.flight.response_probes)

    def test_weighted_assignment_releases_large_geometric_disadvantage(self):
        _,_,_,f=ready('weighted8');j=f.jets['red_1']
        for target,metres in [('blue_1',30000),('blue_2',43000)]:
            t=f.tracks[target];t.lat=j.lat;t.heading=270
            t.lon=j.lon+metres/(111320*math.cos(math.radians(j.lat)))
        f.missiles['mate']=SimpleNamespace(alive=True,shooter='red_2',target='blue_1',pitbull=True,launch_time=f.time-40)
        f._choose_attack_target('red_1');self.assertEqual(f.sort['red_1'],'blue_1')

    def test_weighted_assignment_preserves_coverage_when_ranges_similar(self):
        _,_,_,f=ready('weighted8');j=f.jets['red_1']
        for target,metres in [('blue_1',30000),('blue_2',33000)]:
            t=f.tracks[target];t.lat=j.lat;t.heading=270
            t.lon=j.lon+metres/(111320*math.cos(math.radians(j.lat)))
        f.missiles['mate']=SimpleNamespace(alive=True,shooter='red_2',target='blue_1',pitbull=True,launch_time=f.time-40)
        f._choose_attack_target('red_1');self.assertEqual(f.sort['red_1'],'blue_2')

if __name__=='__main__':unittest.main()
