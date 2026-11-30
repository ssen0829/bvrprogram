"""Check the current published tree; does not rewrite or audit Git history."""
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[1]
PATTERNS=[
    rb'eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}',
    rb'gh[pousr]_[A-Za-z0-9]{25,}',
    rb'-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----',
    rb'(?i)\b(?:C|D|E):[\\/](?:Users|bvrprogram|python)',
    rb'\b(?:10\.(?:\d{1,3}\.){2}\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b',
]


def main():
    paths=[]
    for p in ROOT.rglob('*'):
        rel=p.relative_to(ROOT)
        if any(x in rel.parts for x in ('.git','.tmp','dist','__pycache__','.venv'))or not p.is_file():continue
        if p.name in ('config.json','.env')or any(x in rel.parts for x in ('browser_profile','incoming','releases','archive','experiments')):
            raise ValueError('Unexpected public file: '+str(rel))
        if p.suffix in ('.zip','.whl','.acmi','.exe','.log'):raise ValueError('Unexpected artifact: '+str(rel))
        data=p.read_bytes()
        if any(re.search(pattern,data)for pattern in PATTERNS):raise ValueError('Review potentially private content: '+str(rel))
        paths.append(rel.as_posix())
        if p.suffix=='.md':
            text=data.decode('utf-8')
            for link in re.findall(r'\]\(([^)]+)\)',text):
                target=link.split('#')[0]
                if not target or '://'in target or target.startswith('mailto:'):continue
                if not (p.parent/unquote(target)).exists():raise ValueError(f'Broken link in {rel}: {target}')
    identity=json.loads((ROOT/'data/identity.json').read_text(encoding='utf-8'))
    for name,digest in identity['source_python_sha256'].items():
        if hashlib.sha256((ROOT/'agent'/name).read_bytes()).hexdigest()!=digest:raise ValueError('Source drift: '+name)
    records=json.loads((ROOT/'data/results.json').read_text(encoding='utf-8'))['records']
    row=next(r for r in records if r['player_id']==225)
    assert row['simulation_rank']==5 and row['simulation_elo']==1703.46
    assert len(list((ROOT/'agent').rglob('player.py')))==1
    history=json.loads((ROOT/'data/elo_history.json').read_text(encoding='utf-8'))
    finals={r['player_id']:r for r in records}
    for series in history['series']:
        matches=series['matches'];final=finals[series['player_id']]
        assert len(matches)==series['record_count']==final['online_matches']
        assert matches[0]['elo_before']==1500
        assert matches[-1]['elo_after']==final['online_elo']==series['final_elo']
        assert [m['game']for m in matches]==list(range(1,len(matches)+1))
        assert len({m['match_id']for m in matches})==len(matches)
        assert all(abs(b['elo_after']-a['elo_before'])<.03 for b,a in zip(matches,matches[1:]))
    print(json.dumps(dict(public_files=len(paths),frozen_source_verified=True,local_markdown_links_valid=True,
                         common_secret_patterns_found=False,scope='Current working tree only; Git history not rewritten.')))


if __name__=='__main__':main()
