"""Tests of the recall of the gap search (tools/bt/kit_gap_recall.py, kit_gap_ctx2.py, kit_gap_alias.py, kit_gap_recall_check.py).
Run: python3 -I tests/governance/test_kit_gap_recall.py"""
import copy, os, re, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_gap_recall as R
import kit_gap_recall_check as RC
import kit_gap_ctx2 as X
import kit_gap_search2 as S
import kit_evidence_qc13 as Q


def fake_pop():
    pop = []
    for st in R.STRATA:
        for sd in R.SIDES:
            for i in range(40):
                pop.append({'id': '%s-%s-%d' % (st, sd, i), 'unit': 'u%d' % i, 'field': st, 'stratum': st, 'side': sd, 'kit_field': None, 'rel': 'r', 'offset': i, 'end': i + 5, 'group': 'g'})
    return pop


def fake_rec():
    return {'test': {'id': 'T1'}, 'limits': {'L1': {'short': 'a table whose columns the text layer lost.'}},
            'declared': {'strength': {'recall': 0.5, 'interval': [0.4, 0.6], 'found': 150, 'n': 300, 'limits': ['L1']}, 'flags': {'recall': 0.9, 'interval': [0.8, 0.95], 'found': 27, 'n': 30, 'limits': []},
                         'arms': {'recall': 0.8, 'interval': [0.7, 0.9], 'found': 24, 'n': 30, 'limits': []}}}


def gap(field='strength', kf=None):
    return {'type': 'gap', 'id': 'g:0001', 'unit_id': 'x', 'field': field, 'kit_field': kf, 'result': 'not_found', 'note': 'Searched.', 'scope': {'index': 'i'}}


class Sampling(unittest.TestCase):
    def test_quotas_split_the_sample_over_the_strata_and_both_sides(self):
        q = R.quotas(300)
        self.assertEqual(sum(q.values()), 300)
        self.assertEqual(len({k[0] for k in q}), 9)
        for st in R.STRATA:
            self.assertLessEqual(abs(q[(st, 'us')] - q[(st, 'cs')]), 1)

    def test_a_draw_is_seeded_and_stratified(self):
        pop = fake_pop()
        a, b = R.draw(pop, 300, 7), R.draw(pop, 300, 7)
        self.assertEqual([p['id'] for p in a], [p['id'] for p in b])
        self.assertNotEqual([p['id'] for p in a], [p['id'] for p in R.draw(pop, 300, 8)])
        self.assertEqual(len(a), 300)
        self.assertEqual({(p['stratum'], p['side']) for p in a}, {(s, d) for s in R.STRATA for d in R.SIDES})

    def test_a_short_stratum_gives_its_shortfall_to_the_other_side(self):
        pop = [p for p in fake_pop() if not (p['stratum'] == 'horses' and p['side'] == 'cs' and int(p['id'].rsplit('-', 1)[1]) >= 5)]
        got = R.draw(pop, 300, 3)
        self.assertEqual(sum(1 for p in got if p['stratum'] == 'horses'), 34 if R.STRATA.index('horses') < 3 else 33)

    def test_the_sample_leaves_out_excluded_lines(self):
        pop = fake_pop()
        first = R.draw(pop, 300, 11)
        again = R.draw(pop, 300, 11, exclude=[p['id'] for p in first])
        self.assertFalse({p['id'] for p in first} & {p['id'] for p in again})

    def test_summary_counts_found_per_field_and_side(self):
        res = [{'stratum': 'strength', 'side': 'us', 'engine': True, 'context': True, 'by': ['own']}, {'stratum': 'strength', 'side': 'cs', 'engine': False, 'context': False, 'by': []}]
        s = R.summarize(res)
        self.assertEqual(s['all']['found'], 1)
        self.assertEqual(s['by_field']['strength']['n'], 2)
        self.assertEqual(s['by_field_side']['strength/cs']['found'], 0)
        self.assertEqual(s['by_mechanism'], {'own': 1})

    def test_interval_of_a_recall(self):
        lo, hi = R.interval(199, 300)
        self.assertTrue(0.60 < lo < 0.61 and 0.71 < hi < 0.72, (lo, hi))

    def test_population_is_quotes_of_the_text_layer_of_both_sides(self):
        pop = R.population(['us-cav', 'cs-cav'])
        self.assertTrue({p['side'] for p in pop} == {'us', 'cs'})
        for p in pop[:40]:
            self.assertIn(p['stratum'], R.STRATA + R.EXTRA_STRATA)
            self.assertTrue(os.path.isfile(os.path.join(R.ROOT, p['rel'])))


