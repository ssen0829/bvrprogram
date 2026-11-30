"""Isolate a later escape trigger while retaining the terminal defense override."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]


def main():
    dst=ROOT/'experiments/cr88/defense48';pkg='defense48_core'
    shutil.copytree(ROOT/'releases/SkateGuard_v3_15_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'merge315_core').rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('merge315_core',pkg),encoding='utf-8')
    p=dst/pkg/'settings.py';s=p.read_text(encoding='utf-8')
    s=s.replace("'threat_range_m': 60000","'threat_range_m': 48000").replace("'threat_ttc_s': 60","'threat_ttc_s': 48").replace("'urgent_range_m': 60000","'urgent_range_m': 48000")
    p.write_text(s,encoding='utf-8')


if __name__=='__main__':main()
