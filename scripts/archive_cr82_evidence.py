"""Package only allowlisted read-only evidence; exclude all session material."""
import hashlib
import json
from pathlib import Path
import re
import zipfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    folder=ROOT/'incoming/cr82_review'
    files=[];records=[]
    source=json.loads((ROOT/'validation/cr82_platform_evidence.json').read_text(encoding='utf-8'))
    for p in sorted(folder.glob('match_*/metadata.json')):
        m=json.loads(p.read_text(encoding='utf-8'));items=[]
        for q in (p,p.parent/'replay.acmi'):
            raw=q.read_bytes()
            assert not re.search(rb'(?i)(authorization\s*[:=]|bvr_token|bearer\s+[A-Za-z0-9_.-]{16,})',raw),q
            entry=dict(path=q.relative_to(folder).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
            items.append(entry);files.append(q)
        assert items[1]['sha256']==m['files']['replay.acmi']['sha256']
        records.append(dict(match_id=m['match_id'],players=m['players'],side=m['our_side'],
            score=m['score'],result=m['our_result'],self_play=m['self_play'],elo=m['elo'],
            runtime_logs='unavailable: backend startup lines are not Player runtime logs',
            platform_logs=m['logs']['status'],files=items))
    manifest=dict(matches=records,duplicate_groups=source['duplicate_groups'],
        effective_independent_trajectories=source['effective_independent_trajectories'],
        security=dict(allowlist_only=True,no_credentials=True,no_browser_session=True,
                      no_platform_writes=True,no_permission_bypass=True))
    (folder/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    (folder/'README.md').write_text('# CR8.2 platform evidence\n\n68 records, 54 independent normalized trajectories including self games. '
        'Repeated records remain intact; do not treat them as independent samples. '
        'The manifest records red/blue identities, original scores, ELO, hashes and log availability. '
        'Raw metadata is unmodified. Browser sessions, configuration and cached API inventories are excluded. '
        'No Player runtime decision logs were available. Original downloader backend logs remain locally under shared_logs.\n',encoding='utf-8')
    files += [folder/'manifest.json',folder/'README.md']
    archive=folder/'cr82_evidence.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files:z.write(p,Path('cr82_review')/p.relative_to(folder))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for item in records:
            for f in item['files']:
                assert hashlib.sha256(z.read('cr82_review/'+f['path'])).hexdigest()==f['sha256']
        assert not any(any(s in n.lower()for s in ('_private','browser_profile','config.json','cookie'))for n in z.namelist())
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix('.zip.sha256').write_text(digest+'  '+archive.name+'\n',encoding='ascii')
    print(json.dumps(dict(path=str(archive),bytes=archive.stat().st_size,sha256=digest),indent=2))


if __name__=='__main__':main()
