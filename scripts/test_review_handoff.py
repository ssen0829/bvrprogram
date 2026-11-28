"""Synthetic evidence cases: terminal score, hash errors, and frame references."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from review_cr76_handoff import review, references


class HandoffChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        folder = self.root / 'match_1'
        folder.mkdir()
        replay = folder / 'replay.acmi'
        replay.write_text('FileType=text/acmi/tacview\n#10\n'
            '1,T=2|48|9000,Type=Air+FixedWing+Aircraft,CallSign=blue_1,Color=Blue,MissileCount=3,ManeuverType=EXTEND\n'
            '2,T=2|48|9000,Type=Missile+Active,Launcher=red_1,Target=blue_1,Color=Red\n'
            '#11\n', encoding='utf-8')
        meta = dict(cr76_side='blue', players={'red': dict(name='opponent')},
            result=dict(cr76='loss', platform='red_win'), score=dict(red=2, blue=0),
            elo=dict(blue_delta=-24), runtime_logs=dict(status='missing'))
        (folder / 'metadata_evidence.json').write_text(json.dumps(meta), encoding='utf-8')
        files = {}
        for p in folder.iterdir():
            files[p.name] = dict(path=p.relative_to(self.root).as_posix(),
                sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        (self.root / 'manifest.json').write_text(json.dumps(dict(matches=[dict(match_id=1, files=files)])), encoding='utf-8')

    def test_terminal_loss_uses_platform_score(self):
        result = review(self.root)
        match = result['matches'][0]
        self.assertEqual(match['score']['blue'], 0)
        self.assertEqual(match['result']['cr76'], 'loss')
        self.assertEqual(match['aircraft']['blue_1']['last']['sim_time'], 10)
        # No alive/dead classification from end-minus-last, or invented kill labels.
        self.assertNotIn('alive_at_end', match['aircraft']['blue_1'])
        self.assertNotIn('hit', match['shots'][0])

    def test_tampered_file_is_rejected(self):
        with (self.root / 'match_1/replay.acmi').open('a') as stream:
            stream.write('#12\n')
        with self.assertRaisesRegex(ValueError, 'Hash mismatch'):
            review(self.root)

    def test_frames_are_not_seconds(self):
        refs = references(self.root / 'match_1/replay.acmi')
        self.assertEqual(refs['1', 10], dict(line=3, frame_index=0, sim_time=10))

    def test_identical_trajectory_is_grouped(self):
        p = self.root / 'manifest.json'
        data = json.loads(p.read_text())
        data['matches'].append(data['matches'][0])
        p.write_text(json.dumps(data), encoding='utf-8')
        result = review(self.root)
        self.assertEqual(result['record_count'], 2)
        self.assertEqual(result['unique_trajectories'], 1)

    def test_new_player_schema_is_supported(self):
        p = self.root / 'match_1/metadata_evidence.json'
        data = json.loads(p.read_text())
        data['cr77_side'] = data.pop('cr76_side')
        data['result']['cr77'] = data['result'].pop('cr76')
        p.write_text(json.dumps(data), encoding='utf-8')
        manifest = self.root / 'manifest.json'
        info = json.loads(manifest.read_text())
        info['matches'][0]['files'][p.name]['sha256'] = hashlib.sha256(p.read_bytes()).hexdigest()
        manifest.write_text(json.dumps(info), encoding='utf-8')
        result = review(self.root, 'CR7.7')
        self.assertEqual(result['player'], 'CR7.7')
        self.assertEqual(result['selected_results'], {'loss': 1})


if __name__ == '__main__':
    unittest.main()
