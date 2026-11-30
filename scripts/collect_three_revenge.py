"""Complete three-version evidence using cached API rows and existing downloader."""
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
import platform_sync as sync


def main():
    root=Path(sys.argv[1]).resolve()
    rows=list({r['id']:r for r in json.loads((root/'api_rows_all.json').read_text(encoding='utf-8'))['rows']}.values())
    ids={237,240,245}
    existing={int(p.parent.name.split('_')[1])for p in (ROOT/'incoming').glob('*/match_*/replay.acmi')}
    selected=[r for r in rows if ids.intersection((r['red_player_id'],r['blue_player_id']))and r['id']not in existing]
    print(json.dumps(dict(missing_replays=len(selected),match_ids=[r['id']for r in selected])),flush=True)
    if not selected:return
    cfg=sync.load_config();cfg['download_root']=str(root);c=sync.Client(cfg)
    try:
        c.start();sync.ensure_auth(c)
        names={r[s+'_player_name']for r in selected for s in('red','blue')if r[s+'_player_id']in ids}
        args=sync.build_parser().parse_args(['sync','--download-root',str(root),
            *[a for n in names for a in('--player',n)],
            *[a for r in selected for a in('--match-id',str(r['id']))]])
        original=sync.iter_matches
        try:
            sync.iter_matches=lambda *_:iter(selected)
            sync.cmd_sync(c,cfg,args)
        finally:sync.iter_matches=original
    finally:c.close()


if __name__=='__main__':main()
