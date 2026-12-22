"""Tests of the QC-23 mechanical rules, part A, of the kit evidence checker (tools/bt/kit_evidence_qc23a.py, hooked in kit_evidence_check.py):
NOTE_BRIGADE_ARRIVAL, NOTE_TEMPLATE_DAY, REVISED_STATEMENT_NO_KEY, NOTE_PAGE_OF_PASSAGE, NOTE_SOURCE_NOT_HELD, NOTE_EDIT_HISTORY.
The defect fixtures are the lines as the kit held them at the QC-23 snapshot (tests/governance/fixtures/qc23a_defect_lines.json).
The population test reads the committed evidence files: the rules have no unwaived hit in the 26 groups (NOTE_SOURCE_NOT_HELD needs the source text and is checked by the checker run itself).
Run: python3 -I tests/governance/test_kit_evidence_qc23a.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc23a as Q
import kit_evidence_rules as RU

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc23a_defect_lines.json'), encoding='utf-8'))


def codes(o, raw=None, start=None):
    return sorted({c for c, _m in Q.line_findings(o, raw, start, None)})


class BrigadeArrival(unittest.TestCase):
    def test_third_brigade_rows_are_given_the_night_arrival(self):
        for i in ('us-3c-2d:0111', 'us-3c-2d:0112', 'us-3c-2d:0206', 'us-3c-2d:0208'):
            self.assertIn('NOTE_BRIGADE_ARRIVAL', codes(L[i]), i)

    def test_the_division_wording_on_a_first_brigade_row(self):
        for i in ('us-3c-2d:0094', 'us-3c-2d:0099', 'us-3c-2d:0165', 'us-3c-2d:0024'):
            self.assertIn('NOTE_BRIGADE_ARRIVAL', codes(L[i]), i)

    def test_head_of_the_division_is_not_a_hit(self):
        o = dict(L['us-3c-2d:0099'])
        o['note'] = o['note'].replace('the division reached the field in the night', 'the head of the division, the First and Second Brigades, reached the field in the night')
        self.assertNotIn('NOTE_BRIGADE_ARRIVAL', codes(o))

    def test_third_brigade_with_its_own_arrival_is_not_a_hit(self):
        o = dict(L['us-3c-2d:0111'])
        o['note'] = "The unit's brigade joined the division at 9 a. m. on 2 July (Humphreys, R158 p. 531; the head of the division bivouacked at 1 a. m.)."
        self.assertNotIn('NOTE_BRIGADE_ARRIVAL', codes(o))

    def test_jones_brigade_is_not_in_stuarts_column(self):
        self.assertIn('NOTE_BRIGADE_ARRIVAL', codes(L['cs-cav:0117']))
        self.assertIn('NOTE_BRIGADE_ARRIVAL', codes(L['cs-cav:0119']))
        self.assertNotIn('NOTE_BRIGADE_ARRIVAL', codes(L['cs-cav:0113']))             # W. H. F. Lee's brigade was in the column
        o = dict(L['cs-cav:0119'])
        o['note'] = o['note'].replace("'My advance reached Gettysburg July 2'", "'Robertson's and Jones' brigades ... were left in observation of the enemy on the usual front' (p. 692); 'My advance reached Gettysburg July 2'")
        self.assertNotIn('NOTE_BRIGADE_ARRIVAL', codes(o))

    def test_second_division_unit_given_the_third_divisions_report(self):
        self.assertIn('NOTE_BRIGADE_ARRIVAL', codes(L['us-2c-2d3d:0018']))
        self.assertIn('NOTE_BRIGADE_ARRIVAL', codes(L['us-2c-2d3d:0021']))
        self.assertNotIn('NOTE_BRIGADE_ARRIVAL', codes(L['us-2c-2d3d:0068']))         # a unit of the Third Division: Hays is its own division's report
        self.assertNotIn('NOTE_BRIGADE_ARRIVAL', codes(L['us-2c-2d3d:0109']))         # the row that names both divisions' reports


class TemplateDay(unittest.TestCase):
    def test_stated_here_with_no_day(self):
        self.assertIn('NOTE_TEMPLATE_DAY', codes(L['us-3c-2d:0099']))
        self.assertIn('NOTE_TEMPLATE_DAY', codes(L['us-3c-2d:0105']))

    def test_the_template_with_a_day_before_it_is_still_a_hit_and_the_corrected_sentence_is_not(self):
        for i in ('us-2c-2d3d:0109', 'us-3c-1d:0089'):
            self.assertIn('NOTE_TEMPLATE_DAY', codes(L[i]), i)
            o = dict(L[i])
            o['note'] = o['note'].replace("; the day the unit's own reports begin its action is stated here and is not entered as as_of on a row of the return.",
                                          "; the day on which those reports begin the fighting, 2 July, is not entered as as_of on a row of the return.")
            self.assertNotIn('NOTE_TEMPLATE_DAY', codes(o), i)


class RevisedStatement(unittest.TestCase):
    def test_report_figure_with_the_pointer_and_no_key(self):
        for i in ('us-1c:0282', 'us-1c:0452', 'us-5c:0194', 'us-5c:0195', 'us-3c-1d:0334', 'us-2c-2d3d:0522', 'us-2c-2d3d:0530'):
            self.assertIn('REVISED_STATEMENT_NO_KEY', codes(L[i]), i)

    def test_a_key_or_a_distinct_basis_clears_it(self):
        o = dict(L['us-1c:0282'], conflict={'key': 'us-1c-3d-biddle|casualties|loss-at-gettysburg', 'alt': 'B'})
        self.assertNotIn('REVISED_STATEMENT_NO_KEY', codes(o))
        o = dict(L['us-3c-1d:0334'], distinct_basis='x' * 60)
        self.assertNotIn('REVISED_STATEMENT_NO_KEY', codes(o))

    def test_a_waiver_with_a_reason_clears_it(self):
        o = dict(L['us-2c-2d3d:0522'], waive_rules={'REVISED_STATEMENT_NO_KEY': "the report's total, 102, is the figure of the revised statement of OR27-1 p. 176"})
        errs, waived = RU.resolve(o, Q.line_findings(o))
        self.assertFalse([e for e in errs if e[0] == 'REVISED_STATEMENT_NO_KEY'])

    def test_other_fields_and_lines_without_the_words_are_not_read(self):
        self.assertNotIn('REVISED_STATEMENT_NO_KEY', codes(dict(L['us-1c:0282'], field='strength')))
        self.assertNotIn('REVISED_STATEMENT_NO_KEY', codes(L['us-5c:0199'] if 'us-5c:0199' in L else dict(L['us-1c:0282'], note='x', value={'note': 'x'})))


class PageOfPassage(unittest.TestCase):
    def test_a_claim_cited_at_the_next_page(self):
        found = Q.page_findings(L['us-2c-1d:0307']) or Q.claim_page_findings(L['us-2c-1d:0307'])
        self.assertTrue(found)
        self.assertIn('p. 406', found[0][1])
        found = Q.claim_page_findings(L['us-2c-1d:0232'])
        self.assertTrue(found)
        self.assertIn('p. 397', found[0][1])

    def test_a_quotation_cited_at_a_page_of_the_report_that_does_not_hold_it(self):
        found = Q.page_findings(L['us-3c-1d:0173'])
        self.assertTrue(found)
        self.assertIn('p. 516', found[0][1])

    def test_a_range_of_pages_is_read(self):
        self.assertEqual([], Q.page_findings(L['us-art-reserve-horse:0200']))                   # 'pp. 889 to 890'
        o = dict(L['us-3c-1d:0173'])
        o['note'] = o['note'].replace('pp. 517-518', 'pp. 516-518')
        self.assertEqual([], Q.page_findings(o))

    def test_the_corrected_page_is_not_a_hit(self):
        o = dict(L['us-2c-1d:0232'])
        o['note'] = o['note'].replace('OR27-1 p. 398', 'OR27-1 p. 397')
        self.assertEqual([], Q.claim_page_findings(o))


class SourceNotHeld(unittest.TestCase):
    RAW = 'On November 14, 1862, it appeared from the report of the adjutant-general of the army that two-thirds of the three Texas regiments were badly clothed and shod. ' + 'x' * 200

    def test_a_volume_the_source_does_not_print(self):
        o = L['cs-hood:0224']
        self.assertIn('NOTE_SOURCE_NOT_HELD', codes(o, self.RAW, 10))

    def test_a_locator_the_source_prints_or_a_held_volume_is_not_a_hit(self):
        o = L['cs-hood:0224']
        self.assertNotIn('NOTE_SOURCE_NOT_HELD', codes(o, self.RAW + ' (Official Records, Vol. 19, p. 3)', 10))
        o = dict(o, note=o['note'].replace('series I, vol. 19, part 2', 'series I, vol. 27, part 1'))
        self.assertNotIn('NOTE_SOURCE_NOT_HELD', codes(o, self.RAW, 10))


class EditHistory(unittest.TestCase):
    def test_the_two_sentences(self):
        self.assertIn('NOTE_EDIT_HISTORY', codes(L['cs-rodes:0231']))
        self.assertIn('NOTE_EDIT_HISTORY', codes(L['cs-pickett:0077']))

    def test_troops_withdrawn_is_not_a_hit(self):
        self.assertNotIn('NOTE_EDIT_HISTORY', codes({'type': 'evidence', 'id': 't:0001', 'field': 'casualties', 'note': 'the regiment was withdrawn from picket about 11 a.m. on the 2d; the earlier statement of the return gives 12.'}))


class Population(unittest.TestCase):
    def test_no_unwaived_hit_in_the_26_groups(self):
        ev = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
        bad = []
        for p in sorted(glob.glob(os.path.join(ev, '*.jsonl'))):
            if p.endswith('examples.jsonl'):
                continue
            for ln in open(p, encoding='utf-8'):
                if not ln.strip():
                    continue
                o = json.loads(ln)
                if o.get('type') != 'evidence':
                    continue
                found = [(c, m) for c, m in Q.line_findings(o) if c != 'NOTE_SOURCE_NOT_HELD']
                good, _bad = RU.waivers(o)
                found = [(c, m) for c, m in found if c not in good]
                if found:
                    bad.append((o['id'], found[0][0]))
        self.assertEqual([], bad)


if __name__ == '__main__':
    unittest.main()
