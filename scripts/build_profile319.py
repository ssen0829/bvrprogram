"""Record first confirmed geometry per target, preserving frontal exchanges."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]


def main():
    dst=ROOT/'experiments/response319/profile';pkg='response319_profile_core'
    shutil.copytree(ROOT/'experiments/response319/oblique',dst,
                    ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    old='response319_oblique_core';(dst/old).rename(dst/pkg)
    p=dst/'player.py';p.write_text(p.read_text(encoding='utf-8').replace(old,pkg),encoding='utf-8')
    p=dst/pkg/'learned.py';s=p.read_text(encoding='utf-8')
    s=s.replace('        self.response_probes = {}','        self.response_probes = {}\n        self.response_first_aspects = {}')
    s=s.replace('            active_response=target in self.observed_enemy_shooters',
                '            self.response_first_aspects.setdefault(target,initial_aspect)\n            active_response=target in self.observed_enemy_shooters')
    oldblock='''            # Preserve the symmetric head-on exchange and later volleys. Only
            # the first confirmed oblique shot supplies the new active profile.
            if active_response and not (initial_aspect is not None and
                    INITIAL_ASPECT_MAX < initial_aspect <= 60 and self.launched.get(pid,0)==1):continue'''
    newblock='''            # Keep the inherited policy for initially head-on opponents.
            # Profile each target, not each jet: a wingman or a later volley
            # can provide further evidence for an initially oblique opponent.
            first_aspect=self.response_first_aspects[target]
            if active_response and not (first_aspect is not None and
                    INITIAL_ASPECT_MAX < first_aspect <= 60):continue'''
    assert oldblock in s;s=s.replace(oldblock,newblock)
    p.write_text(s,encoding='utf-8')


if __name__=='__main__':main()
