"""Check that observed enemy launch alone cannot widen an oblique follow-up."""
import os
os.environ.setdefault('BVR_REPLY_AGENT','experiments/reply321/frontal/player.py')
import test_reply321 as checks
import unittest

class FrontalChecks(checks.ReplyChecks):
    def test_oblique_followup_keeps_original_limit(self):
        for side in ('red','blue'):
            raw,obs,p,f,pid,target=self.ready(side)
            p.step(obs)
            f.cycle_shots.clear();f.launch_reservations.clear();f.missiles.clear()
            f.last_shot.clear();f.retry_after.clear();f.launched[pid]=1
            for m in f.memory.values():m.shot_time=float('-inf')
            t=f.tracks[target];t.time=f.time;t.speed=0
            f.aspect=lambda *args:30
            self.assertFalse(f._candidate_gate(pid,t)[0])
            f.aspect=lambda *args:0
            self.assertTrue(f._candidate_gate(pid,t)[0])

if __name__=='__main__':unittest.main()
