"""Increase first-shot initiative only for head-on own-radar geometry."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]


def main():
    dst=ROOT/'experiments/initiative320/headon62';pkg='initiative320_headon62_core'
    shutil.copytree(ROOT/'releases/SkateGuard_v3_19_0',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'profile319_core').rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('profile319_core',pkg),encoding='utf-8')
    p=dst/pkg/'focus.py';s=p.read_text(encoding='utf-8')
    old='''        limit=30000 if self.is_cold(track,pid) else (
            (FIRST if not self.launched.get(pid,0) else FOLLOW)'''
    new='''        # Use the longer opening envelope only for a nearly head-on target.
        # Oblique, cold and follow-up exchanges keep the measured parent gates.
        first_limit=62000 if aspect is not None and aspect<=15 else FIRST
        limit=30000 if self.is_cold(track,pid) else (
            (first_limit if not self.launched.get(pid,0) else FOLLOW)'''
    assert s.count(old)==1;s=s.replace(old,new);p.write_text(s,encoding='utf-8')


if __name__=='__main__':main()
