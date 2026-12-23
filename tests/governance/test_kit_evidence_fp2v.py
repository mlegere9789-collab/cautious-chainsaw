"""Tests of the FP3 fix lane V rules of the kit evidence checker (tools/bt/kit_evidence_fp2v.py, hooked in kit_evidence_check.py): families that the second readers of FP3 confirmed in us-2c-2d3d. The defect
fixtures are lines as origin/main-2hmypf (bce5329c) held them before the fixes (tests/governance/fixtures/fp2v_defect_lines.json). Run: python3 -I tests/governance/test_kit_evidence_fp2v.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2v as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2v_defect_lines.json'), encoding='utf-8'))
MINE = ('us-2c-2d3d',)


def codes(found):
    return sorted({c for c, _m in found})


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, line in FX['lines'].items():
            self.assertIn(code, codes(Q.line_findings(line)), code)

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        self.assertEqual(len(FX['false_sentences']), len(Q.FALSE_SENTENCES))
        for (rx, _why), line in zip(Q.FALSE_SENTENCES, FX['false_sentences']):
            self.assertTrue(any(rx.search(t) for t in Q._texts(line)), line['id'])
            self.assertIn('FP2V_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP2V_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': '(next lines)'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'Company E'}), [])

    def test_company_sentence_and_printed_company(self):
        base = {'type': 'evidence', 'id': 'x:3', 'field': 'officer', 'quote': 'Capt. A. B., 1st Infantry.', 'note': 'Coates names Company E.', 'value': {'company': None}}
        self.assertEqual(codes(Q.line_findings(base)), ['FP2V_COMPANY_UNDECLARED'])
        self.assertEqual(Q.line_findings(dict(base, note='Coates names Company E. Company E stays out of value.company because neither the quote nor an anchor of this line prints it.')), [])
        self.assertEqual(Q.line_findings(dict(base, quote='Capt. A. B., Company E.')), [])
        self.assertEqual(Q.line_findings(dict(base, value={'company': 'E'})), [])


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_my_group(self):
        hits = []
        for g in MINE:
            for l in open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8'):
                if l.startswith('{"type":"evidence"') or l.startswith('{"type": "evidence"'):
                    o = json.loads(l)
                    for c, _m in Q.line_findings(o):
                        hits.append((o['id'], c))
        self.assertEqual(hits, [])

    def test_hits_outside_are_only_the_warning_codes(self):
        for f in glob.glob(os.path.join(K.EV, '*.jsonl')):
            if os.path.basename(f)[:-6] in MINE:
                continue
            for l in open(f, encoding='utf-8'):
                if l.startswith('{"type":"evidence"') or l.startswith('{"type": "evidence"'):
                    for c, _m in Q.line_findings(json.loads(l)):
                        self.assertIn(c, Q.FP2V_WARNING_CODES)


if __name__ == '__main__':
    unittest.main()
