"""Resolve historical archive names after display-only release renaming."""
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def archive_path(original_name):
    if Path(original_name).name != original_name:
        raise ValueError('Expected an archive basename')
    index = ROOT / 'release_versions.json'
    if not index.exists():
        index = ROOT / 'dist/version_index.json'
    if index.exists():
        records = json.loads(index.read_text(encoding='utf-8'))['artifacts']
        for record in records:
            if original_name in (record['original_name'], record['current_name']):
                current = record['current_name']
                if Path(current).name != current:
                    raise ValueError('Invalid artifact index filename')
                return ROOT / 'dist' / current
    return ROOT / 'dist' / original_name


def record_rebuilt_archive(path):
    """Keep aliases/checksums current when the user explicitly rebuilds a ZIP."""
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix('.zip.sha256').write_text(digest+'  '+path.name+'\n',encoding='utf-8')
    index = ROOT / 'release_versions.json'
    if not index.exists():
        index = ROOT / 'dist/version_index.json'
    if not index.exists():
        return
    data = json.loads(index.read_text(encoding='utf-8'))
    for record in data['artifacts']:
        if record['current_name'] == path.name:
            record.setdefault('renamed_sha256',record['sha256'])
            record.update(sha256=digest,bytes=path.stat().st_size,
                          rebuilt_at=datetime.now(timezone.utc).isoformat())
            index.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
            (ROOT/'dist/version_index.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
            return
