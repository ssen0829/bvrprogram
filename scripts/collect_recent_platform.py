"""Bounded read-only incremental refresh using existing platform_sync client."""
import argparse
import json
from datetime import datetime,timezone
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
import platform_sync as sync

def main():
    p=argparse.ArgumentParser();p.add_argument('--since',type=Path,required=True)
    p.add_argument('--player',action='append',required=True)
    p.add_argument('--summary-only',action='store_true',help='Do not print raw match outcomes; retain them in the evidence snapshot.')
    args=p.parse_args()
    old=json.loads((args.since/'api_rows_all.json').read_text(encoding='utf-8'))['rows'];watermark=max(r['id']for r in old)
    root=ROOT/'incoming'/('recent_platform_'+datetime.now().strftime('%Y%m%d_%H%M%S'));root.mkdir()
    cfg=sync.load_config();cfg['download_root']=str(root);client=sync.Client(cfg)
    try:
        client.start();sync.ensure_auth(client);rows=[];stop=False;previous=None;observed={}
        old_by_id={r['id']:r for r in old}
        unresolved={r['id']for r in old if r.get('result')not in sync.FINISHED_RESULTS
                    and not r.get('error_message') and any(n in(r['red_player_name'],r['blue_player_name'])for n in args.player)}
        for skip in range(0,5000,100):
            page=client.api('/matches/',{'skip':skip,'limit':100})
            if not isinstance(page,list):raise ValueError('Unexpected match list')
            for r in page:
                if previous is not None and r['id']>previous:raise ValueError('Incremental mode requires descending IDs')
                previous=r['id']
                observed[r['id']]=r;unresolved.discard(r['id'])
                if r['id']<=watermark:stop=True
                else:rows.append(r)
            if (stop and not unresolved) or len(page)<100:break
        changed=[r for mid,r in observed.items()if mid in old_by_id and r!=old_by_id[mid]]
        sync.write_json_atomic(root/'api_rows_recent.json',dict(queried_at=datetime.now(timezone.utc).isoformat(),
            since_snapshot=str(args.since),exclusive_match_id_watermark=watermark,rows=rows,
            refreshed_existing_rows=changed,unresolved_not_revalidated=sorted(unresolved)))
        merged={r['id']:r for r in old};merged.update(observed)
        sync.write_json_atomic(root/'api_rows_all.json',dict(queried_at=datetime.now(timezone.utc).isoformat(),
            note='Merged with fetched pages including changed existing IDs; older unobserved rows not revalidated.',rows=list(merged.values())))
        players=client.api('/players/',{'skip':0,'limit':100})
        sync.write_json_atomic(root/'players_snapshot.json',players)
        selected=[r for r in rows+changed if any(n in(r['red_player_name'],r['blue_player_name'])for n in args.player)]
        selection=dict(selected_match_ids=[r['id']for r in selected])if args.summary_only else dict(selected=selected)
        print(json.dumps(dict(root=str(root),new_rows=len(rows),changed_existing_rows=len(changed),unresolved_not_revalidated=sorted(unresolved),**selection),ensure_ascii=False),flush=True)
        if selected:
            parsed=sync.build_parser().parse_args(['sync','--download-root',str(root),
                *[a for name in args.player for a in('--player',name)],
                *[a for r in selected for a in('--match-id',str(r['id']))]])
            original=sync.iter_matches
            try:
                sync.iter_matches=lambda *_:iter(selected)
                sync.cmd_sync(client,cfg,parsed)
            finally:sync.iter_matches=original
    finally:client.close()

if __name__=='__main__':main()
