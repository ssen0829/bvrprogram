"""Check pressure transitions preserve target legality and defensive priority."""
import os
import unittest
from types import SimpleNamespace
os.environ['BVR_REVISION_AGENT']=os.environ.get('BVR_TEMPO_AGENT','releases/SkateGuard_v3_11_0/player.py')
from test_revision85 import RevisionChecks
from test_focus import base


class TempoChecks(RevisionChecks):
    def missile(self,age):
        _,_,_,f=self.ready()
        f.sort['red_1']='blue_2'
        f.missiles['own']=SimpleNamespace(alive=True,shooter='red_1',target='blue_1',
            pitbull=False,launch_time=f.time-age)
        return f

    def test_recent_missile_keeps_actual_target_support(self):
        f=self.missile(10)
        c=f.plan_independent('red_1')
        self.assertEqual(c.target,'blue_1')
        self.assertEqual(int(c.maneuver),3)

    def test_aged_support_releases_uncovered_radar_opportunity(self):
        f=self.missile(20)
        c=f.plan_independent('red_1')
        self.assertEqual(c.target,'blue_2')
        self.assertEqual(int(c.maneuver),1)
        self.assertTrue(f.shot_window('red_1')[0])

    def test_released_support_does_not_override_defense(self):
        f=self.missile(20)
        f.defending['red_1']=(f.time+10,dict(name='incoming'))
        f.defense_reference['red_1']='blue_1'
        choice=f.commit('red_1',f.plan_independent('red_1'),'test')
        self.assertEqual(int(choice.maneuver),5)
        self.assertEqual(choice.target,'blue_1')

    def test_support_release_still_requires_own_radar_to_launch(self):
        f=self.missile(20)
        f.jets['red_1'].track_names=()
        self.assertFalse(f.shot_window('red_1')[0])

    def test_opening_detour_releases_before_original_deadline(self):
        for side in ('red','blue'):
            with self.subTest(side=side):
                raw,obs=base.fixture(side)
                p=base.module.Player();p.reset(side=side,platforms=list(obs));p.step(obs)
                f=p.flight;f.time=34;f.missiles.clear();f.launch_reservations.clear()
                f.tactical_withdrawal.clear()
                for mem in f.memory.values():mem.shot_time=-float('inf')
                for pid in obs:
                    self.assertEqual(int(f.plan_independent(pid).maneuver),1)


if __name__=='__main__':unittest.main()
