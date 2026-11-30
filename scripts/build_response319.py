"""Isolated response-learning ablations of frozen 3.18; no historical edits."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]


def main():
    for name, replacements in {
        'active': [('PASSIVE_ONLY=True', 'PASSIVE_ONLY=False')],
        'active60': [('PASSIVE_ONLY=True', 'PASSIVE_ONLY=False'),
                     ('INITIAL_ASPECT_MAX=15', 'INITIAL_ASPECT_MAX=60')],
        'active60nowithdraw': [('PASSIVE_ONLY=True', 'PASSIVE_ONLY=False'),
                               ('INITIAL_ASPECT_MAX=15', 'INITIAL_ASPECT_MAX=60'),
                               ('WITHDRAW=35', 'WITHDRAW=0')],
    }.items():
        dst = ROOT/'experiments/response319'/name
        pkg = 'response319_'+name+'_core'
        shutil.copytree(ROOT/'releases/SkateGuard_v3_18_0', dst,
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        (dst/'recovery318_core').rename(dst/pkg)
        p = dst/'player.py'
        p.write_text(p.read_text(encoding='utf-8').replace('recovery318_core', pkg), encoding='utf-8')
        p = dst/pkg/'learned.py'
        text = p.read_text(encoding='utf-8')
        for old, new in replacements:
            assert text.count(old) == 1
            text = text.replace(old, new)
        p.write_text(text, encoding='utf-8')


if __name__ == '__main__':
    main()
