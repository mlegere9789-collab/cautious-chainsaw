"""Q14 triage: the classifier names a cause for every FAIL, BLOCKED-INPUT and NOT-RUN item of the stored gate record, every record or owner cause has a register proposal that is integrated, the
dated search logs are what a real search of the pinned manual texts gives now, and the documented-expenditure table is what the accepted kit evidence lines give.

    python3 -m unittest discover -s tests/governance/gates -p 'test_q14_triage.py' -v"""
import json
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates'))
import q14_triage as T  # noqa: E402
import propose_q14_gaps as P  # noqa: E402
import q14_search_logs as S  # noqa: E402
import build_expenditure as X  # noqa: E402

RESULT = json.load(open(T.RESULT, encoding='utf-8'))
GOV = T.GOV
BAT, FORM = T.vb_tables()


class Triage(unittest.TestCase):
    def test_every_non_passing_item_has_a_cause(self):
        rows = T.tally(RESULT, BAT, FORM)
        self.assertEqual([k for k in rows if k.endswith('|unclassified')], [])
        c = RESULT['counts']
        self.assertEqual(sum(rows.values()), c['FAIL'] + c['BLOCKED-INPUT'] + c['NOT-RUN'])

    def test_the_cause_table_names_every_cause_the_classifier_returns(self):
        for k in T.tally(RESULT, BAT, FORM):
            self.assertIn(k.split('|')[2], T.CAUSE)

    def test_a_kind_is_declared_for_every_cause(self):
        for k, (kind, meaning, fix) in T.CAUSE.items():
            self.assertIn(kind, ('product', 'record', 'owner', '-'), k)
            self.assertTrue(meaning and fix, k)

    def test_the_classifier_is_total_and_deterministic_on_fabricated_items(self):
        it = {'check': 'Q14.9', 'result': 'FAIL', 'id': 'Q14/Q14.9/x', 'reason': 'x', 'evidence': {}}
        self.assertEqual(T.classify(it, {}, {}), 'unclassified')
        a = {'check': 'Q14.5', 'result': 'BLOCKED-INPUT', 'id': 'Q14/Q14.5/cs-x/default', 'reason': 'input missing: the verified battery table has no row for this battery', 'evidence': {}}
        self.assertEqual(T.classify(a, {}, {'cs-x': {'level': 'artillery_battalion'}}), 'table-row-in-formations-not-read')
        self.assertEqual(T.classify(a, {}, {}), 'unclassified')
        b = {'check': 'Q14.5', 'result': 'FAIL', 'id': 'Q14/Q14.5/us-y/default', 'reason': 'gun count: the count equals a verified total for every date the table has: []', 'evidence': {'layer_guns': {'status': 'not_drawn', 'count': None}}}
        self.assertEqual(T.classify(b, {'us-y': {'status': 'conflict'}}, {}), 'conflict-count-not-adopted')
        self.assertEqual(T.classify(b, {'us-y': {'status': 'verified'}}, {}), 'count-differs-by-date')
        b['evidence']['layer_guns'] = {'status': 'not_drawn', 'count': 6}
        self.assertEqual(T.classify(b, {'us-y': {'status': 'verified'}}, {}), 'count-stated-battery-not-drawn')

    def test_a_drill_state_the_product_can_play_but_no_real_piece_plays_is_a_scenario_gap_not_a_product_defect(self):
        it = {'check': 'Q14.7', 'result': 'FAIL', 'id': 'Q14/Q14.7/drill-state/11/default', 'reason': 'state 11 (Prolonge retire): the REAL scenario pieces play the state (the crowd driver run over every piece): real scenario pdf-recommended: 0 piece(s), 0 figure(s) of 14 serving piece(s) play it', 'evidence': {}}
        self.assertEqual(T.classify(it, {}, {}), 'drill-state-not-in-scenario')
        self.assertIn('drill-state-not-in-scenario', T.CAUSE); self.assertEqual(T.CAUSE['drill-state-not-in-scenario'][0], 'record')
        it['id'] = 'Q14/Q14.7/drill-state/12/default'; self.assertEqual(T.classify(it, {}, {}), 'drill-state-not-in-scenario')
        it['reason'] = 'state 10 (Canister variant): the product has no such variant'; it['id'] = 'Q14/Q14.7/drill-state/10/default'
        self.assertEqual(T.classify(it, {}, {}), 'drill-state-canister-variant-absent')

    def test_a_missing_manual_ocr_is_an_environment_class_and_a_window_fired_battery_is_its_own_class(self):
        o = {'check': 'Q14.4', 'result': 'NOT-RUN', 'id': 'Q14/Q14.4/x', 'reason': 'within the documented maximum (3, largest 2) but the manual phrases are not re-matched here (OCR text not on this machine)', 'evidence': {}}
        self.assertEqual(T.classify(o, {}, {}), 'manual-ocr-not-on-machine')
        o['result'] = 'FAIL'
        self.assertNotEqual(T.classify(o, {}, {}), 'manual-ocr-not-on-machine')         # a FAIL is never filed under the environment class
        f = {'check': 'Q14.5', 'result': 'FAIL', 'id': 'Q14/Q14.5/cs-x/default', 'evidence': {'layer_guns': {'status': 'drawn', 'count': 17}},
             'reason': 'gun count: the pieces whose fire the crowd driver builds equal the guns drawn for the battery: the crowd driver fires 10 piece(s); the layer draws 17 (status drawn)'}
        self.assertEqual(T.classify(f, {}, {}), 'fired-pieces-fewer-than-drawn')
        f['evidence']['layer_guns']['status'] = 'not_drawn'
        self.assertEqual(T.classify(f, {}, {}), 'fired-pieces-without-drawn-count')

    def test_the_written_triage_is_what_the_generator_gives(self):
        before = json.load(open(T.BEFORE, encoding='utf-8'))
        now = T.snapshot()                       # the scratch tally while horde/q14-triage-now.json exists (the committed Q14.json is rewritten by the chain rebuild), else the committed gate record
        self.assertEqual(open(T.OUT, encoding='utf-8', newline='').read(), T.render(now, before, T.load_base()), 'run python3 -I tools/bt/q14_triage.py')
        if not os.path.isfile(T.NOW):
            self.assertEqual(now, T.snapshot_of(T.RESULT))

    def test_the_before_snapshot_counts_the_first_full_record(self):
        before = json.load(open(T.BEFORE, encoding='utf-8'))
        self.assertEqual(before['counts']['FAIL'], 72)
        self.assertEqual(before['counts']['BLOCKED-INPUT'], 51)
        self.assertEqual(sum(before['rows'].values()), 72 + 51 + 1)
        self.assertFalse([k for k in before['rows'] if k.endswith('|unclassified')])


