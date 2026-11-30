"""Regressions for leakage, false wins, repeated evidence and frozen candidates."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import evaluation_protocol as ep


def row(mid=1,own=245,enemy=50,side='red',score=(2,0),result=None):
    other='blue'if side=='red'else'red'
    if result is None:result='draw'if score[0]==score[1]else side+'_win'if score[0]>score[1]else other+'_win'
    return dict(id=mid,**{side+'_player_id':own,other+'_player_id':enemy,side+'_player_name':'candidate',other+'_player_name':'same_name',
        side+'_remaining':score[0],other+'_remaining':score[1]},result=result,created_at='2026-11-29T17:00:00',evaluation_id=1)


class ProtocolChecks(unittest.TestCase):
    def test_red_and_blue_scores_are_own_perspective(self):
        for side in('red','blue'):
            r=ep.normalize(row(side=side,score=(1,2)),245)
            self.assertEqual((r['result'],r['score'],r['side']),('loss',[1,2],side))

    def test_error_is_never_a_loss_or_a_draw(self):
        r=row();r['error_message']='timeout';n=ep.normalize(r,245)
        self.assertEqual(n['status'],'error');self.assertIsNone(n['result'])

    def test_conflicting_score_is_an_error(self):
        self.assertEqual(ep.normalize(row(result='blue_win'),245)['status'],'error')

    def test_fault_note_is_reviewed_instead_of_counted_as_clean_win(self):
        r=row();r['fault_note']='agent process exited'
        n=ep.normalize(r,245);self.assertEqual(n['status'],'error');self.assertIsNone(n['result'])

    def test_bad_score_is_an_error(self):
        for score in((None,2),(3,0),(True,0)):
            self.assertEqual(ep.normalize(row(score=score,result='red_win'),245)['status'],'error')

    def test_self_play_is_not_external_win(self):
        c=ep.counts([ep.normalize(row(enemy=245),245)])
        self.assertEqual(c['valid'],0);self.assertEqual(c['win'],0);self.assertEqual(c['self_play'],1)

    def test_latest_pending_does_not_fall_back_to_old_win(self):
        pending=row(2);pending['result']='running'
        cells,records=ep.latest_cells([row(),pending],245)
        self.assertEqual(cells[(50,'red')]['status'],'unfinished')

    def test_exact_opponent_id_and_side_required(self):
        b,_=ep.latest_cells([row(own=1)],1)
        a,_=ep.latest_cells([row(2,enemy=51),row(3,side='blue')],245)
        self.assertEqual(ep.pair_cells(b,a,{50,51}),( [], [] ))

    def test_duplicate_match_ids_do_not_create_extra_cells(self):
        cells,records=ep.latest_cells([row(),row()],245)
        self.assertEqual(len(cells),1)

    def test_seed_does_not_deduplicate_or_establish_equivalence(self):
        a=row();b=row(2);a['seed']=1;b['seed']=1
        cells,records=ep.latest_cells([a,b],245)
        self.assertEqual(len(records),2);self.assertEqual(cells[(50,'red')]['match_id'],2)

    def pairs(self):
        pairs=[]
        for pid in range(50,62):
            for side in('red','blue'):
                mid=len(pairs)+1
                b=ep.normalize(row(mid,own=1,enemy=pid,side=side,score=(2,2)),1)
                a=ep.normalize(row(mid+100,enemy=pid,side=side,score=(2,0)if pid==50 else(2,2)),245)
                b['trajectory_sha256']='b'+str(mid);a['trajectory_sha256']='a'+str(mid)
                pairs.append(dict(opponent_id=pid,side=side,baseline=b,candidate=a))
        return pairs

    def test_positive_balanced_sample_passes_development_screen(self):
        s=ep.summarize_pairs(self.pairs(),[])
        self.assertTrue(ep.gate(s,24,12)['passed'])

    def test_one_side_regression_cannot_hide_behind_overall_gain(self):
        pairs=self.pairs();pairs[-1]['candidate'].update(result='loss',score=[0,2])
        g=ep.gate(ep.summarize_pairs(pairs,[]),24,12)
        self.assertFalse(g['passed']);self.assertIn('blue_more_losses',g['reasons'])

    def test_two_zero_drop_is_reported_even_when_still_a_win(self):
        pairs=self.pairs();pairs[0]['baseline'].update(result='win',score=[2,0]);pairs[0]['candidate']['score']=[1,0]
        pairs[1]['baseline'].update(result='win',score=[2,0]);pairs[1]['candidate']['score']=[1,0]
        pairs[2]['candidate'].update(result='win',score=[1,0])
        g=ep.gate(ep.summarize_pairs(pairs,[]),24,12)
        self.assertIn('fewer_two_zero_wins',g['reasons'])

    def test_same_trajectory_under_many_names_is_not_many_samples(self):
        pairs=self.pairs()
        for p in pairs:
            p['baseline']['trajectory_sha256']='same_base';p['candidate']['trajectory_sha256']='same_candidate'
        s=ep.summarize_pairs(pairs,[])
        self.assertEqual(s['effective_trajectory_pairs'],1)
        self.assertFalse(ep.gate(s,24,12)['passed'])
        self.assertIsNone(s['score_delta']['interval95'])

    def test_missing_replays_cannot_pass_release_screen(self):
        pairs=self.pairs();pairs[0]['candidate'].pop('trajectory_sha256')
        g=ep.gate(ep.summarize_pairs(pairs,[]),24,12)
        self.assertIn('missing_replay_evidence',g['reasons'])

    def test_split_is_identity_based_not_outcome_based(self):
        self.assertEqual(ep.split_for(50,'seed'),ep.split_for(50,'seed'))
        values={ep.split_for(pid,'seed')for pid in range(100)}
        self.assertEqual(values,{'development','holdout'})


class FrozenWorkflow(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve();self.store=self.root/'evaluation';self.snapshot=self.root/'incoming/sample'
        self.snapshot.mkdir(parents=True)
        self.patch1=patch.object(ep,'ROOT',self.root);self.patch2=patch.object(ep,'STORE',self.store)
        self.patch1.start();self.patch2.start();self.addCleanup(self.patch1.stop);self.addCleanup(self.patch2.stop)
        ep.write(self.snapshot/'api_rows_all.json',dict(rows=[row()]))
        ep.write(self.snapshot/'players_snapshot.json',[dict(id=245)])
        ep.init_protocol(self.snapshot);ep.ingest(self.snapshot)
        self.source=self.root/'releases/frozen';self.source.mkdir(parents=True)
        (self.source/'player.py').write_text('class Player: pass\n',encoding='utf-8')
        self.archive=self.root/'candidate.zip';self.archive.write_bytes(b'fixture package bytes')

    def test_previously_seen_opponents_are_all_development(self):
        d=ep.read(self.store/'protocol_v1.json')
        self.assertEqual(d['historical_opponents']['50']['split'],'development')

    def test_protocol_cannot_be_overwritten(self):
        with self.assertRaises(ValueError):ep.init_protocol(self.snapshot)

    def test_unuploaded_candidate_stays_unverified(self):
        ep.register('test',self.source,self.archive)
        d=ep.report('test',self.snapshot)
        self.assertEqual(d['verdict'],'awaiting_platform_mapping')

    def test_normal_reports_do_not_expose_aggregate_holdout_outcomes(self):
        ep.register('test',self.source,self.archive)
        path=self.store/'candidates/test.json';candidate=ep.read(path);candidate['platform_player_id']=999;ep.write(path,candidate)
        ep.report('test',self.snapshot)
        report=ep.read(self.store/'reports/test.json')
        self.assertNotIn('all_observed',report)
        self.assertNotIn('platform_snapshot',report)
        self.assertNotIn('elo_score',report['platform_metadata'])

    def test_frozen_source_mutation_is_rejected(self):
        ep.register('test',self.source,self.archive)
        (self.source/'player.py').write_text('changed',encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'source changed'):ep.report('test',self.snapshot)

    def test_frozen_zip_mutation_is_rejected(self):
        ep.register('test',self.source,self.archive);self.archive.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'archive changed'):ep.report('test',self.snapshot)

    def test_diagnostic_mode_cannot_open_holdout(self):
        ep.register('test',self.source,self.archive)
        with self.assertRaisesRegex(ValueError,'cannot open'):ep.report('test',self.snapshot,True,240)

    def test_candidate_cannot_be_silently_reregistered(self):
        ep.register('test',self.source,self.archive)
        with self.assertRaises(ValueError):ep.register('test',self.source,self.archive)

    def test_old_late_discovered_identity_cannot_be_unseen_holdout(self):
        ep.write(self.snapshot/'api_rows_all.json',dict(rows=[row(1,enemy=99)]))
        state=ep.ingest(self.snapshot)
        self.assertEqual(state['opponents']['99']['split'],'development')

    def test_conflicting_api_duplicates_fail_loudly(self):
        ep.write(self.snapshot/'api_rows_all.json',dict(rows=[row(),row(score=(0,2))]))
        with self.assertRaises(ValueError):ep.snapshot_rows(self.snapshot)


if __name__=='__main__':unittest.main()
