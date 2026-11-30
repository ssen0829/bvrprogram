"""Read-only offline capture of final standings; never saves headers or sessions."""
import csv
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
import platform_sync as sync

def main():
    out=ROOT/'archive/final_20261130';out.mkdir(parents=True,exist_ok=True)
    client=sync.Client(sync.load_config());captures=[];pages=[]
    try:
        client.start();page=client.page()
        def response(r):
            if r.status==200 and '/api/' in r.url and any(w in r.url for w in ('leaderboard','elo-sim')):
                try:captures.append(dict(url=r.url,data=r.json()))
                except Exception:pass
        page.on('response',response)
        for name,path in [('comparison','/elo-sim/compare'),('simulation','/elo-sim/'),('leaderboard','/leaderboard'),('guide','/guide')]:
            page.goto(client.base+path,wait_until='networkidle')
            text=page.locator('body').inner_text()
            if '/login' in page.url:
                pages.append(dict(name=name,url=page.url,status='login_required'));continue
            tables=page.locator('table').evaluate_all('(ts)=>ts.map(t=>Array.from(t.rows,r=>Array.from(r.cells,c=>c.innerText)))')
            (out/(name+'.txt')).write_text(text,encoding='utf-8')
            (out/(name+'.tables.json')).write_text(json.dumps(tables,ensure_ascii=False,indent=2),encoding='utf-8')
            for i,table in enumerate(tables):
                with (out/f'{name}.{i}.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(table)
            # Remove executable scripts and hidden form values from offline HTML.
            html=page.content()
            html=re.sub(r'<script\b[^>]*>[\s\S]*?</script>','',html,flags=re.I)
            html=re.sub(r'<input\b[^>]*>','',html,flags=re.I)
            (out/(name+'.html')).write_text(html,encoding='utf-8')
            page.screenshot(path=str(out/(name+'.png')),full_page=True)
            links=page.locator('a').evaluate_all('(xs)=>xs.map(x=>({text:x.innerText,url:x.href}))')
            pages.append(dict(name=name,url=page.url,status='captured',tables=len(tables),rows=[len(t) for t in tables],links=links))
        # Main leaderboard paginates. Fetch all pages through its observed API only.
        endpoint=next((x['url'].split('?')[0] for x in captures if '/api/leaderboard/' in x['url']),None)
        if endpoint:
            client.load_token()
            allrows=[]
            for skip in range(0,1000,100):
                data=client.api(endpoint.split('/api',1)[1],{'skip':skip,'limit':100})
                entries=data.get('entries',[]) if isinstance(data,dict) else data
                allrows.extend(entries)
                if len(entries)<100:break
            (out/'leaderboard.all.json').write_text(json.dumps(allrows,ensure_ascii=False,indent=2),encoding='utf-8')
        (out/'api_responses.json').write_text(json.dumps(captures,ensure_ascii=False,indent=2),encoding='utf-8')
    finally:client.close()
    manifest=dict(captured_at_utc=datetime.now(timezone.utc).isoformat(),pages=pages,
                  note='Final user-supplied screenshots are separate evidence; this is a later live capture. No session/cookies/headers saved.',files=[])
    for p in sorted(out.iterdir()):
        if p.is_file() and p.name!='manifest.json':manifest['files'].append(dict(name=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(output=str(out),pages=pages),ensure_ascii=False))

if __name__=='__main__':main()
