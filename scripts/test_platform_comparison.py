"""Regression checks for comparable opponents, duplicate imports and bad data."""
import json
from pathlib import Path
import tempfile
import unittest
from compare_platform_versions import collect, compare


class ComparisonChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def write(self, match_id, player='CR7.7', opponent_id=10, side='red', self_play=False):
        folder = self.root / f'match_{match_id}'
        folder.mkdir(exist_ok=True)
        other = 'blue' if side == 'red' else 'red'
        data = dict(match_id=match_id, players={side:dict(id=53 if player=='CR7.6' else 80,name=player),
                    other:dict(id=opponent_id,name='opponent')},
                    score={side:0,other:2},result_platform=other+'_win',self_play=self_play,
                    elo={side+'_before':1800,side+'_after':1776})
        (folder/'metadata.json').write_text(json.dumps(data),encoding='utf-8')
        return folder, data

    def test_terminal_loss_is_platform_loss_even_without_replay(self):
        self.write(1)
        result = compare(collect([self.root],['CR7.7']),['CR7.7'])
        summary = result['versions']['CR7.7']
        self.assertEqual(summary['results'],dict(loss=1))
        self.assertEqual(summary['missing_replays'],1)
        self.assertEqual(summary['selected_elo_delta_sum'],-24)

    def test_only_same_opponent_id_and_side_are_matched(self):
        self.write(1,player='CR7.6')
        self.write(2,opponent_id=11)
        self.write(3,side='blue')
        self.assertEqual(compare(collect([self.root],['CR7.6','CR7.7']),['CR7.6','CR7.7'])['matched_groups'],[])
        self.write(4)
        result=compare(collect([self.root],['CR7.6','CR7.7']),['CR7.6','CR7.7'])
        self.assertEqual(len(result['matched_groups']),1)
        self.assertEqual(result['matched_groups'][0]['versions']['CR7.7']['match_ids'],[4])

    def test_imported_twice_does_not_double_count(self):
        self.write(1)
        rows=collect([self.root,self.root],['CR7.7'])
        self.assertEqual(len(rows),1)

    def test_self_play_excluded_from_external_total(self):
        self.write(1,self_play=True)
        result=compare(collect([self.root],['CR7.7']),['CR7.7'])
        self.assertEqual(result['versions']['CR7.7']['valid_external'],0)
        self.assertEqual(result['versions']['CR7.7']['self_play'],1)

    def test_conflicting_result_is_error_not_draw(self):
        folder,data=self.write(1)
        data['result_platform']='draw'
        (folder/'metadata.json').write_text(json.dumps(data),encoding='utf-8')
        result=compare(collect([self.root],['CR7.7']),['CR7.7'])
        self.assertEqual(len(result['errors']),1)
        self.assertEqual(result['versions']['CR7.7']['valid_external'],0)


if __name__ == '__main__':unittest.main()
