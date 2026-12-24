"""Tests of the FP8 fix lane C rules of the kit evidence checker (tools/bt/kit_evidence_fp8c.py, hooked in kit_evidence_check.py): sentences that lane C found false against the source and rewrote
(a rank the report does not print, a page that is not the passage's, a waiver that says the page prints no day number where it prints one, ...), the unsourced 'not on the field on 1 July', the stock
sentence about the order of two columns. The defect fixtures are the lines as origin/main-2hmypf (f88b09cd) held them (tests/governance/fixtures/fp8c_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp8c.py"""
import json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp8c as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp8c_defect_lines.json'), encoding='utf-8'))


def codes(found):
    return sorted({c for c, _m in found})


class Rules(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit(self):
        for line in FX['false_sentences']:
            self.assertIn('FP8C_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])

    def test_each_sentence_of_the_table_has_a_pre_fix_line(self):
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(t) for line in FX['false_sentences'] for t in Q._texts(line)), rx.pattern)

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP8C_WARNING_CODES else 'error')

    def test_column_stock_sentence_only_off_p290(self):
        line = FX['column_stock'][0]
        self.assertEqual(codes(Q.line_findings(line)), ['FP8C_COLUMN_ORDER_STOCK'])
        self.assertEqual(codes(Q.line_findings(dict(line, printed_page=290))), [])
        self.assertEqual(codes(Q.line_findings(dict(line, note='The OCR of this page misprints some names; the scan was read for each line.'))), [])

    def test_unsourced_absence(self):
        self.assertEqual(codes(Q.line_findings(FX['negative'][0])), ['FP8C_NEGATIVE_UNSOURCED'])
        sourced = dict(FX['negative'][0], note="as_of is 2 to 3 July 1863: the regiment was not on the field on 1 July (Caldwell, OR27-1-R077 p. 379).")
        self.assertEqual(codes(Q.line_findings(sourced)), [])
        parenthesis = dict(FX['negative'][0], note="as_of is 2 to 3 July 1863: the regiment was not on the field on 1 July (halted two miles away that evening; Forster's address).")
        self.assertEqual(codes(Q.line_findings(parenthesis)), [])

    def test_the_rewritten_sentence_is_no_hit(self):
        line = {'type': 'evidence', 'id': 'x:1', 'note': "Merrill's report prints 'Lieutenant Dyer, commanding Company G'; the quote does not print the name; the heading prints it."}
        self.assertEqual(codes(Q.line_findings(line)), [])

    def test_gap_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': FX['false_sentences'][0]['note']}), [])


if __name__ == '__main__':
    unittest.main()