class Proposals(unittest.TestCase):
    def test_every_record_or_owner_cause_is_mapped_to_a_proposal_or_an_existing_entry(self):
        for cause, (kind, _, _) in T.CAUSE.items():
            if kind in ('record', 'owner'):
                self.assertIn(cause, P.MAP, cause)
        self.assertEqual([c for c in P.MAP if c not in T.CAUSE], [])
        for c in P.NOT_PROPOSED:
            self.assertEqual(T.CAUSE[c][0], 'product', c)

    def test_every_mapped_proposal_is_built_and_integrated_into_the_register(self):
        built = {e['id'] for e in P.build(RESULT)}
        idx = {e.get('proposed_id'): e for e in json.load(open(os.path.join(GOV, 'register_index.json'), encoding='utf-8'))}
        for cause, pid in P.MAP.items():
            if pid:
                self.assertIn(pid, built, cause)
                self.assertIn(pid, idx, '%s is not integrated: run tools/bt/register_from_proposed.py' % pid)
                self.assertEqual(idx[pid]['status'], 'open')

    def test_the_proposals_on_disk_are_what_the_generator_gives(self):
        for e in P.build(RESULT):
            fn = os.path.join(P.OUT, e['id'] + '.md')
            self.assertTrue(os.path.isfile(fn), fn)
            got = open(fn, encoding='utf-8').read()
            self.assertTrue(got.startswith('# %s: %s\n' % (e['id'], e['title'])), fn)

    def test_no_proposal_states_a_search_it_did_not_make(self):
        for e in P.build(RESULT):
            txt = dict(e['rows'])['Evidence searched']
            self.assertTrue(txt.startswith(P.OWED[:40]) or txt.startswith(P.LOGGED[:40]), e['id'])


