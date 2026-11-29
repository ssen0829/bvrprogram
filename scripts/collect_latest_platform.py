"""Read-only snapshot and incremental evidence collection using platform_sync."""
import collections
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/platform_sync'))
import platform_sync as sync


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--player',action='append')
    args=parser.parse_args()
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    root = ROOT / 'incoming' / ('latest_platform_' + stamp)
    root.mkdir(parents=True, exist_ok=True)
    cfg = sync.load_config()
    cfg['download_root'] = str(root)
    client = sync.Client(cfg)
    names = tuple(args.player or ('CR8.1', 'CR8.4', 'CR8.5'))
    previous = {}
    for cache in (ROOT / 'incoming').glob('*/api_rows_all.json'):
        obj = json.loads(cache.read_text(encoding='utf-8'))
        for row in obj.get('rows', []):
            previous[row['id']] = row
    try:
        client.start()
        sync.ensure_auth(client)
        players = []
        for skip in range(0, 10000, 100):
            page = client.api('/players/', {'skip': skip, 'limit': 100})
            if not isinstance(page, list):
                raise ValueError('Unexpected player list')
            known = {p['id'] for p in players}
            fresh = [p for p in page if p['id'] not in known]
            players.extend(fresh)
            if len(page) < 100 or not fresh:
                break
        sync.write_json_atomic(root / 'players_snapshot.json', players)
        rows = list(sync.iter_matches(client, cfg))
        sync.write_json_atomic(root / 'api_rows_all.json', {
            'queried_at': datetime.now(timezone.utc).isoformat(), 'rows': rows})
        targets = [r for r in rows if any(n in (r.get('red_player_name'), r.get('blue_player_name')) for n in names)]
        new = [r for r in targets if r['id'] not in previous]
        # Prefer new non-wins; retain every new selected record, including wins/self-play.
        existing={int(p.parent.name.split('_',1)[1]) for p in (ROOT/'incoming').glob('*/match_*/metadata.json')}
        selected = sorted([r for r in targets if r['id'] not in existing], key=lambda r: (r.get('created_at') or '', r['id']), reverse=True)
        summary = dict(root=str(root),previous_records=len(previous),api_records=len(rows),
            new_platform_records=sum(r['id'] not in previous for r in rows),
            versions={},selected_match_ids=[r['id'] for r in selected])
        for name in names:
            records=[]
            for r in targets:
                if name not in (r.get('red_player_name'),r.get('blue_player_name')):continue
                side='red' if r['red_player_name']==name else 'blue'
                other='blue' if side=='red' else 'red'
                result='self' if r[other+'_player_name']==name else 'draw' if r.get('result')=='draw' else 'win' if r.get('result')==side+'_win' else 'loss' if r.get('result') in sync.FINISHED_RESULTS else 'unfinished'
                records.append(dict(match_id=r['id'],side=side,opponent=r[other+'_player_name'],
                    opponent_id=r[other+'_player_id'],result=result,our_score=r.get(side+'_remaining'),
                    opponent_score=r.get(other+'_remaining'),new=r['id'] not in previous))
            summary['versions'][name]=dict(counts=dict(collections.Counter(r['result'] for r in records)),
                new_counts=dict(collections.Counter(r['result'] for r in records if r['new'])),records=records)
        sync.write_json_atomic(root/'collection_summary.json',summary)
        print(json.dumps({k:v for k,v in summary.items() if k!='versions'},ensure_ascii=False),flush=True)
        print(json.dumps({n:{k:v for k,v in d.items() if k!='records'}for n,d in summary['versions'].items()},ensure_ascii=False),flush=True)
        if selected:
            args=sync.build_parser().parse_args(['sync','--download-root',str(root),
                *[a for n in names for a in ('--player',n)],
                *[a for r in selected for a in ('--match-id',str(r['id']))]])
            # Reuse the just-fetched snapshot for consistent selection and avoid a
            # second complete API pagination pass. Downloads still use cmd_sync.
            original_iter = sync.iter_matches
            try:
                sync.iter_matches = lambda *_: iter(rows)
                sync.cmd_sync(client,cfg,args)
            finally:
                sync.iter_matches = original_iter
        else:
            print('No new target-version matches; snapshot retained.',flush=True)
    finally:
        client.close()


if __name__ == '__main__':
    main()
