from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]

def main():
    dst=ROOT/'experiments/cr89/press_boundary'
    pkg='cr89_press_boundary_core'
    if not dst.exists():
        shutil.copytree(ROOT/'experiments/cr89/boundary',dst)
        (dst/'cr89_boundary_core').rename(dst/pkg)
    p=dst/'player.py'
    p.write_text(p.read_text(encoding='utf-8').replace('cr89_boundary_core',pkg),encoding='utf-8')
    p=dst/pkg/'settings.py'
    s=p.read_text(encoding='utf-8').replace("'threat_range_m': 60000","'threat_range_m': 48000").replace("'threat_ttc_s': 60","'threat_ttc_s': 48").replace("'urgent_range_m': 60000","'urgent_range_m': 48000")
    p.write_text(s,encoding='utf-8')

if __name__=='__main__':main()