class SearchLogs(unittest.TestCase):
    def test_a_search_log_exists_for_every_entry_the_searches_bear_on_and_is_what_the_search_gives_now(self):
        self.assertEqual(S.main(['--check']), 0, 'run python3 -I tools/bt/q14_search_logs.py')
        for eid in ('EG-ANIM-01',) + tuple(S.proposed_ids()[k] for k in ('q14-per-elevation-tables', 'q14-weapons-documented-tier-unsupported', 'q14-weapons-conflict-one-position', 'q14-weapons-gap-rows')):
            rows = json.load(open(os.path.join(S.LOGS, eid + '.json'), encoding='utf-8'))
            self.assertTrue(rows)
            for r in rows:
                self.assertIn(r['result'], ('found', 'negative', 'unreachable'))
                self.assertTrue(r['source_id'] and r['date_searched'] and r['locator'] if r['result'] != 'unreachable' else r['note'])

    def test_a_missing_or_changed_text_is_unreachable_and_never_negative(self):
        old = S.SRC['GIBBON-1860']
        try:
            S.SRC['GIBBON-1860'] = (old[0], '0' * 20)
            r = S.rows(['GIBBON-1860'], r'zzz', 'x')[0]
            self.assertEqual(r['result'], 'unreachable')
            S.SRC['GIBBON-1860'] = ('no-such-file.txt', old[1])
            self.assertEqual(S.rows(['GIBBON-1860'], r'zzz', 'x')[0]['result'], 'unreachable')
        finally:
            S.SRC['GIBBON-1860'] = old

    def test_the_rate_search_finds_the_minimum_drill_standard_and_no_maximum_for_the_musket(self):
        rows = {r['source_id']: r for r in json.load(open(os.path.join(S.LOGS, 'EG-ANIM-01.json'), encoding='utf-8'))}
        self.assertEqual(rows['HARDEE-1861b']['result'], 'found')
        self.assertIn('at least three rounds', rows['HARDEE-1861b']['note'])
        self.assertLess(len(rows['HARDEE-1861b']['note'].split('"')[1].split()), 15)


class Expenditure(unittest.TestCase):
    def test_the_table_is_what_the_accepted_evidence_lines_give(self):
        self.assertEqual(X.main(['--check']), 0, 'run python3 -I tools/bt/build_expenditure.py')

    def test_days_overlap_gives_no_total_and_a_single_line_gives_its_figure(self):
        self.assertEqual(len(X.days('1863-07-01/1863-07-03')), 3)
        self.assertTrue(X.days('1863-07-02') & X.days('1863-07-01/1863-07-03'))
        self.assertFalse(X.days('1863-07-02') & X.days('1863-07-03'))
        self.assertIsNone(X.days(None))
        doc = json.load(open(X.OUT, encoding='utf-8'))
        self.assertEqual(doc['batteries']['us-3c-art-4ny']['rounds_expended'], 240)           # Smith's 4th NY, the plan p. 79
        self.assertEqual(doc['batteries']['us-11c-art-13ny']['rounds_expended'], 850)         # Wheeler's 13th NY
        self.assertEqual(doc['batteries']['us-art-reserve-fitzhugh-6me']['rounds_expended'], 244 + 139)
        for b in doc['batteries'].values():
            for line in b['lines']:
                self.assertGreater(line['rounds_expended'], 0)
                self.assertTrue(line.get('source_id') and line.get('printed_page') is not None)


if __name__ == '__main__':
    unittest.main()
