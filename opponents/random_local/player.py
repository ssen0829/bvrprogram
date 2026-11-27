"""Local random-action baseline, NOT the organizer's builtin_random implementation.

Independent seeded RNG; choose a legal maneuver/direction every 10 simulation
seconds, and randomly request a shot at a current radar track every 15 seconds.
"""
import json
import random
from pathlib import Path


class Player:
    def reset(self, *, side, platforms, **kwargs):
        path = Path(__file__).with_name('settings.json')
        seed = json.loads(path.read_text()).get('seed',0) if path.exists() else 0
        self.rng = random.Random(seed)
        self.platforms = list(platforms)
        self.side = side
        self.next_move = {}
        self.next_shot = {}
        self.actions = {}
        self.tick = 0

    def step(self, observation):
        self.tick += 1
        result = {}
        for name in self.platforms:
            snap = observation.get(name) or {}
            obs = snap.get('obs') or {}
            raw = obs.get('raw')
            if not snap or snap.get('agent_done'):
                continue
            if isinstance(raw,dict) and name not in (raw.get(self.side) or {}):
                continue
            now = float(obs.get('time') or (raw or {}).get('time') or self.tick)
            targets = obs.get('targets') or []
            if now >= self.next_move.get(name,-1):
                self.actions[name] = dict(maneuver=self.rng.randrange(10),direction=self.rng.randrange(3),target_select=0,launch_select=0)
                self.next_move[name] = now+10
            action = dict(self.actions[name],launch_select=0)
            if targets:
                action['target_select'] = self.rng.randrange(min(len(targets),11))
                if now >= self.next_shot.get(name,-1):
                    action['launch_select'] = int(self.rng.random()<0.5 and (obs.get('self') or {}).get('missiles_left',0)>0)
                    self.next_shot[name] = now+15
            result[name] = action
        return result

    def close(self):
        pass
