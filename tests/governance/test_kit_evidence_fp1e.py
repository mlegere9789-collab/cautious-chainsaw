"""Tests of the FP1 lane E rules of the kit evidence checker (tools/bt/kit_evidence_fp1e.py, hooked in kit_evidence_check.py): BADGE_COLOUR_BY_DIVISION, BADGE_START_UNPLACED, ROW_PAIR_SCOPE,
SAME_FIGURE_TWO_UNITS, NOTE_PAGE_END_NO_FIELD (errors or advisories for lane E's three groups) and OCR_CORRECTED_IS_LAYER, NOTE_HEADING_OF_PART, DOC_HISTORY_YEAR_UNPRINTED (advisory).
The defect fixtures are lines of the 26 groups as HEAD held them before the fixes (tests/governance/fixtures/fp1e_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp1e.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_fp1e as Q
import kit_evidence_rules as RU

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp1e_defect_lines.json'), encoding='utf-8'))
L = F['lines']
OWN = ('us-art-corps', 'us-art-reserve-horse', 'army-hq')


def codes(found):
    return sorted({c for c, _m in found})


def group_lines(g):
    d = {}
    for l in open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8'):
        if l.strip():
            o = json.loads(l)
            d[o['id']] = o
    return d


class Rules(unittest.TestCase):
    def test_codes_are_in_the_contract(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.ADVISORY_CODES else 'error')


class Badge(unittest.TestCase):
    def test_colour_of_a_battery_is_a_hit(self):
        self.assertEqual(codes(Q.badge_findings(L['us-art-corps:0319'])), ['BADGE_COLOUR_BY_DIVISION'])

    def test_colour_note_gone_is_no_hit(self):
        o = copy.deepcopy(L['us-art-corps:0319'])
        o['value']['items'][0]['note'] = 'no passage names the color of this battery'
        self.assertEqual(Q.badge_findings(o), [])

    def test_start_on_the_circular_without_both_tables(self):
        self.assertIn('BADGE_START_UNPLACED', codes(Q.badge_findings(L['us-art-corps:0324'])))
        self.assertIn('BADGE_START_UNPLACED', codes(Q.badge_findings(L['us-art-corps:0349'])))

    def test_bracketed_unit_keeps_the_start(self):
        self.assertNotIn('BADGE_START_UNPLACED', codes(Q.badge_findings(L['us-art-corps:0319'])))

    def test_a_regiment_is_not_read(self):
        o = copy.deepcopy(L['us-art-corps:0324']); o['unit_id'] = 'us-2c-1d-19me'
        self.assertEqual(Q.badge_findings(o), [])

    def test_live_lines_have_no_unwaived_hit(self):
        bad = []
        for g in OWN:
            for i, o in group_lines(g).items():
                if o.get('type') == 'evidence':
                    for c, _m in Q.badge_findings(o):
                        if c not in (o.get('waive_rules') or {}):
                            bad.append(i)
        self.assertEqual(bad, [])


class Pairs(unittest.TestCase):
    def test_pair_row_scoped_battery_is_a_hit(self):
        self.assertEqual(codes(Q.pair_scope_findings(L['us-art-reserve-horse:0098'])), ['ROW_PAIR_SCOPE'])

    def test_consolidated_scope_is_no_hit(self):
        o = copy.deepcopy(L['us-art-reserve-horse:0098']); o['value']['scope'] = 'consolidated Batteries F and K'
        self.assertEqual(Q.pair_scope_findings(o), [])

    def test_same_figure_on_two_units(self):
        lines = {i: L[i] for i in ('us-art-reserve-horse:0125', 'us-art-reserve-horse:0126')}
        self.assertEqual(codes(Q.same_figure_findings(L['us-art-reserve-horse:0125'], lines)), ['SAME_FIGURE_TWO_UNITS'])
        o = copy.deepcopy(L['us-art-reserve-horse:0125']); o['note'] += ' The figure is one count for the two batteries together, not additive.'
        self.assertEqual(Q.same_figure_findings(o, lines), [])

    def test_live_lines_of_lane_e_have_no_hit(self):
        bad = []
        for g in OWN:
            ls = group_lines(g)
            for i, o in ls.items():
                if o.get('type') == 'evidence':
                    for c, _m in Q.pair_scope_findings(o) + Q.same_figure_findings(o, ls) + Q.page_end_findings(o) + Q.heading_findings(o):
                        if c not in (o.get('waive_rules') or {}):
                            bad.append((i, c))
        self.assertEqual(bad, [])


class Notes(unittest.TestCase):
    def test_page_end_in_note_without_field(self):
        self.assertEqual(codes(Q.page_end_findings(L['us-art-reserve-horse:0248'])), ['NOTE_PAGE_END_NO_FIELD'])
        self.assertEqual(Q.page_end_findings(dict(L['us-art-reserve-horse:0248'], printed_page_end=234)), [])

    def test_named_by_heading_of_part(self):
        self.assertEqual(codes(Q.heading_findings(L['us-art-corps:0229'])), ['NOTE_HEADING_OF_PART'])

    def test_history_year(self):
        o = L['us-art-corps:0288']
        self.assertEqual(codes(Q.history_year_findings(o)), ['DOC_HISTORY_YEAR_UNPRINTED'])
        o2 = dict(o, anchor=[{'text': '1863.] FIRST RHODE ISLAND LIGHT ARTILLERY. 185', 'offset': 537603}])
        self.assertEqual(Q.history_year_findings(o2), [])

    def test_ocr_corrected_layer_needs_a_source(self):
        class S:
            def locate(self, q):
                return [{'start': 5}]
        o = dict(L['us-6c:0066'], offset=5)
        self.assertEqual(codes(Q.ocr_layer_findings(o, S())), ['OCR_CORRECTED_IS_LAYER'])
        self.assertEqual(Q.ocr_layer_findings(dict(o, image_read={}), S()), [])
        self.assertEqual(Q.ocr_layer_findings(o, None), [])


if __name__ == '__main__':
    unittest.main()
