"""Validate archived hashes, ZIP members, and common credential patterns."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zipfile
ROOT=Path(__file__).resolve().parents[1]
PATTERNS=[rb'eyJ[a-zA-Z0-9_-]{15,}\.[a-zA-Z0-9_-]{15,}\.[a-zA-Z0-9_-]{10,}',
          rb'gh[pousr]_[A-Za-z0-9]{25,}',rb'-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----']
def scan(data,name):
    assert not any(re.search(p,data)for p in PATTERNS),'Possible credential: '+name

def main():
    site=ROOT/'archive/final_20261130';manifest=json.loads((site/'manifest.json').read_text(encoding='utf-8'))
    for f in manifest['files']:
        p=site/f['name'];data=p.read_bytes()
        assert len(data)==f['bytes'] and hashlib.sha256(data).hexdigest()==f['sha256'],str(p)
        scan(data,str(p))
    evidence=ROOT/'archive/final_evidence';records=json.loads((evidence/'manifest.json').read_text(encoding='utf-8'))
    members=0
    for shard in records['shards']:
        p=evidence/shard['name'];assert hashlib.sha256(p.read_bytes()).hexdigest()==shard['sha256']
        with zipfile.ZipFile(p)as z:
            assert z.testzip()is None
            assert set(z.namelist())=={f['path']for f in shard['files']}
            for f in shard['files']:
                name=f['path'];data=z.read(name)
                assert not any(s in name.lower()for s in ('browser_profile','/config.json','.env','cookie'))
                assert not name.startswith('/') and '..'not in Path(name).parts
                assert len(data)==f['bytes']and hashlib.sha256(data).hexdigest()==f['sha256']
                scan(data,name);members+=1
    staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode('utf-8').split('\0')
    for name in filter(None,staged):
        p=ROOT/name
        assert not any(s in name.lower()for s in ('browser_profile','/config.json','.env','cookie'))
        assert p.stat().st_size<90_000_000,name
        scan(p.read_bytes(),name)
    report=dict(website_files=len(manifest['files']),evidence_shards=len(records['shards']),evidence_members=members,
                hashes_verified=True,zip_integrity_verified=True,common_credential_scan_passed=True,
                scope='Pattern scan, not a proof of absence of arbitrary secrets. No session/header capture performed.')
    (ROOT/'validation/final_archive_checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report))

if __name__=='__main__':main()
