"""Tests of the QC-20 mechanical rules, part A, of the kit evidence checker (tools/bt/kit_evidence_qc20a.py, hooked in kit_evidence_check.py):
NOTE_NO_ANCHOR_TIE, NOTE_ASOF_UNSET_STALE, NOTE_COLUMN_GLOSS, MOMENT_NOT_PRINTED, NAME_GIVEN_OUTSIDE_DOC, NOTE_PARTS_SUM, VALUE_NOTE_OTHER_PASSAGE, MUSICIAN_SCOPE_UNSTATED, STRAY_ANCHOR_NAME.
The defect fixtures are the lines as the kit held them at the QC-20 snapshot 21bd7538 (tests/governance/fixtures/qc20a_defect_lines.json).
The population test reads the committed evidence files: the nine rules have no unwaived hit in the 26 groups (MOMENT_NOT_PRINTED is read with the source text where the volume is held under tmp/).
Run: python3 -I tests/governance/test_kit_evidence_qc20a.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc20a as Q
import kit_evidence_rules as RU

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc20a_defect_lines.json'), encoding='utf-8'))


def codes(o, raw=None, start=None, end=None):
    return sorted({c for c, _m in Q.line_findings(o, raw, start, end)})


class SnapshotLines(unittest.TestCase):
    CASES = {'NOTE_NO_ANCHOR_TIE': ['us-3c-1d:0218', 'us-art-corps:0256', 'us-3c-1d:0225'], 'NOTE_ASOF_UNSET_STALE': ['army-hq:0086', 'us-2c-2d3d:0209'], 'NOTE_COLUMN_GLOSS': ['us-3c-1d:0137', 'us-6c:0182'],
             'NAME_GIVEN_OUTSIDE_DOC': ['cs-rodes:0214', 'us-6c:0109', 'cs-early:0121'], 'VALUE_NOTE_OTHER_PASSAGE': ['us-1c:0623'],
             'MUSICIAN_SCOPE_UNSTATED': ['army-hq:0217', 'army-hq:0229'], 'STRAY_ANCHOR_NAME': ['us-3c-1d:0056', 'us-3c-1d:0285']}

    def test_each_defect_line_is_found(self):
        for code, ids in self.CASES.items():
            for i in ids:
                self.assertIn(code, codes(L[i]), '%s on %s' % (code, i))

    def test_the_nine_rules_are_registered(self):
        for c in Q.CODES:
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'error')


class Moment(unittest.TestCase):
    base = {'type': 'evidence', 'id': 't:0001', 'field': 'guns', 'tier': 'documented', 'quote': 'Stevens battery'}
    raw = 'The batteries passed through the town. About 4 p. m. the troops were withdrawn to Cemetery Hill. Stevens battery was posted. On the night of July 1 the general left.'

    def test_evening_not_printed_but_afternoon_hour_is(self):
        o = dict(self.base, moment='evening')
        raw = 'The batteries passed immediately through the town and were placed on Cemetery Hill. Stevens battery was posted to the right of this line.'
        self.assertIn('MOMENT_NOT_PRINTED', codes(o, raw, raw.index('Stevens'), raw.index('Stevens') + 15))

    def test_hour_in_the_window_prints_the_afternoon(self):
        o = dict(self.base, moment='afternoon')
        self.assertNotIn('MOMENT_NOT_PRINTED', codes(o, self.raw, self.raw.index('Stevens'), self.raw.index('Stevens') + 15))

    def test_relative_moment_carries_no_claim(self):
        o = dict(self.base, moment='later in the day')
        self.assertNotIn('MOMENT_NOT_PRINTED', codes(o, 'no hour here Stevens battery', 13, 28))

    def test_quoted_word_not_printed(self):
        o = dict(self.base, note='Hunt gives only "the evening" of the first day (no hour).')
        self.assertIn('MOMENT_NOT_PRINTED', codes(o, 'the batteries were placed on the hill Stevens battery', 31, 46))


class Negatives(unittest.TestCase):
    base = {'type': 'evidence', 'id': 't:0001', 'field': 'commander', 'tier': 'documented', 'basis': 'report_text', 'quote': 'Col. Wm. Smith, commanding', 'value': {'name': 'William Smith'}}

    def test_given_name_printed_in_the_quote(self):
        self.assertNotIn('NAME_GIVEN_OUTSIDE_DOC', codes(dict(self.base, quote='Colonel William Smith, commanding')))

    def test_table_row_is_not_read(self):
        self.assertNotIn('NAME_GIVEN_OUTSIDE_DOC', codes(dict(self.base, basis='organization_table', quote='Col. W. Smith.')))

    def test_inferred_line_is_not_read(self):
        self.assertNotIn('NAME_GIVEN_OUTSIDE_DOC', codes(dict(self.base, tier='inferred', quote='Col. W. Smith.')))

    def test_parts_that_add_up(self):
        self.assertNotIn('NOTE_PARTS_SUM', codes(dict(self.base, note='4 killed and 11 wounded (2 officers, 9 men) in the report')))

    def test_parts_that_do_not_add_up(self):
        self.assertIn('NOTE_PARTS_SUM', codes(dict(self.base, note='4 killed and 14 wounded (2 officers, 13 men) in the report; 3 killed')))

    def test_note_with_the_anchors_named(self):
        self.assertNotIn('NOTE_NO_ANCHOR_TIE', codes(dict(self.base, note='the anchors print the unit in one passage and the name in another, so the line is inferred')))

    def test_asof_empty_without_asof(self):
        self.assertNotIn('NOTE_ASOF_UNSET_STALE', codes(dict(self.base, note='the year is not printed, so as_of stays empty')))

    def test_asof_empty_with_asof(self):
        self.assertIn('NOTE_ASOF_UNSET_STALE', codes(dict(self.base, as_of='1863-06-22', note='the year is not printed, so as_of stays empty.')))

    def test_date_not_set_beside_a_span_is_not_a_hit(self):
        self.assertNotIn('NOTE_ASOF_UNSET_STALE', codes(dict(self.base, as_of='1863-07-02/1863-07-03', note='The text does not state the day; the date is not set (as_of is the span the text supports).')))

    def test_musician_line_with_its_scope(self):
        o = dict(self.base, unit_id='US.SUP.MUSICIAN', field='roster', value={'designation': 'musicians', 'place': 'the Army of the Potomac'}, note='x. Scope of the passage: one regiment, the 13th Vermont.')
        self.assertNotIn('MUSICIAN_SCOPE_UNSTATED', codes(o))

    def test_stray_anchor_other_man(self):
        o = dict(self.base, tier='inferred', value={'name': 'William C. L. Taylor'}, anchor=[{'text': 'Twelfth Mississippi, Col. W. H. Taylor.', 'offset': 1}])
        self.assertIn('STRAY_ANCHOR_NAME', codes(o))

    def test_stray_anchor_same_man_ocr(self):
        o = dict(self.base, tier='inferred', value={'name': 'George F. McFarland'}, anchor=[{'text': 'Report of Lieut. Col. Oeorge F. McFarland, One hundred and fifty-first', 'offset': 1}])
        self.assertNotIn('STRAY_ANCHOR_NAME', codes(o))


class Population(unittest.TestCase):
    def test_no_unwaived_hit_in_the_26_groups(self):
        bad = []
        for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
            if os.path.basename(f) == 'examples.jsonl':
                continue
            for line in open(f, encoding='utf-8'):
                if not line.strip():
                    continue
                o = json.loads(line)
                if o.get('type') != 'evidence':
                    continue
                good, _bad = RU.waivers(o)
                for c, m in Q.line_findings(o):
                    if c not in good:
                        bad.append((o['id'], c, m[:80]))
        self.assertEqual(bad, [], bad[:5])


if __name__ == '__main__':
    unittest.main()
