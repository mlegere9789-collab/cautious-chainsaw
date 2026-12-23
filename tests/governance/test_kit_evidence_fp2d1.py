"""Tests of the FP5 fix lane D1 rules of the kit evidence checker (tools/bt/kit_evidence_fp2d1.py, hooked in kit_evidence_check.py): families that the second readers of FP5 confirmed in us-1c, us-2c-2d3d,
us-art-corps, us-cav and us-art-reserve-horse. The defect fixtures are lines as origin/main-2hmypf (48b1fc57) held them before the fixes (tests/governance/fixtures/fp2d1_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp2d1.py"""
import json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2d1 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2d1_defect_lines.json'), encoding='utf-8'))
MINE = ('us-1c', 'us-2c-2d3d', 'us-art-corps', 'us-cav', 'us-art-reserve-horse')
# the pre-fix line -> the rule that finds it
EXPECT = {'us-cav:0137': 'FP5D1_CHECK_SUM_FALSE', 'us-2c-2d3d:0230': 'FP5D1_SCAN_NOT_HELD_VOLUME', 'us-2c-2d3d:0099': 'FP5D1_ROLE_BATTALION_UNPRINTED', 'us-2c-2d3d:0060': 'FP5D1_ROLE_BATTALION_UNPRINTED',
          'us-art-corps:0270': 'FP5D1_FALSE_SENTENCE', 'us-art-corps:0271': 'FP5D1_FALSE_SENTENCE', 'us-art-reserve-horse:0170': 'FP5D1_FALSE_SENTENCE', 'us-art-reserve-horse:0145': 'FP5D1_FALSE_SENTENCE',
          'us-1c:0020': 'FP5D1_FALSE_SENTENCE', 'us-2c-2d3d:0397': 'FP5D1_FALSE_SENTENCE', 'us-cav:0309': 'FP5D1_FALSE_SENTENCE', 'us-1c:0344': 'FP5D1_FALSE_SENTENCE', 'us-1c:0314': 'FP5D1_FALSE_SENTENCE',
          'us-2c-2d3d:0258': 'FP5D1_FALSE_SENTENCE', 'us-2c-2d3d:0256': 'FP5D1_FALSE_SENTENCE'}
# pre-fix lines that need the text layer of the Official Records (the source-aware rule)
NEED_SRC = {'us-art-corps:0268': 'FP5D1_OCR_CORRECTION_UNNAMED', 'us-cav:0116': 'FP5D1_OCR_CORRECTION_UNNAMED', 'us-cav:0023': 'FP5D1_OCR_CORRECTION_UNNAMED', 'us-1c:0061': 'FP5D1_OCR_CORRECTION_UNNAMED',
            'us-art-corps:0084': 'FP5D1_OCR_CORRECTION_UNNAMED'}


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

    def test_source_aware_rule_on_pre_fix_lines(self):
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
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP5D1_WARNING_CODES else 'error')

    def test_sum_errors(self):
        v = {'killed': {'officers': 1, 'enlisted': 12}, 'wounded': {'officers': 6, 'enlisted': 52}}
        self.assertEqual(Q.sum_errors('1+4+5+2 = 12 killed enlisted; 0+0+1+0 = 1 killed officers; 99 = 7+20+32+40', v), [])
        self.assertEqual(len(Q.sum_errors('1+1+1+0 killed officers', v)), 1)
        self.assertEqual(len(Q.sum_errors('1+4+5+2 = 13', v)), 1)
        self.assertEqual(len(Q.sum_errors('99 = 7+20+32+41', v)), 1)
        self.assertEqual(Q.sum_errors('1 of the Staff row + 133 + 28 + 19 + 19 = 200', v), [])          # a partial sum of a longer addition is not read
        self.assertEqual(Q.sum_errors('(killed enlisted 2+2, wounded officers 1, wounded enlisted 5+13)', v), [])

    def test_clean_line_and_each_sentence(self):
        base = {'type': 'evidence', 'id': 'us-cav:9000', 'source_id': 'OR27-1', 'printed_page': 185, 'quote': 'x', 'note': 'x', 'value': {}}
        self.assertEqual(Q.line_findings(base), [])
        self.assertEqual(codes(Q.line_findings(dict(base, checks=['1+1+1+0 killed officers'], value={'killed': {'officers': 1}}))), ['FP5D1_CHECK_SUM_FALSE'])
        self.assertEqual(codes(Q.line_findings(dict(base, checks=['1+0+0+1 killed officers'], value={'killed': {'officers': 1}}))), ['FP5D1_CHECK_SUM_FALSE', 'FP5D1_FALSE_SENTENCE'])
        self.assertEqual(Q.line_findings(dict(base, checks=['0+0+1+0 = 1 killed officers'], value={'killed': {'officers': 1}})), [])
        org = dict(base, basis='organization_table', quote='39th New York (four companies), Maj. Hugo Hildebrandt.')
        self.assertEqual(codes(Q.line_findings(dict(org, value={'role': 'major commanding the battalion'}))), ['FP5D1_ROLE_BATTALION_UNPRINTED'])
        self.assertEqual(Q.line_findings(dict(org, value={'role': 'major commanding the regiment (four companies)'})), [])
        self.assertEqual(Q.line_findings(dict(org, quote='10th New York (battailion), Maj. George F. Hopper.', value={'role': 'major commanding the battalion'})), [])
        self.assertEqual(codes(Q.line_findings(dict(base, note="Hunt describes the batteries of the Artillery Reserve sent to the Eleventh Corps on the morning of 2 July."))), ['FP5D1_FALSE_SENTENCE'])


class FiveGroups(unittest.TestCase):
    def test_no_error_level_hit_in_the_five_groups(self):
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
                    if c not in Q.FP5D1_WARNING_CODES:
                        bad.append((o['id'], c))
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main()
