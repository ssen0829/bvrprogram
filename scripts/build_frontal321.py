"""Development ablation: widen a confirmed shooter's follow-up only head-on."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]

def main():
    dst=ROOT/'experiments/reply321/frontal'
    shutil.copytree(ROOT/'experiments/reply321/range',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'reply321_range_core').rename(dst/'reply321_frontal_core')
    p=dst/'player.py'
    p.write_text(p.read_text(encoding='utf-8').replace('reply321_range_core','reply321_frontal_core'),encoding='utf-8')
    p=dst/'reply321_frontal_core/focus.py'
    s=p.read_text(encoding='utf-8')
    old="54000 if track.name in getattr(self,'reply_profiles',{}) else FOLLOW"
    assert old in s
    p.write_text(s.replace(old,"54000 if track.name in getattr(self,'reply_profiles',{}) and aspect is not None and aspect<=15 else FOLLOW"),encoding='utf-8')

if __name__=='__main__':main()
