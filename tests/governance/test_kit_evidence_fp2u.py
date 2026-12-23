"""Tests of the FP3 fix lane U rules of the kit evidence checker (tools/bt/kit_evidence_fp2u.py, hooked in kit_evidence_check.py): families that the second readers of FP3 confirmed in us-1c (ids 0400 and above).
The defect fixtures are lines as origin/main-2hmypf (bce5329c) held them before the fixes (tests/governance/fixtures/fp2u_defect_lines.json). Run: python3 -I tests/governance/test_kit_evidence_fp2u.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2u as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2u_defect_lines.json'), encoding='utf-8'))


def codes(found):
    return sorted({c for c, _m in found})


def evidence_lines(path):
    for l in open(path, encoding='utf-8'):
        if l.startswith('{"type":"evidence"') or l.startswith('{"type": "evidence"'):
            yield json.loads(l)


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, line in FX['lines'].items():
            self.assertIn(code, codes(Q.line_findings(line)), code)

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        hit = 0
        for line in FX['false_sentences']:
            self.assertIn('FP2U_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])
            hit += 1
        self.assertEqual(hit, len(Q.FALSE_SENTENCES))

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP2U_WARNING_CODES else 'error')

    def test_the_rewritten_sentences_are_no_hits(self):
        line = dict(FX['lines']['FP2U_NAME_WAIVER_JOHN'])
        line['waive_rules'] = {'NAME_TOKEN_MISREAD': "the scan prints '[John' (capital J, opening bracket) where the text layer prints 'fJohn'"}
        self.assertEqual(codes(Q.line_findings(line)), [])
        line = dict(FX['lines']['FP2U_NOTE_LINE_ORDER'])
        line['value'] = dict(line['value'], note='the organization table prints Lieut. Col. James MacThomson (OR27-1 p. 156)')
        self.assertNotIn('FP2U_NOTE_LINE_ORDER', codes(Q.line_findings(line)))

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'the scope of this line names the day'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'the line before in the file'}), [])


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_us_1c_from_0400(self):
        hits = []
        for o in evidence_lines(os.path.join(K.EV, 'us-1c.jsonl')):
            if int(o['id'].split(':')[1]) >= 400:
                for c, _m in Q.line_findings(o):
                    hits.append((o['id'], c))
        self.assertEqual(hits, [])

    def test_hits_elsewhere_are_only_the_warning_codes(self):
        for f in glob.glob(os.path.join(K.EV, '*.jsonl')):
            for o in evidence_lines(f):
                for c, _m in Q.line_findings(o):
                    self.assertIn(c, Q.FP2U_WARNING_CODES, o['id'])


if __name__ == '__main__':
    unittest.main()
