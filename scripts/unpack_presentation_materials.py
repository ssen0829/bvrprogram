"""Verify handoff evidence and optionally restore original relative paths."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]
EVIDENCE=ROOT/'handoff/presentation_materials/evidence'


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify-only',action='store_true')
    parser.add_argument('--group',choices=['platform','local_sources_and_results','merge8184_detailed','release_archives'])
    args=parser.parse_args()
    manifest=json.loads((EVIDENCE/'manifest.json').read_text(encoding='utf-8'))
    expected={r['path']:r for r in manifest['files']};verified=restored=0
    for a in manifest['archives']:
        if args.group and not a['path'].startswith(args.group+'_'):continue
        path=EVIDENCE/a['path']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==a['sha256'],path
        with zipfile.ZipFile(path)as z:
            for info in z.infolist():
                row=expected[info.filename];assert row['archive']==a['path']
                target=(ROOT/info.filename).resolve();assert target.is_relative_to(ROOT)
                data=z.read(info);assert len(data)==row['bytes']and hashlib.sha256(data).hexdigest()==row['sha256'],info.filename
                verified+=1
                if args.verify_only:continue
                if target.exists():
                    assert target.is_file()and hashlib.sha256(target.read_bytes()).hexdigest()==row['sha256'],f'Existing different file; refusing overwrite: {target}'
                else:
                    target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);restored+=1
    print(json.dumps(dict(verified=verified,restored=restored,verify_only=args.verify_only)))


if __name__=='__main__':main()
