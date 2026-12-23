"""Tests of the FP1 lane A rules of the kit evidence checker (tools/bt/kit_evidence_fp1a.py, hooked in kit_evidence_check.py): LABEL_READ_MULTI_ROW, VALUE_NOTE_FRAGMENT, KILLED_ROW_SERVICE_AFTER and
SCAN_HELD_CLAIMED_UNHELD. The defect fixtures are lines of the 26 groups as origin/main-2hmypf held them before the lane A fixes (tests/governance/fixtures/fp1a_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp1a.py"""
import copy, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_fp1a as Q
import kit_evidence_rules as RU

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp1a_defect_lines.json'), encoding='utf-8'))['lines']


def codes(o):
    return [c for c, _m in Q.line_findings(o)]


class Fp1aRules(unittest.TestCase):
    def test_codes_in_contract(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
        self.assertEqual([RU.level(c) for c in Q.CODES], ['error', 'error', 'error', 'error'])          # SCAN_HELD_CLAIMED_UNHELD promoted by FP2 lane R

    def test_label_multi_row(self):
        self.assertEqual(codes(L['us-1c:0138']), ['LABEL_READ_MULTI_ROW'])
        o = copy.deepcopy(L['us-1c:0138'])
        o['value']['label_read'] = 'First Army Corps (Reynolds)'
        self.assertEqual(codes(o), [])

    def test_fragment(self):
        for i in ('us-1c:0316', 'us-1c:0467', 'us-1c:0550'):
            self.assertEqual(codes(L[i]), ['VALUE_NOTE_FRAGMENT'], i)
        o = copy.deepcopy(L['us-1c:0467'])
        o['value']['note'] = o['value']['note'].rstrip(';') + '.'
        self.assertEqual(codes(o), [])

    def test_killed_row(self):
        self.assertEqual(codes(L['us-1c:0821']), ['KILLED_ROW_SERVICE_AFTER'])
        o = copy.deepcopy(L['us-1c:0821'])
        o['value']['event'] = 'other'
        self.assertEqual(codes(o), [])

    def test_scan_held(self):
        Q.reset()
        for i in ('us-1c:0407', 'us-12c:0266', 'us-2c-2d3d:0432', 'us-3c-2d:0191', 'us-5c:0231'):
            self.assertEqual(codes(L[i]), ['SCAN_HELD_CLAIMED_UNHELD'], i)
        o = copy.deepcopy(L['us-1c:0407'])
        o['source_id'] = 'SOME-UNHELD-VOLUME'
        self.assertEqual(codes(o), [])

    def test_gap_lines_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'no scan of this volume is held'}), [])

    def test_waiver_clears_hit(self):
        o = copy.deepcopy(L['us-1c:0467'])
        o['waive_rules'] = {'VALUE_NOTE_FRAGMENT': 'the note ends with a semicolon because the clause continues in the quote of the line'}
        errs, waived = RU.resolve(o, Q.line_findings(o))
        self.assertFalse(errs)
        self.assertEqual(waived, ['VALUE_NOTE_FRAGMENT'])


if __name__ == '__main__':
    unittest.main()
