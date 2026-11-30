"""Read leaderboard through the platform's rendered navigation and visible API."""
import argparse
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/platform_sync'))
import platform_sync as sync

def main():
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);args=p.parse_args()
    client=sync.Client(sync.load_config());captures=[]
    try:
        client.start();sync.ensure_auth(client);page=client.page()
        # Only keep JSON responses from the visible leaderboard request.
        def response(r):
            if '/api/' in r.url and any(s in r.url.lower()for s in ('leaderboard','ranking')):
                if r.status==200:
                    try:captures.append(dict(url=r.url,data=r.json()))
                    except Exception:pass
        page.on('response',response)
        page.get_by_text('排行榜',exact=True).first.wait_for(timeout=15000)
        if not page.url.endswith('/leaderboard'):
            page.get_by_text('排行榜',exact=True).first.click()
        page.locator('tbody').wait_for(timeout=15000)
        page.wait_for_function("document.querySelectorAll('tbody tr').length>0",timeout=15000)
        rows=page.locator('tbody tr').all_text_contents()
        data=dict(url=page.url,rows=rows,api_responses=captures)
        args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps(data,ensure_ascii=False))
    finally:client.close()

if __name__=='__main__':main()
