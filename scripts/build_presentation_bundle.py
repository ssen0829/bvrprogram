"""Build allowlisted, hashed evidence shards for the presentation handoff."""
import hashlib
import json
from pathlib import Path
import re
import zipfile

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'handoff/presentation_materials/evidence'
BLOCK={'browser_profile','state','default','cache','__pycache__','local storage','session storage'}
DATA_NAMES={'metadata.json','metadata_evidence.json','evaluation.json','index.csv','index.json',
 'manifest.json','api_rows_all.json','README.md','selected_ids.json','backend.log',
 'players_snapshot.json','collection_summary.json','api_rows_cr78.json','selection.json',
 'api_rows_cr79.json','api_rows_all_latest.json','api_rows_cr81.json','selected_ids_latest.json',
 'champion_rows.json','api_rows_cr82.json','cr81_ids.json','replay.acmi'}
SECRET=re.compile(rb'eyJ[A-Za-z0-9_-]{12,}\.[A-Za-z0-9_-]{12,}\.[A-Za-z0-9_-]{12,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|(?:ghp_|github_pat_)[A-Za-z0-9_]{20,}|Bearer\s+[A-Za-z0-9._-]{16,}',re.I)


def safe(p):
    return not any(x.lower()in BLOCK for x in p.relative_to(ROOT).parts)


def data_files(root):
    return [p for p in root.rglob('*')if p.is_file()and safe(p)and p.name in DATA_NAMES]


def check(data,p):
    if SECRET.search(data):raise ValueError(f'Credential-like content: {p.relative_to(ROOT)}')
    if p.suffix=='.json':
        def walk(v):
            if isinstance(v,dict):
                for k,x in v.items():
                    if k.lower()in {'password','passwd','bvr_token','access_token','refresh_token','authorization','cookie','cookies','storage_state'}and x:
                        raise ValueError(f'Sensitive field in {p.relative_to(ROOT)}')
                    walk(x)
            elif isinstance(v,list):
                for x in v:walk(x)
        walk(json.loads(data))


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    assert not list(OUT.glob('*.zip')),'Do not overwrite an existing handoff bundle'
    experiment=ROOT/'experiments'
    summaries=[p for p in experiment.rglob('*')if p.is_file()and safe(p)and p.suffix in {'.py','.json','.md','.csv'}]
    detailed=[]
    for folder in experiment.glob('*_merge8184*'):
        detailed.extend(p for p in folder.rglob('*')if p.is_file()and safe(p)and p.suffix in {'.jsonl','.log','.acmi'})
    releases=[p for p in (ROOT/'dist').glob('*')if p.is_file()and(p.suffix in {'.zip','.sha256'}or p.name in {'version_index.json','README.md'})]
    groups={'platform':data_files(ROOT/'incoming')+data_files(ROOT/'platform_replays'),
            'local_sources_and_results':summaries,'merge8184_detailed':detailed,'release_archives':releases}
    manifest=dict(format=1,note='Original relative paths restored by unpack_presentation_materials.py. No browser state or platform config.',
                  files=[],archives=[],omitted=['Browser profiles and credentials','Platform config.json','Virtual environments and Docker images',
                  'Older local per-frame telemetry (summaries/sources retained)','Organizer PPT template not found locally','Final ranking screenshot and team member attribution not provided'])
    for group,files in groups.items():
        part=0;z=None;path=None
        def finish():
            if z:
                z.close();manifest['archives'].append(dict(path=path.name,bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        for p in sorted(set(files)):
            if z is None or z.fp.tell()>38*1024**2:
                finish();part+=1;path=OUT/f'{group}_{part:02d}.zip'
                z=zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=6)
            data=p.read_bytes()
            if p.suffix not in {'.zip','.sha256'}:check(data,p)
            rel=p.relative_to(ROOT).as_posix();z.writestr(rel,data)
            manifest['files'].append(dict(path=rel,archive=path.name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
        finish()
    for entry in manifest['archives']:
        with zipfile.ZipFile(OUT/entry['path'])as z:assert z.testzip()is None
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(files=len(manifest['files']),archives=manifest['archives']),indent=2))


if __name__=='__main__':main()
