"""Experimental extensions to the vendored Wall planner; standard library only."""
import math
from dataclasses import dataclass
from .flight import WallFlight, Choice
from .picture import off_boresight_deg
from .geo import ManeuverType as M, ManeuverDirection as D
from . import geo


@dataclass(frozen=True)
class AgentConfig:
    defense: bool = True
    dynamic_launch: bool = False
    threat_range_m: float = 24000.0
    urgent_range_m: float = 12000.0
    threat_ttc_s: float = 28.0
    defense_hold_s: float = 10.0
    cold_shot_factor: float = 0.72

    def __post_init__(self):
        if not 0 < self.urgent_range_m <= self.threat_range_m:
            raise ValueError('require 0 < urgent_range_m <= threat_range_m')
        if self.threat_ttc_s <= 0 or self.defense_hold_s < 0:
            raise ValueError('invalid defense timing')
        if not 0 < self.cold_shot_factor <= 1:
            raise ValueError('invalid cold_shot_factor')


def velocity(platform):
    v = platform.get('vel') or {}
    if all(v.get(k) is not None for k in ('vel_east', 'vel_north', 'vel_up')):
        return tuple(float(v[k]) for k in ('vel_east', 'vel_north', 'vel_up'))
    heading = math.radians(float((platform.get('att') or {}).get('heading') or 0))
    speed = float(platform.get('speed') or 0)
    return speed * math.sin(heading), speed * math.cos(heading), 0.0


def incoming(raw, side, pid):
    """Positive closing speed; TTC is a radial estimate, never a hit prediction."""
    me = (raw.get(side) or {}).get(pid) or {}
    pos = me.get('pos') or {}
    if pos.get('latitude') is None or pos.get('longitude') is None:
        return []
    result = []
    for name, missile in (raw.get('blue' if side == 'red' else 'red') or {}).items():
        if not isinstance(missile, dict) or missile.get('entity_type') != 'missile' or missile.get('is_alive') == 0:
            continue
        target = missile.get('target_platform_name')
        if target and target != pid:
            continue
        mp = missile.get('pos') or {}
        if mp.get('latitude') is None or mp.get('longitude') is None:
            continue
        east, north = geo.to_local(mp['latitude'], mp['longitude'], pos['latitude'], pos['longitude'])
        up = float(mp.get('altitude') or 0) - float(pos.get('altitude') or 0)
        distance = math.sqrt(east * east + north * north + up * up)
        mv, jv = velocity(missile), velocity(me)
        closure = -sum(a * (b - c) for a, b, c in zip((east, north, up), mv, jv)) / max(distance, 1)
        # With no target identity, only retain missiles actually closing on this jet.
        if not target and closure <= 100:
            continue
        result.append(dict(name=name, shooter=missile.get('firing_platform') or '_'.join(name.split('_')[:2]), range_m=distance,
                           closure_mps=closure, ttc_s=distance / closure if closure > 1 else None,
                           bearing_deg=geo.bearing_deg(pos['latitude'],pos['longitude'],mp['latitude'],mp['longitude']),
                           speed=float(missile.get('speed') or 0), target_confirmed=target == pid))
    return sorted(result, key=lambda t: t['range_m'])


