"""Summarize recorded tracks; disappearance is not proof of a kill."""
import collections
import hashlib
import json
import math
from pathlib import Path


def distance(a, b):
    lon, lat, alt = a
    lon2, lat2, alt2 = b
    x = math.radians(lon2-lon)*6371000*math.cos(math.radians((lat+lat2)/2))
    y = math.radians(lat2-lat)*6371000
    return math.sqrt(x*x+y*y+(alt2-alt)**2)


def analyze(path):
    tracks = {}
    events = []
    t = 0
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('#'):
            t = float(line[1:])
            continue
        if ',' not in line or line.startswith('0,'):
            continue
        oid, rest = line.split(',', 1)
        fields = dict(item.split('=', 1) for item in rest.split(',') if '=' in item)
        if 'T' not in fields:
            continue
        xyz = tuple(map(float, fields['T'].split('|')[:3]))
        tr = tracks.setdefault(oid, {'first': t, 'samples': [], 'fields': {}})
        tr['fields'].update(fields)
        tr['last'] = t
        tr['samples'].append((t, xyz, fields))
        if 'Aircraft' in fields.get('Type', ''):
            count = float(fields.get('MissileCount', 0))
            prev = tr.get('ammo', count)
            if count < prev:
                enemies = [v for v in tracks.values() if 'Aircraft' in v['fields'].get('Type', '') and v['fields'].get('Color') != fields.get('Color') and v['last'] == t]
                # Opponent rows may occur later in the same frame; use last sample within 1s.
                enemies = [v for v in tracks.values() if 'Aircraft' in v['fields'].get('Type', '') and v['fields'].get('Color') != fields.get('Color') and t-v['last'] <= 1]
                events.append({'time': t, 'aircraft': fields.get('CallSign'), 'ammo': count, 'nearest_enemy_km': round(min((distance(xyz, v['samples'][-1][1]) for v in enemies), default=0)/1000, 2)})
            tr['ammo'] = count
    aircraft = {}
    for tr in tracks.values():
        f = tr['fields']
        if 'Aircraft' not in f.get('Type', ''):
            continue
        phases = collections.Counter(s[2].get('ManeuverType') for s in tr['samples'])
        aircraft[f['CallSign']] = {'first': tr['first'], 'last': tr['last'], 'ammo_remaining': tr['ammo'], 'last_position': tr['samples'][-1][1], 'maneuvers_seconds_approx': dict(phases)}
    return {'file': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'end': t, 'aircraft': aircraft, 'shots': events, 'missile_tracks': sum('Missile' in tr['fields'].get('Type', '') for tr in tracks.values())}


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1] / 'platform_replays'
    results = [analyze(p) for p in sorted(root.glob('*.acmi'))]
    (root/'analysis.json').write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding='utf-8')
    for r in results:
        print(r['file'], r['sha256'][:12], 'end', r['end'], 'missiles', r['missile_tracks'])
        for name, a in r['aircraft'].items():
            print(name, 'last', a['last'], 'ammo', a['ammo_remaining'], a['maneuvers_seconds_approx'])
        print('shots', r['shots'])
