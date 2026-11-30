"""Curate final evidence shards; exclude sessions, configs and large raw frames."""
import hashlib
import html
import json
from pathlib import Path
import zipfile
ROOT=Path(__file__).resolve().parents[1]

def main():
    site=ROOT/'archive/final_20261130';out=ROOT/'archive/final_evidence';out.mkdir(exist_ok=True)
    tables={}
    for name in ('comparison','simulation'):
        tables[name]=json.loads((site/(name+'.tables.json')).read_text(encoding='utf-8'))[0]
    entries=json.loads((site/'leaderboard.all.json').read_text(encoding='utf-8'))
    tables['leaderboard']=[['Rank','ID','Player','Team','Elo','Matches','Wins','Losses','Draws']]+[
        [x['rank'],x['player']['id'],x['player']['name'],x['team_name'],x['player']['elo_score'],x['player']['total_matches'],x['player']['wins'],x['player']['losses'],x['player']['draws']]for x in entries]
    for name,rows in tables.items():
        content='<!doctype html><meta charset="utf-8"><title>'+name+'</title><style>body{font:15px sans-serif;padding:20px}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:7px}tr:nth-child(even){background:#eef3fa}th{position:sticky;top:0;background:#dde9f6}</style><h1>'+name+'</h1><table>'
        for i,row in enumerate(rows):
            tag='th'if i==0 else'td';content+='<tr>'+''.join('<'+tag+'>'+html.escape(str(x))+'</'+tag+'>'for x in row)+'</tr>'
        (site/(name+'.offline.html')).write_text(content+'</table>',encoding='utf-8')
    (site/'index.html').write_text('''<!doctype html><meta charset="utf-8"><title>BVR Final Archive</title><h1>BVR Final Archive / 2026-11-30</h1>
<ul><li><a href="leaderboard.offline.html">Final online standings (289)</a></li><li><a href="comparison.offline.html">Old/new comparison (153)</a></li><li><a href="simulation.offline.html">Simulation table (153)</a></li><li><a href="simulation.interactive.html">Original interactive simulation</a></li><li><a href="player-guide.html">Player guide</a></li><li><a href="scenario.html">Scenario</a></li><li><a href="guide.html">Competition guide</a></li><li><a href="../../reports/FINAL_PROJECT_SUMMARY.md">Project summary</a></li></ul>''',encoding='utf-8')
    manifest=json.loads((site/'manifest.json').read_text(encoding='utf-8'))
    manifest['files']=[dict(name=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())for p in sorted(site.iterdir())if p.is_file()and p.name!='manifest.json']
    (site/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    files=[]
    for d in (ROOT/'incoming').glob('*platform_202611*'):
        for p in d.rglob('*'):
            if p.is_file() and p.suffix in ('.json','.acmi','.log','.txt') and p.name not in ('config.json',):files.append(p)
    for d in (ROOT/'experiments').glob('*'):
        if not d.is_dir()or not any(s in d.name for s in ('reply321','commit322','initiative320','response319')):continue
        for p in d.rglob('*'):
            if p.is_file() and (p.name in ('manifest.json','matches.json','summary.json','result.json','REPORT.md')or ('agent_source'in p.parts and p.suffix in('.py','.json'))):files.append(p)
    files.extend(p for p in (ROOT/'dist').glob('*.zip'))
    files=sorted(set(files));shards=[];current=[];size=0
    for p in files:
        assert not any(s in p.parts for s in ('browser_profile','__pycache__'))
        if size+p.stat().st_size>65_000_000 and current:shards.append(current);current=[];size=0
        current.append(p);size+=p.stat().st_size
    if current:shards.append(current)
    records=[]
    for i,group in enumerate(shards,1):
        archive=out/f'evidence_{i:02d}.zip'
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED)as z:
            for p in group:z.write(p,p.relative_to(ROOT).as_posix())
        with zipfile.ZipFile(archive)as z:assert z.testzip()is None
        assert archive.stat().st_size<90_000_000
        records.append(dict(name=archive.name,bytes=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),files=[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())for p in group]))
    (out/'manifest.json').write_text(json.dumps(dict(shards=records,note='Curated incremental evidence, not all local frames. Extract at repository root; historical paths may already exist.'),ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(files=len(files),shards=len(shards),bytes=sum(x['bytes']for x in records))))

if __name__=='__main__':main()
