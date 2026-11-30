"""Independent tactical experiments, preserving all historical releases."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]

BOUNDARY = '''from .revision import AdaptiveFlight as BaseFlight
from .flight import Choice, WallFlight
from .geo import ManeuverType as M, ManeuverDirection as D
from . import geo

class AdaptiveFlight(BaseFlight):
    def commit(self,pid,choice,node):
        selected=super().commit(pid,choice,node)
        if selected.maneuver != M.EXTEND or not selected.target:
            return selected
        # Do not trade the urgent missile escape for an early boundary turn.
        if any(t['closure_mps']>0 and (t['range_m']<25000 or
               (t['ttc_s'] is not None and t['ttc_s']<25))
               for t in self.threats.get(pid,[])):
            return selected
        track=self.tracks.get(selected.target)
        if track is None:return selected
        jet=self.jets[pid]
        bearing=geo.bearing_deg(jet.lat,jet.lon,*self.track_position(track))
        room=self._room(jet,bearing+180, max(jet.speed,330))
        if room>=self.cfg.out_boundary_guard_s:return selected
        rooms={d:self._room(jet,bearing+(-90 if d==D.LEFT else 90),330)
               for d in (D.LEFT,D.RIGHT)}
        side=max(rooms,key=lambda d:(rooms[d],d==self.outward(pid)))
        replacement=Choice(M.BEAM_DEFEND,side,track.name,
                          reason='boundary escape: preserve lateral room')
        return WallFlight.commit(self,pid,replacement,node)
'''

TERMINAL = '''from .revision import AdaptiveFlight as BaseFlight
from . import geo

class AdaptiveFlight(BaseFlight):
    def _support_target(self,pid):
        candidates=[]
        for m in self.missiles.values():
            if not m.alive or m.shooter!=pid or m.pitbull:continue
            age=self.time-m.launch_time
            if age>=70 or not self.visible(pid,m.target) or m.target in self.kills:continue
            track=self.tracks.get(m.target)
            raw=((self.raw.get(self.side) or {}).get(m.name) or {})
            pos=raw.get('pos') or {}
            if track and pos.get('latitude') is not None and pos.get('longitude') is not None:
                distance=geo.distance_m(pos['latitude'],pos['longitude'],*self.track_position(track))
                if distance<=15000:continue
                if self.is_cold(track,pid) and distance>45000 and age>20:continue
            elif age>=35:continue
            candidates.append(m)
        return max(candidates,key=lambda m:m.launch_time).target if candidates else None
'''

SPLIT = '''from .revision import AdaptiveFlight as BaseFlight

class AdaptiveFlight(BaseFlight):
    def _choose_attack_target(self,pid):
        super()._choose_attack_target(pid)
        if pid in self.defending or self._support_target(pid):return
        if self.time-self._mem(pid).shot_time<self.cfg.launch_settle_s:return
        mate=self.mate(pid)
        if not mate or mate in self.defending or self.missiles_left(mate)<=0:return
        # Allocate distinct lanes only when both aircraft can shoot both targets.
        # A large geometric disadvantage releases the split immediately.
        tracks=[t for t in self.known_tracks() if self.visible(pid,t.name)
                and self.visible(mate,t.name) and self._candidate_gate(pid,t)[0]
                and self._candidate_gate(mate,t)[0]]
        if len(tracks)!=2:return
        a,b=tracks
        direct=self.range_to(pid,a)+self.range_to(mate,b)
        cross=self.range_to(pid,b)+self.range_to(mate,a)
        target=a if direct<cross or (direct==cross and pid<mate) else b
        nearest=min(self.range_to(pid,t) for t in tracks)
        if self.range_to(pid,target)>nearest+8000:return
        if self.sort.get(pid)!=target.name:
            self._event('coordinated_split',jet=pid,target=target.name,mate=mate)
        self.sort[pid]=target.name
'''

def main():
    for name,source in [('boundary',BOUNDARY),('terminal',TERMINAL),('split',SPLIT)]:
        dst=ROOT/'experiments/cr89'/name
        pkg='cr89_'+name+'_core'
        shutil.copytree(ROOT/'releases/SkateGuard_v3_16_0',dst,
                        ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        (dst/'follow316_core').rename(dst/pkg)
        p=dst/'player.py'
        p.write_text(p.read_text(encoding='utf-8').replace('follow316_core',pkg),encoding='utf-8')
        (dst/pkg/'tactical.py').write_text(source,encoding='utf-8')
        p=dst/pkg/'__init__.py'
        p.write_text(p.read_text(encoding='utf-8')+'\nfrom .tactical import AdaptiveFlight\n',encoding='utf-8')

if __name__=='__main__':main()
