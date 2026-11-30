"""Keep head-on/passive 3.18 behavior; adapt only first oblique active responses."""
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]


def main():
    dst=ROOT/'experiments/response319/oblique'
    pkg='response319_oblique_core'
    shutil.copytree(ROOT/'releases/SkateGuard_v3_18_0',dst,
                    ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (dst/'recovery318_core').rename(dst/pkg)
    p=dst/'player.py'
    p.write_text(p.read_text(encoding='utf-8').replace('recovery318_core',pkg),encoding='utf-8')
    p=dst/pkg/'learned.py';s=p.read_text(encoding='utf-8').replace('PASSIVE_ONLY=True\n','')
    old="            if PASSIVE_ONLY and target in self.observed_enemy_shooters:continue"
    new="""            active_response=target in self.observed_enemy_shooters
            # Preserve the symmetric head-on exchange and later volleys. Only
            # the first confirmed oblique shot supplies the new active profile.
            if active_response and not (initial_aspect is not None and
                    INITIAL_ASPECT_MAX < initial_aspect <= 60 and self.launched.get(pid,0)==1):continue
            aspect_limit=60 if active_response else INITIAL_ASPECT_MAX"""
    assert s.count(old)==1;s=s.replace(old,new)
    s=s.replace('initial_aspect<=INITIAL_ASPECT_MAX','initial_aspect<=aspect_limit')
    s=s.replace('requested=requested,initial_aspect=initial_aspect,current_aspect=aspect)',
                'requested=requested,initial_aspect=initial_aspect,current_aspect=aspect,active_response=active_response)')
    s=s.replace("if WITHDRAW and target in self.evasive_targets and self.range_to(pid,track)<=GATE:",
                "if (WITHDRAW and target in self.evasive_targets and self.range_to(pid,track)<=GATE\n                    and not self.response_evidence.get(target,{}).get('active_response')):")
    p.write_text(s,encoding='utf-8')


if __name__=='__main__':main()