class Declared(unittest.TestCase):
    def test_strata_of_a_gap(self):
        self.assertEqual(RC.gap_strata(gap('dress', 'flag_or_instrument')), ['flags'])
        self.assertEqual(RC.gap_strata(gap('dress', 'shoes')), ['dress'])
        self.assertEqual(RC.gap_strata(gap('arms', 'bayonet')), ['arms'])

    def test_stamp_gives_scope_and_note_and_is_idempotent(self):
        g = gap()
        self.assertTrue(RC.stamp(g, fake_rec()))
        self.assertEqual(g['scope']['recall']['by_field']['strength'], [50.0, 40.0, 60.0, 150, 300])
        self.assertIn('Recall of the search', g['note'])
        self.assertIn('50.0%', g['note'])
        self.assertIn('not absent from the held texts', g['note'])
        self.assertIn('a table whose columns the text layer lost', g['note'])
        n = g['note']
        self.assertFalse(RC.stamp(g, fake_rec()))
        self.assertEqual(g['note'], n)
        self.assertEqual(RC.recall_findings(g, fake_rec()), [])

    def test_a_gap_without_the_recall_is_an_error_of_the_scope_rule(self):
        out = RC.recall_findings(gap(), fake_rec())
        self.assertEqual([c for c, _m in out], ['GAP_SCOPE_DECLARED'])

    def test_a_changed_figure_is_found_out(self):
        g = gap()
        RC.stamp(g, fake_rec())
        g['scope']['recall']['by_field']['strength'][0] = 90.0
        self.assertEqual([c for c, _m in RC.recall_findings(g, fake_rec())], ['GAP_SEARCH_ALL_SOURCES'])
        g2 = gap()
        RC.stamp(g2, fake_rec())
        g2['note'] = g2['note'].replace('50.0%', '95.0%')
        self.assertEqual([c for c, _m in RC.recall_findings(g2, fake_rec())], ['GAP_SEARCH_ALL_SOURCES'])

    def test_a_field_without_a_declared_recall_is_an_error(self):
        g = gap('horses')
        RC.stamp(g, fake_rec())
        self.assertTrue(any('no recall is declared' in m for _c, m in RC.recall_findings(g, fake_rec())))

    def test_only_not_found_gaps_are_read(self):
        g = gap()
        g['result'] = 'host_blocked'
        self.assertEqual(RC.recall_findings(g, fake_rec()), [])
        self.assertFalse(RC.stamp(g, fake_rec()))

    def test_the_checker_reads_the_scope_key(self):
        self.assertIn('recall', Q.SCOPE_KEYS)
        self.assertEqual(Q.gap_recall_findings({'type': 'evidence'}), [])


class Hooks(unittest.TestCase):
    def test_the_appliers_of_a_search_stamp_the_gaps_they_write(self):
        import inspect
        import kit_gap_search_cs as C
        self.assertIn('RC.stamp(g)', inspect.getsource(S.cmd_apply))
        self.assertIn('RC.stamp(g)', inspect.getsource(C.cs_apply))

    def test_the_declared_record_covers_every_field_of_every_gap(self):
        rec = RC.load_recall()
        if not rec:
            self.skipTest('no declared test')
        import kit_gap_search as G1
        for g, o in G1.load_gaps():
            if o.get('result') == 'not_found':
                for st in RC.gap_strata(o):
                    self.assertIn(st, rec['declared'], o['id'])
        for st, d in rec['declared'].items():
            for l in d['limits']:
                self.assertIn(l, rec['limits'])
            self.assertLessEqual(d['interval'][0], d['recall'])
            self.assertGreaterEqual(d['interval'][1], d['recall'])

    def test_the_declared_test_is_a_sample_of_its_own_population(self):
        rec = RC.load_recall()
        if not rec:
            self.skipTest('no declared test')
        self.assertEqual(rec['test']['n'], 300)
        import gzip, hashlib
        raw = gzip.open(os.path.join(os.path.dirname(RC.RECALL_FILE), 'gap-recall-population.json.gz')).read()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), rec['test']['population']['sha256'])
        import json
        pop = json.loads(raw.decode('utf-8'))
        ids = {p['id'] for p in pop}
        for row in rec['lines']:
            self.assertIn(row[0], ids)
        main = [r for r in rec['lines'] if r[2] != 'roster']
        self.assertEqual(len(main), 300)
        again = R.draw(pop, 300, rec['test']['seed'])
        self.assertEqual(sorted(p['id'] for p in again), sorted(r[0] for r in main))


