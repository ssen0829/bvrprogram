"""Reference-safe counterfire and final-round policy regression checks."""
import importlib.util
import math
from pathlib import Path
import unittest
from test_agent import fixture
ROOT=Path(__file__).resolve().parents[1]

def ready(name):
    spec=importlib.util.spec_from_file_location('counter_'+name,ROOT/'experiments/cr81counter'/name/'player.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    raw,obs=fixture();p=m.Player();p.reset(side='red',platforms=list(obs));p.step(obs)
    f=p.flight;f.cycle_shots.clear();f.last_shot.clear();f.missiles.clear()
    for mem in f.memory.values():mem.shot_time=-math.inf
    f.sort.update(red_1='blue_1',red_2='blue_2')
    return f

class CounterChecks(unittest.TestCase):
    def setup_counter(self):
        f=ready('counter35');f.defending['red_1']=(f.time+10,{})
        f.defense_reference['red_1']='blue_1'
        f.threats['red_1']=[dict(closure_mps=800,range_m=30000,ttc_s=38)]
        return f

    def test_counterfire_uses_same_defensive_reference(self):
        f=self.setup_counter();self.assertFalse(f.weapons_blocked('red_1'))
        f.sort['red_1']='blue_2';self.assertTrue(f.weapons_blocked('red_1'))

    def test_terminal_threat_blocks_counterfire(self):
        f=self.setup_counter();f.threats['red_1'][0]['ttc_s']=19
        self.assertTrue(f.weapons_blocked('red_1'))

    def test_last_round_kept_beyond_44km_but_other_rounds_available(self):
        f=ready('final44');j=f.jets['red_1'];t=f.tracks['blue_1']
        t.lat=j.lat;t.lon=j.lon+50000/(111320*math.cos(math.radians(j.lat)));t.heading=270
        f.launched['red_1']=2;j.missiles_left=2
        self.assertTrue(f.shot_window('red_1')[0])
        j.missiles_left=1;self.assertFalse(f.shot_window('red_1')[0])
        t.lon=j.lon+43000/(111320*math.cos(math.radians(j.lat)))
        self.assertTrue(f.shot_window('red_1')[0])

if __name__=='__main__':unittest.main()
