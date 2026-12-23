"""Tests of the FP4 fix lane C3 rules of the kit evidence checker (tools/bt/kit_evidence_fp2c3.py, hooked in kit_evidence_check.py): families that the second readers of FP4 confirmed in us-3c-1d, us-3c-2d,
us-6c and us-5c. The defect fixtures are lines as origin/main-2hmypf (44237019) held them before the fixes (tests/governance/fixtures/fp2c3_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp2c3.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2c3 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2c3_defect_lines.json'), encoding='utf-8'))
MINE = ('us-3c-1d', 'us-3c-2d', 'us-6c', 'us-5c')
# the pre-fix line -> the rule that finds it
EXPECT = {'us-5c:0065': 'FP4C3_NOTE_OCR_MISPRINTS_UNNAMED', 'us-5c:0091': 'FP4C3_NOTE_OCR_MISPRINTS_UNNAMED', 'us-5c:0114': 'FP4C3_HEADING_NAMES_SILENT', 'us-5c:0162': 'FP4C3_UNIT_ONLY_HEADING_FALSE',
          'us-5c:0228': 'FP4C3_PAGE_END_MISSING', 'us-5c:0242': 'FP4C3_NOTE_EDIT_HISTORY', 'us-5c:0278': 'FP4C3_FALSE_SENTENCE', 'us-3c-1d:0089': 'FP4C3_HEADING_NAMES_SILENT',
          'us-3c-1d:0227': 'FP4C3_FALSE_SENTENCE', 'us-3c-1d:0350': 'FP4C3_FALSE_SENTENCE', 'us-3c-1d:0391': 'FP4C3_FALSE_SENTENCE', 'us-3c-2d:0072': 'FP4C3_FALSE_SENTENCE', 'us-3c-2d:0159': 'FP4C3_FALSE_SENTENCE',
          'us-3c-2d:0095': 'FP4C3_HEADING_NAMES_SILENT', 'us-6c:0188': 'FP4C3_FALSE_SENTENCE', 'us-6c:0189': 'FP4C3_FALSE_SENTENCE', 'us-6c:0211': 'FP4C3_PAGE_NULL_HELD'}
# pre-fix lines that need the text layer of the Official Records (the source-aware rules)
NEED_SRC = {'us-3c-1d:0108': 'FP4C3_ROW_LABEL_LOST_FALSE', 'us-3c-2d:0103': 'FP4C3_ROW_LABEL_LOST_FALSE', 'us-3c-2d:0035': 'FP4C3_NAME_QUOTE_NO_IMAGE_READ', 'us-5c:0095': 'FP4C3_NAME_QUOTE_NO_IMAGE_READ',
            'us-3c-1d:0121': 'FP4C3_NAME_QUOTE_NO_IMAGE_READ'}


def codes(found):
    return sorted({c for c, _m in found})


def or27():
    try:
        return K.get_source('OR27-1')
    except Exception:
        return None


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for i, code in EXPECT.items():
            self.assertIn(code, codes(Q.line_findings(FX[i])), i)

    def test_source_aware_rules_on_pre_fix_lines(self):
        src = or27()
        if src is None:
            self.skipTest('the text layer of OR27-1 is not held here')
        for i, code in NEED_SRC.items():
            self.assertIn(code, codes(Q.line_findings(FX[i], src)), i)

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(l))) for l in FX.values()), rx.pattern)

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP4C3_WARNING_CODES else 'error')

    def test_clean_line_and_each_sentence(self):
        base = {'type': 'evidence', 'id': 'us-5c:9000', 'source_id': 'OR27-1', 'printed_page': 161, 'quote': 'x', 'note': 'x', 'value': {}}
        self.assertEqual(Q.line_findings(base), [])
        self.assertEqual(codes(Q.line_findings(dict(base, note='The OCR misprints part of the line; the corrected quote was read from the scan (p. 161).'))), ['FP4C3_NOTE_OCR_MISPRINTS_UNNAMED'])
        self.assertEqual(codes(Q.line_findings(dict(base, note="The earlier note's 'left Philadelphia' was wrong: the regiment left Erie."))), ['FP4C3_NOTE_EDIT_HISTORY'])
        self.assertEqual(codes(Q.line_findings(dict(base, quote='armed with spurious THE FIFTH ARMY CORPS. 162 Enfield rifles'))), ['FP4C3_PAGE_END_MISSING'])
        self.assertEqual(Q.line_findings(dict(base, quote='armed with spurious THE FIFTH ARMY CORPS. 162 Enfield rifles', printed_page_end=162)), [])
        hd = dict(base, quote_mode='image_row', quote='First Brigade. Col. HAHHiBAii Day.')
        self.assertEqual(codes(Q.line_findings(dict(hd, note='the heading'))), ['FP4C3_HEADING_NAMES_SILENT'])
        self.assertEqual(Q.line_findings(dict(hd, note='the OCR prints "HAHHiBAii" where the scan prints "HANNIBAL"')), [])
        self.assertEqual(codes(Q.line_findings(dict(base, note='the unit is named only by the report heading', anchor=[{'text': 'the Second Regiment U. S. Infantry in the battle', 'offset': 1}]))), ['FP4C3_UNIT_ONLY_HEADING_FALSE'])
        self.assertEqual(Q.line_findings(dict(base, note='the unit is named only by the report heading', anchor=[{'text': 'the battle of July 2', 'offset': 1}])), [])


class FourGroups(unittest.TestCase):
    def test_no_error_level_hit_in_the_four_groups(self):
        src = or27()
        if src is None:
            self.skipTest('the text layer of OR27-1 is not held here')
        bad = []
        for g in MINE:
            rows = [json.loads(l) for l in open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8') if l.strip()]
            for o in rows:
                if o.get('type') != 'evidence':
                    continue
                for c, _m in Q.line_findings(o, src if o.get('source_id') == 'OR27-1' else None):
                    if c not in Q.FP4C3_WARNING_CODES:
                        bad.append((o['id'], c))
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main()