class Mechanisms(unittest.TestCase):
    def test_slips_of_the_text_layer_in_a_number_and_an_ordinal(self):
        t = 'the 14l8t Pennsylvania, and IGth North Carolina and Ist Minnesota'
        n = X.ocr_norm(t)
        self.assertEqual(len(n), len(t))
        self.assertEqual(n, 'the 141st Pennsylvania, and 16th North Carolina and 1st Minnesota')

    def test_surnames_equal_but_for_ocr(self):
        self.assertTrue(X.ocr_eq('Gamett', 'Garnett'))
        self.assertTrue(X.ocr_eq('Eowley', 'Rowley'))
        self.assertFalse(X.ocr_eq('Ward', 'Wood'))

    def test_line_breaks_are_blanks_of_the_same_length(self):
        t = 'small\narms\n\nnew'
        f = X.flat(t)
        self.assertEqual(len(f), len(t))
        self.assertEqual(f, 'small arms\n\nnew')

    def test_cue_words_read_a_run_of_blanks_and_the_item_vocabulary(self):
        rx = re.compile('arms')
        with X._SpaceTolerant():
            self.assertTrue(S.CUE[('arms', 'weapon')].search('small  arms'))
            self.assertTrue(S.item_hits('Nearly all of our small arms had been taken from the enemy.', 'arms', 'weapon', re.compile('arms\\b')))
        self.assertFalse(S.CUE[('arms', 'weapon')].search('small  arms'))

    def test_battery_by_letters_and_state_in_a_list_of_the_reports(self):
        t = "Walcott's (C, Massachusetts Artillery, six 12-pounders)"
        m = X.BATT_LET.search(t)
        self.assertEqual((m.group(2), X._state_key(m.group(4))), ('C', 'massachusetts'))

    def test_heading_ordinals(self):
        self.assertEqual(X._ord('thied'), 3)
        self.assertEqual(X._ord('Second'), 2)
        self.assertIsNone(X._ord('zzzz'))

    def test_state_headings_of_a_list_of_officers(self):
        states = X._states()
        self.assertEqual(states.get('new york'), 'new york')
        m = X.LIST_REG.search('Capt. Ambrose N. Baldwin, 80th Infan-')
        self.assertEqual(int(m.group(1)), 80)

    def test_a_rank_and_a_surname_pattern_for_a_commander_of_a_battery(self):
        rx = re.compile(X.RANK_SURNAME % 'Macon')
        self.assertTrue(rx.search('Captain [M. C] Macon had 3 men killed'))
        self.assertFalse(rx.search('the Maconville road'))

    def test_a_report_by_the_commander_names_the_unit_of_its_scope(self):
        self.assertTrue(S.scan_names("commanding Garnett's brigade", S.name_regex({'Garnett'})))


class Aliases(unittest.TestCase):
    def test_the_table_names_its_passages(self):
        import kit_gap_alias as A
        t = A.load()
        for a in t['aliases']:
            self.assertGreaterEqual(len(a['passages']), 1)
            self.assertGreaterEqual(a['ties'], 3)
            self.assertGreaterEqual(a['texts'], 2)
            self.assertTrue(os.path.isfile(os.path.join(ROOT, a['passages'][0]['source'])))

    def test_phrase_of_a_nickname(self):
        import kit_gap_alias as A
        m = A.PHRASE.search('and the Iron Brigade held the ridge')
        self.assertEqual(m.group(1), 'Iron')


if __name__ == '__main__':
    unittest.main()
