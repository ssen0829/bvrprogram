"""Wait through the opponent missile-support window before widening follow-up."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]


def main():
    dst=ROOT/'experiments/commit322/delayed';pkg='commit322_core'
    shutil.copytree(ROOT/'experiments/reply321/range',dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'reply321_range_core').rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace('reply321_range_core',pkg),encoding='utf-8')
    p=dst/pkg/'focus.py';s=p.read_text(encoding='utf-8')
    old="track.name in getattr(self,'reply_profiles',{})"
    assert old in s
    p.write_text(s.replace(old,"self._committed_reply(track.name)"),encoding='utf-8')
    p=dst/pkg/'reply.py';s=p.read_text(encoding='utf-8')
    s+='''
    def _committed_reply(self,target):
        profile=self.reply_profiles.get(target)
        if not profile:return False
        # Preserve the baseline envelope through the inherited 35s support window.
        return self.time-profile['time']>=35
'''
    p.write_text(s,encoding='utf-8')


if __name__=='__main__':main()
