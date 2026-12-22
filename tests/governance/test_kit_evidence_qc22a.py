"""Tests of the QC-22 mechanical rules, part A, of the kit evidence checker (tools/bt/kit_evidence_qc22a.py, hooked in kit_evidence_check.py):
NOTE_HUMPHREYS_MIDNIGHT, NOTE_ORGTABLE_PAGE, RETURN_ROW_FIRST_DAY_LATE, BRIGADE_NAME_NOT_PRINTED, and the two repaired rules HEDGE (a spaced printed number such as '11, 653') and
NAME_GIVEN_OUTSIDE_DOC (single-letter initials).
The defect fixtures are the lines as the kit held them at the QC-22 snapshot f3227c06 (tests/governance/fixtures/qc22a_defect_lines.json).
The population test reads the committed evidence files: the rules have no unwaived hit in the 26 groups.
Run: python3 -I tests/governance/test_kit_evidence_qc22a.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc22a as Q
import kit_evidence_qc20a as Q20A
import kit_evidence_rules as RU

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc22a_defect_lines.json'), encoding='utf-8'))


def codes(o, raw=None, start=None):
    return sorted({c for c, _m in Q.line_findings(o, raw, start, None)})


class Humphreys(unittest.TestCase):
    def test_the_three_forms_of_the_sentence(self):
        for i in ('us-3c-2d:0008', 'us-3c-2d:0012', 'us-3c-2d:0094', 'us-3c-2d:0206', 'us-3c-2d:0118', 'us-3c-2d:0165', 'us-3c-2d:0166'):
            self.assertIn('NOTE_HUMPHREYS_MIDNIGHT', codes(L[i]), i)

    def test_brewsters_own_midnight_is_not_a_hit(self):
        self.assertNotIn('NOTE_HUMPHREYS_MIDNIGHT', codes(L['us-3c-2d:0158']))
        self.assertNotIn('NOTE_HUMPHREYS_MIDNIGHT', codes(L['us-3c-2d:0173']))

    def test_the_corrected_sentence_is_not_a_hit(self):
        o = dict(L['us-3c-2d:0094'])
        o['note'] = ("The unit was not engaged on 1 July: the division reached the field in the night of 1 to 2 July (Humphreys, OR27-1-R158 p. 531, 'bivouacking at 1 a. m. on July 2 about 1 mile from Gettysburg'; "
                     "Carr, R160 p. 543, 'bivouac at 1.30 a. m.' on July 2; Brewster, R169 p. 558, 'reaching there about midnight').")
        self.assertNotIn('NOTE_HUMPHREYS_MIDNIGHT', codes(o))
        o['note'] = "Humphreys' division bivouacked at 1 a. m. on July 2 (OR27-1-R158); nothing of midnight."
        self.assertIn('NOTE_HUMPHREYS_MIDNIGHT', codes(o))


class TablePage(unittest.TestCase):
    def group(self, ids):
        return [(i, L[i]) for i in ids if i in L]

    def own(self, unit):
        return [i for i, o in L.items() if o.get('unit_id') == unit and o.get('basis') == 'organization_table']

    def test_wrong_page_of_the_trobriand_regiment(self):
        found = Q.orgtable_page_findings(self.group(['us-3c-1d:0443'] + self.own('us-3c-1d-trobriand-3mi')))
        self.assertIn('us-3c-1d:0443', found)
        self.assertIn('p. 160', found['us-3c-1d:0443'])

    def test_two_other_wrong_pages(self):
        self.assertIn('us-12c:0096', Q.orgtable_page_findings(self.group(['us-12c:0096'] + self.own('us-12c-2d-greene-102ny'))))
        self.assertIn('us-2c-1d:0164', Q.orgtable_page_findings(self.group(['us-2c-1d:0164'] + self.own('us-2c-1d-kelly-88ny'))))

    def test_page_of_the_row_or_a_footnote_is_not_a_hit(self):
        o = dict(L['us-3c-1d:0443'])
        o['note'] = o['note'].replace('p. 159', 'the First Division heading on p. 159, the regiment\'s row on p. 160')
        self.assertNotIn('us-3c-1d:0443', Q.orgtable_page_findings(self.group(self.own('us-3c-1d-trobriand-3mi')) + [('us-3c-1d:0443', o)]))
        self.assertEqual({}, Q.orgtable_page_findings(self.group(['us-3c-1d:0067'] + self.own('us-3c'))))


class FirstDay(unittest.TestCase):
    def test_late_units_of_the_return(self):
        for i in ('us-art-corps:0171', 'us-art-corps:0174', 'us-art-corps:0180', 'us-art-corps:0185', 'us-art-corps:0193', 'cs-johnson:0070', 'cs-anderson:0066', 'us-cav:0144', 'us-cav:0151', 'us-cav:0162',
                  'cs-cav:0101', 'cs-art-1c:0061', 'cs-art-2c:0101', 'cs-art-3c:0078', 'cs-art-3c:0079', 'cs-art-2c:0069'):
            self.assertIn('RETURN_ROW_FIRST_DAY_LATE', codes(L[i]), i)

    def test_units_on_the_field_on_1_july_are_not_read(self):
        for i in ('us-art-corps:0162', 'cs-anderson:0093', 'us-cav:0133', 'cs-art-2c:0099', 'cs-art-3c:0082'):
            self.assertNotIn('RETURN_ROW_FIRST_DAY_LATE', codes(L[i]), i)

    def test_the_sentence_clears_the_row(self):
        o = dict(L['us-art-corps:0171'])
        o['note'] += " The unit was not engaged on 1 July: the brigade 'went into position 3 miles southeast of Gettysburg' at 11 p. m. on 1 July (Hazard, OR27-1-R132 p. 478), so no loss of it is dated 1 July."
        self.assertNotIn('RETURN_ROW_FIRST_DAY_LATE', codes(o))


class Brigade(unittest.TestCase):
    raw = ('PENDER\'S DIVISION. Maj. Gen. William D. Pender. Brig. Gen. James H. Lane. First Brigade. Col. Abner Perrin. 1st South Carolina (Provisional Army), Maj. C. W. McCreary. '
           '1st South Carolina Rifles, Capt. William M. Hadden. 12th South Carolina, Col. John L. Miller.')

    def test_mcgowan_is_not_printed(self):
        o = dict(L['cs-pender:0017'])
        s = self.raw.index('1st South Carolina Rifles')
        self.assertIn('BRIGADE_NAME_NOT_PRINTED', codes(o, self.raw, s))
        self.assertNotIn('BRIGADE_NAME_NOT_PRINTED', codes(dict(o, tier='inferred'), self.raw, s))
        self.assertNotIn('BRIGADE_NAME_NOT_PRINTED', codes(o, self.raw.replace('First Brigade.', "McGowan's Brigade. First Brigade."), s))

    def test_the_brigade_line_is_inferred(self):
        self.assertEqual('inferred', L['cs-pender:0013']['tier'])
        self.assertNotIn('BRIGADE_NAME_NOT_PRINTED', codes(L['cs-pender:0013'], self.raw, 10))


class RepairedRules(unittest.TestCase):
    def test_hedge_before_a_spaced_number(self):
        o = L['us-art-reserve-horse:0240']
        found = RU.hedge_findings(o, '')
        self.assertTrue(any(c == 'HEDGE' for c, _m in found), found)
        ok = dict(o, hedge={'word': 'about', 'bound': 'approx'})
        self.assertEqual([], [x for x in RU.hedge_findings(ok, '') if x[0] == 'HEDGE'])

    def test_hedge_number_reading(self):
        self.assertEqual(11653, RU._next_number('11, 653 rounds'))
        self.assertEqual(653, RU._next_number('653 rounds'))
        self.assertEqual([('about', 11653)], RU.hedge_in_text('expended, about 11, 653', {11653}))

    def test_initials_that_the_page_does_not_print(self):
        for i in ('cs-mclaws:0057', 'cs-mclaws:0048', 'cs-anderson:0150', 'cs-anderson:0151', 'cs-hood:0123', 'cs-johnson:0138', 'us-12c:0093'):
            self.assertIn('NAME_GIVEN_OUTSIDE_DOC', [c for c, _m in Q20A.line_findings(L[i])], i)

    def test_printed_initials_are_not_a_hit(self):
        o = dict(L['cs-mclaws:0057'], quote='Brig. Gen. P. J. Semmes, severely wounded')
        self.assertNotIn('NAME_GIVEN_OUTSIDE_DOC', [c for c, _m in Q20A.line_findings(o)])
        o2 = dict(L['cs-mclaws:0057'], tier='inferred')
        self.assertNotIn('NAME_GIVEN_OUTSIDE_DOC', [c for c, _m in Q20A.line_findings(o2)])


class Registered(unittest.TestCase):
    def test_the_four_rules_are_registered(self):
        for c in Q.CODES:
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'error')
        self.assertEqual(len(Q.CODES), 4)
        self.assertIn('NOTE_ORGTABLE_PAGE', RU.GROUP_CODES)


class Population(unittest.TestCase):
    def test_no_unwaived_hit_in_the_26_groups(self):
        import kit_evidence_lib as K
        bad = []
        for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
            g = os.path.basename(f)[:-6]
            if g == 'examples':
                continue
            lines = [json.loads(l) for l in open(f, encoding='utf-8') if l.strip()]
            declared = {o['id']: o for o in lines if o.get('type') == 'source'}
            ev = [(o['id'], o) for o in lines if o.get('type') == 'evidence']
            for o in (x for _i, x in ev):
                raw = start = None
                if o.get('field') == 'roster' and o.get('basis') == 'organization_table':
                    try:
                        src = K.get_source(o['source_id'], declared)
                        raw, start = src.raw, o.get('offset')
                    except Exception:
                        raw = start = None
                waived = set((o.get('waive_rules') or {}))
                for c, m in Q.line_findings(o, raw, start, None):
                    if c not in waived:
                        bad.append('%s %s %s' % (o['id'], c, m[:90]))
            waived_of = {i: set((o.get('waive_rules') or {})) for i, o in ev}
            for lid, m in Q.orgtable_page_findings(ev).items():
                if 'NOTE_ORGTABLE_PAGE' not in waived_of[lid]:
                    bad.append('%s NOTE_ORGTABLE_PAGE %s' % (lid, m[:90]))
        self.assertEqual([], bad)


if __name__ == '__main__':
    unittest.main()