class AdaptiveFlight(WallFlight):
    def __init__(self, side, config, options):
        self.options = options
        self.threats = {}
        self.defending = {}
        self.raw = {}
        super().__init__(side, config)

    def reset(self):
        super().reset()
        self.threats = {}
        self.defending = {}
        self.raw = {}
        self.retry_after = {}
        self.escape_direction = {}
        self.radar_lost_since = {}
        self.defense_reference = {}
        self.local_abort = {}

    def update(self, obs, step_index):
        if not isinstance(obs, dict):
            return
        if self.step_index == step_index and self.time == float(obs.get('time') or 0):
            return
        self.raw = obs
        super().update(obs, step_index)
        # The reference records a request immediately. Release failed requests
        # only after the delayed-launch settlement window, with a retry backoff.
        for pid, (target, requested) in list(self.cycle_shots.items()):
            confirmed = any(m.shooter == pid and m.target == target and m.launch_time >= requested-1
                            for m in self.missiles.values())
            if not confirmed and self.time-requested >= self.cfg.launch_settle_s:
                self.cycle_shots.pop(pid,None)
                if self.last_shot.get((pid,target)) == requested:
                    self.last_shot.pop((pid,target),None)
                self.retry_after[pid] = self.time+6
                self._event('launch_unconfirmed',jet=pid,target=target,requested=requested)
        if not self.cycle_shots:
            self.volley_start = None
        self.threats = {pid: incoming(obs, self.side, pid) for pid in self.jets}
        for pid in self.jets:
            if self.visible(pid, self.sort.get(pid)):
                self.radar_lost_since.pop(pid, None)
            else:
                self.radar_lost_since.setdefault(pid, self.time)
        for pid in self.jets:
            threats = self.threats[pid]
            dangerous = next((t for t in threats if t['closure_mps'] > 0 and
                              (t['range_m'] <= self.options.threat_range_m or
                               (t['ttc_s'] is not None and t['ttc_s'] <= self.options.threat_ttc_s))), None)
            if self.options.defense and dangerous:
                if pid not in self.defending:
                    visible = [t for t in self.known_tracks() if self.visible(pid,t.name)]
                    reference = next((t for t in visible if t.name == dangerous['shooter']),None)
                    reference = reference or (min(visible,key=lambda t:self.range_to(pid,t)) if visible else None)
                    last = self._mem(pid).choice
                    self.defense_reference[pid] = reference.name if reference else (last.target if last else None)
                old = self.defending.get(pid)
                self.defending[pid] = (self.time + self.options.defense_hold_s, dangerous)
                if old is None:
                    self._event('defense_enter', jet=pid, threat=dangerous)
            elif pid in self.defending and self.time >= self.defending[pid][0]:
                del self.defending[pid]
                self.escape_direction.pop(pid,None)
                self._event('defense_exit', jet=pid)

    def plan_independent(self, pid):
        threats=[t for t in self.known_tracks() if not self.is_cold(t,pid)]
        nearest=min(threats,key=lambda t:self.range_to(pid,t)) if threats else None
        if nearest is not None and self.range_to(pid,nearest) <= 45000:
            self.local_abort[pid]=(self.time+20,nearest.name)
        retreat=self.local_abort.get(pid)
        if retreat and self.time < retreat[0]:
            return Choice(M.EXTEND,D.AUTO,retreat[1],reason='local DOR: prevent close-range launch while retaining mate pressure')
        track = self.sorted_track(pid)
        if track is None or not self.visible(pid, track.name):
            return self.plan_lost(pid)
        # Each jet maintains pressure independently; its mate's defensive state
        # cannot force a healthy, unthreatened shooter into a team-wide retreat.
        flying = [m for m in self.missiles.values() if m.alive and m.shooter == pid]
        if flying and any(not m.pitbull and self.time-m.launch_time < 35 for m in flying):
            return Choice(M.CRANK_SUPPORT,self.outward(pid),track.name,
                          reason='independent: support own recent missile')
        if self.missiles_left(pid) <= 0:
            return Choice(M.EXTEND,D.AUTO,track.name,
                          reason='winchester: survive rather than close without weapons')
        return Choice(M.FAST_APPROACH,D.AUTO,track.name,
                      reason='independent: close to effective firing range')

    def plan_lost(self, pid):
        last = self._mem(pid).choice
        if self.missiles_left(pid) <= 0 and last and last.maneuver == M.EXTEND and last.target:
            return Choice(M.EXTEND,D.AUTO,last.target,reason='winchester: continue cached escape')
        since = self.radar_lost_since.setdefault(pid, self.time)
        if self.time - since <= 4:
            return super().plan_lost(pid)
        visible = [t for t in self.known_tracks() if self.visible(pid, t.name)]
        if visible:
            nearest = min(visible, key=lambda t: self.range_to(pid, t))
            return self.plan_keep_wall(pid, nearest.name)
        return self.plan_blind_turn(pid, 'own radar cache expired: reacquire')

    def plan_keep_wall(self, pid, target=None):
        # With one confirmed survivor, prioritize closing over line alignment.
        # Defensive overrides and the normal abort/launch gates remain active.
        if self.presumed_enemies() == 1 and self.missiles_left(pid) > 0:
            target = target or self.sort.get(pid)
            if self.visible(pid, target):
                return self._dwell(pid, Choice(M.FAST_APPROACH, D.AUTO, target,
                                              reason='confirmed single opponent: close together'))
        return super().plan_keep_wall(pid, target)

    def launch_limit(self, pid):
        base = self._shot_range()
        track = self.sorted_track(pid)
        # Reserve long-range shots for crossing/head-on engagements. A cold
        # target spends the missile's energy running away; close before firing.
        if track is not None and self.is_cold(track, pid):
            base = min(base, 48000.0)
        if not self.options.dynamic_launch or track is None:
            return base
        aspect = self.aspect(track, pid)
        factor = self.options.cold_shot_factor if aspect is not None and aspect >= 120 else (0.9 if aspect is not None and aspect > 60 else 1.0)
        jet = self.jets[pid]
        # Conservative gates only: never extrapolate a longer range from these heuristics.
        altitude_factor = max(0.85, min(1.0, 1.0+(jet.alt-track.alt)/60000.0))
        speed_factor = max(0.9, min(1.0, jet.speed/300.0))
        bearing = geo.bearing_deg(jet.lat,jet.lon,*self.track_position(track))
        own_radial = jet.speed*math.cos(math.radians(geo.signed_angle_diff(jet.heading,bearing)))
        enemy_radial = (track.speed or 0)*math.cos(math.radians(geo.signed_angle_diff(track.heading or 0,bearing)))
        closure_factor = 1.0 if own_radial-enemy_radial > 0 else 0.85
        factor *= altitude_factor*speed_factor*closure_factor
        # Never ask the aircraft to cross its mandatory abort line just to fire.
        return min(base, max(self._out_range() + 2500, base * factor))

    def shot_window(self, pid):
        if self.time < self.local_abort.get(pid,(-math.inf,None))[0]:
            return False, 'local abort: preserve escape reference, no queued shots'
        if pid in self.defending:
            return False, 'defending against incoming missile'
        if self.time < self.retry_after.get(pid,-math.inf):
            return False, 'unconfirmed request retry backoff'
        track = self.sorted_track(pid)
        if track is None or not self.visible(pid,track.name):
            return False, 'target not on own radar'
        if self.missiles_left(pid) <= 0:
            return False, 'winchester'
        limit = 42000 if self.is_cold(track,pid) else 68000
        if self.range_to(pid,track) > limit:
            return False, 'closing to effective range'
        if off_boresight_deg(self.jets[pid],*self.track_position(track)) > 45:
            return False, 'target off nose'
        if self.time-self.last_shot.get((pid,track.name),-math.inf) < self.cfg.same_target_interval_s:
            return False, 'same target interval'
        if self.in_air_on(track.name) >= self.cfg.max_in_air_per_target:
            return False, 'target already covered'
        if self.time-self._mem(pid).shot_time < self.cfg.launch_settle_s:
            return False, 'launch pending'
        return True, 'independent: effective-range shot'

    def commit(self, pid, choice, node):
        if pid in self.defending:
            reference = self.defense_reference.get(pid)
            if reference:
                # Presets 4/5 explicitly hold the last reference indefinitely.
                # Invalid target_select continues that cached reference in the
                # official planner; losing radar must not interrupt a 6g turn.
                choice = Choice(M.EXTEND,D.AUTO,reference,
                                reason='defense: retain cached reference through escape turn')
                return WallFlight.commit(self,pid,choice,node)
            saved = self.defending[pid][1]
            threat = next((t for t in self.threats.get(pid,[]) if t['name']==saved['name']),saved)
            # Presets 4/5 reference a tracked aircraft, not an arbitrary raw missile.
            # Use the firing aircraft only if it is on THIS jet's radar.
            visible = [t for t in self.known_tracks() if self.visible(pid, t.name)]
            reference = next((t for t in visible if t.name == threat['shooter']), None)
            reference = reference or (min(visible, key=lambda t: self.range_to(pid, t)) if visible else None)
            if reference is not None:
                urgent = threat['range_m'] <= self.options.urgent_range_m
                choice = Choice(M.EXTEND if urgent else M.BEAM_DEFEND, self.outward(pid), reference.name,
                                reason='incoming missile: ' + threat['name'])
            else:
                # Without a track, preserve an existing escape maneuver; never invent a target index.
                # A raw missile cannot be target_select. Turn with the target-free
                # orbit preset, then lock an escape heading with preset 6. Do not
                # repeat preset 5 against a dead shooter or an expired target cache.
                nearest = next((t for t in self.threats.get(pid,[]) if t['name']==threat['name']),threat)
                away = (nearest['bearing_deg']+180)%360
                diff = geo.signed_angle_diff(away,self.jets[pid].heading)
                if abs(diff) <= 30:
                    choice = Choice(M.DESCEND_ACCELERATE,D.AUTO,reason='no radar: escape heading acquired')
                    self.escape_direction.pop(pid,None)
                else:
                    # Lock turn direction while turning: a moving missile crossing
                    # the +/-180 boundary must not restart the orbit every frame.
                    direction = self.escape_direction.setdefault(pid,D.RIGHT if diff>0 else D.LEFT)
                    choice = Choice(M.ZONE_RESET,direction,reason='no radar: turn toward escape heading')
        return super().commit(pid, choice, node)
