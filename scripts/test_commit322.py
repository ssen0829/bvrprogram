"""Measured enemy launch must mature before the wider follow-up is available."""
import os
os.environ.setdefault('BVR_REPLY_AGENT','experiments/commit322/delayed/player.py')
import test_reply321 as checks
import unittest


class CommitChecks(checks.ReplyChecks):
    def gate_ready(self):
        f,pid,target=super().gate_ready()
        f.reply_profiles[target]['time']=f.time-35
        return f,pid,target

    def test_new_profile_keeps_parent_gate_on_both_sides(self):
        for side in ('red','blue'):
            raw,obs,p,f,pid,target=self.ready(side);p.step(obs)
            f.cycle_shots.clear();f.launch_reservations.clear();f.missiles.clear()
            f.last_shot.clear();f.retry_after.clear();f.launched[pid]=1
            for m in f.memory.values():m.shot_time=float('-inf')
            f.tracks[target].speed=0;f.tracks[target].time=f.time
            f.sort[pid]=target
            self.assertFalse(f.shot_window(pid)[0])
            f.reply_profiles[target]['time']=f.time-34.999
            self.assertFalse(f.shot_window(pid)[0])
            f.reply_profiles[target]['time']=f.time-35
            self.assertTrue(f.shot_window(pid)[0])

    def test_mature_profile_is_target_specific(self):
        f,pid,target=self.gate_ready()
        f.reply_profiles['unrelated']=f.reply_profiles.pop(target)
        self.assertFalse(f.shot_window(pid)[0])


if __name__=='__main__':unittest.main()
