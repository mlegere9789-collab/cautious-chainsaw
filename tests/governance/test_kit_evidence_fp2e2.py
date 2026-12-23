"""Tests of the FP6 fix lane E2 rules of the kit evidence checker (tools/bt/kit_evidence_fp2e2.py, hooked in kit_evidence_check.py): families that the second readers of FP6 confirmed in us-2c-1d, us-3c-1d,
us-3c-2d, us-5c, us-6c, us-12c and army-hq. The defect fixtures are lines as origin/main-2hmypf (c024faa3) held them before the fixes (tests/governance/fixtures/fp2e2_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp2e2.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2e2 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2e2_defect_lines.json'), encoding='utf-8'))


def codes(found):
    return sorted({c for c, _m in found})


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, lines in FX['lines'].items():
            for line in lines:
                self.assertIn(code, codes(Q.line_findings(line)), '%s %s' % (code, line['id']))

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        pre = FX['lines']['FP2E2_FALSE_SENTENCE']
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(line))) for line in pre), rx.pattern)

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP2E2_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'Cforps'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'Cooper\'s report of the brigade'}), [])


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_any_group(self):
        hits = []
        for f in glob.glob(os.path.join(K.EV, '*.jsonl')):
            for l in open(f, encoding='utf-8'):
                if l.startswith('{"type":"evidence"') or l.startswith('{"type": "evidence"'):
                    o = json.loads(l)
                    for c, _m in Q.line_findings(o):
                        if c not in Q.FP2E2_WARNING_CODES:
                            hits.append((o['id'], c))
        self.assertEqual(hits, [])


if __name__ == '__main__':
    unittest.main()
