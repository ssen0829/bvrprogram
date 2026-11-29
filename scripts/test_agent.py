"""Behavioral checks for target ordering, missile geometry and episode isolation."""
import copy
import importlib.util
from pathlib import Path
import sys
import unittest
import os

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from package import validate_action
spec = importlib.util.spec_from_file_location('tested_agent',ROOT/os.environ.get('BVR_TEST_AGENT', 'my_agent/player.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
incoming = next(cls.update.__globals__['incoming']
                for cls in module._core.AdaptiveFlight.__mro__
                if hasattr(cls, 'update') and 'incoming' in cls.update.__globals__)


def fixture(side='red'):
    enemy = 'blue' if side=='red' else 'red'
    jets = {}
    for i in (1,2):
        targets = {f'{enemy}_{j}':dict(target_latitude=48.8+j*.03,target_longitude=2.5,
                   target_altitude=9000,target_heading=270,target_speed=300) for j in (1,2)}
        jets[f'{side}_{i}'] = dict(entity_type='fighter',is_alive=1,pos=dict(latitude=48.8+i*.03,longitude=2.0,altitude=9000),
                                  att=dict(heading=90),speed=300,weapons={'fox3':{'count':4}},targets=targets)
    raw = {side:jets,enemy:{},'time':100}
    observation = {n:dict(agent_flag=side,agent_done=False,obs=dict(raw=raw,self=p,targets=[{'name':t,'range_m':35000} for t in p['targets']])) for n,p in jets.items()}
    return raw,observation


class Contracts(unittest.TestCase):
    def test_approaching_and_receding_missiles(self):
        raw,_ = fixture()
        raw['blue']['m'] = dict(entity_type='missile',is_alive=1,target_platform_name='red_1',
            pos=dict(latitude=48.83,longitude=2.1,altitude=9000),vel=dict(vel_east=-1000,vel_north=0,vel_up=0))
        t = incoming(raw,'red','red_1')[0]
        self.assertGreater(t['closure_mps'],1200)
        self.assertIsNotNone(t['ttc_s'])
        self.assertEqual(incoming(raw,'red','red_2'),[])
        raw['blue']['m']['vel']['vel_east']=1000
        self.assertLess(incoming(raw,'red','red_1')[0]['closure_mps'],0)
        self.assertIsNone(incoming(raw,'red','red_1')[0]['ttc_s'])

    def test_local_target_index_changes(self):
        for side in ('red','blue'):
            raw,obs=fixture(side)
            p=module.Player();p.reset(side=side,platforms=list(obs))
            first=p.step(obs)
            target_names={n:obs[n]['obs']['targets'][a['target_select']]['name'] for n,a in first.items() if a['target_select']<2}
            self.assertEqual(len(target_names),2)
            raw['time']+=1
            for snap in obs.values(): snap['obs']['targets'].reverse()
            second=p.step(obs)
            for n,a in second.items():
                validate_action(a)
                if n in target_names and a['target_select']<2:
                    self.assertEqual(obs[n]['obs']['targets'][a['target_select']]['name'],target_names[n])

    def test_disappeared_jet_and_reset(self):
        raw,obs=fixture()
        p=module.Player();p.reset(side='red',platforms=list(obs));p.step(obs)
        del raw['red']['red_1'];raw['time']+=1
        self.assertNotIn('red_1',p.step(obs))
        p.flight.defending['red_2']=(999,{})
        p.reset(side='blue',platforms=['blue_1','blue_2'])
        self.assertEqual(p.flight.defending,{})
        self.assertEqual(p.previous_actions,{})

    def test_no_raw_fallback(self):
        p=module.Player();p.reset(side='red',platforms=['red_1'])
        a=p.step({'red_1':{'obs':{}}})['red_1'];validate_action(a)
        self.assertEqual(a['launch_select'],0)

    def test_defense_blocks_launch(self):
        raw,obs=fixture()
        raw['blue']['blue_1_fox3_1']=dict(entity_type='missile',is_alive=1,target_platform_name='red_1',
             firing_platform='blue_1',pos=dict(latitude=48.83,longitude=2.08,altitude=9000),
             vel=dict(vel_east=-1000,vel_north=0,vel_up=0))
        p=module.Player();p.reset(side='red',platforms=list(obs))
        actions=p.step(obs)
        self.assertIn('red_1',p.flight.defending)
        self.assertEqual(actions['red_1']['launch_select'],0)
        self.assertEqual(actions['red_1']['maneuver'],5)

    def test_dynamic_launch_and_failed_request(self):
        raw,obs=fixture()
        p=module.Player(agent_config=module._core.AgentConfig(dynamic_launch=True))
        p.reset(side='red',platforms=list(obs));p.step(obs)
        f=p.flight
        f.sort['red_1']='blue_1'
        f.tracks['blue_1'].heading=90
        self.assertLess(f.launch_limit('red_1'),f._shot_range())
        self.assertGreater(f.launch_limit('red_1'),f._out_range())
        f.record_shot('red_1','blue_1')
        raw['time']+=8;p.step(obs)
        self.assertNotIn('red_1',f.cycle_shots)
        self.assertTrue(any(e['event']=='launch_unconfirmed' for e in p.last_events))


if __name__=='__main__': unittest.main()
