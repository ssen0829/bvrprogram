"""Development-only ablations: react after observable enemy launches, not before."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]


def main():
    for name in('range','nearest','both'):
        dst=ROOT/'experiments/reply321'/name;pkg='reply321_'+name+'_core'
        shutil.copytree(ROOT/'releases/SkateGuard_v3_19_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        (dst/'profile319_core').rename(dst/pkg)
        p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('profile319_core',pkg),encoding='utf-8')
        p=dst/pkg/'focus.py';s=p.read_text(encoding='utf-8')
        if name in('range','both'):
            s=s.replace('else FOLLOW)','else (54000 if track.name in getattr(self,\'reply_profiles\',{}) else FOLLOW))')
        if name in('nearest','both'):
            old='key=lambda t:(self.in_air_on(t.name),self.range_to(pid,t),t.name)'
            new="key=lambda t:((self.range_to(pid,t),self.in_air_on(t.name),t.name) if any(t.name in getattr(self,'reply_profiles',{}) for t in visible) else (self.in_air_on(t.name),self.range_to(pid,t),t.name))"
            assert old in s;s=s.replace(old,new)
        p.write_text(s,encoding='utf-8')
        (dst/pkg/'reply.py').write_text('''"""Own-radar confirmation of opponent first-launch envelope; no name lookup."""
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
''',encoding='utf-8')
        p=dst/pkg/'__init__.py';p.write_text(p.read_text(encoding='utf-8')+'\nfrom .reply import AdaptiveFlight\n',encoding='utf-8')


if __name__=='__main__':main()
