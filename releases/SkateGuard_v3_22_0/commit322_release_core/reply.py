"""Own-radar confirmation of opponent first-launch envelope; no name lookup."""
from .learned import AdaptiveFlight as BaseFlight


class AdaptiveFlight(BaseFlight):
    def reset(self):
        super().reset()
        self.reply_profiles={}
        self.reply_missiles_seen=set()

    def update(self,obs,step_index):
        if not isinstance(obs,dict):return
        if self.step_index==step_index and self.time==float(obs.get('time')or 0):return
        super().update(obs,step_index)
        enemy='blue' if self.side=='red' else 'red'
        for name,missile in (obs.get(enemy)or {}).items():
            if not isinstance(missile,dict) or missile.get('entity_type')!='missile':continue
            if name in self.reply_missiles_seen:continue
            self.reply_missiles_seen.add(name)
            age=missile.get('time_since_creation')
            shooter=missile.get('firing_platform')
            target=missile.get('target_platform_name')
            if not isinstance(age,(int,float)) or not 0<=age<=3:continue
            if target not in self.jets or shooter not in self.tracks:continue
            track=self.tracks[shooter]
            if track.time!=self.time or not self.visible(target,shooter):continue
            distance=self.range_to(target,track)
            # Close ambushes cannot justify a more distant reply. Classify only
            # measured BVR shots in the observed delayed or long opening bands.
            if 46000<=distance<=52000 or 60000<=distance<=70000:
                if shooter not in self.reply_profiles:
                    self.reply_profiles[shooter]=dict(time=self.time,range_m=distance,missile=name)
                    self._event('reply_profile',target=shooter,range_m=distance,missile=name)

    def _committed_reply(self,target):
        profile=self.reply_profiles.get(target)
        if not profile:return False
        # Preserve the baseline envelope through the inherited 35s support window.
        return self.time-profile['time']>=35
