"""Tests of the FP3 fix lane Y rules of the kit evidence checker (tools/bt/kit_evidence_fp2y.py, hooked in kit_evidence_check.py): families that the third readers of FP3 confirmed in cs-rodes, cs-cav, cs-hood and
cs-johnson. The defect fixtures are lines as origin/main-2hmypf (bce5329c) held them before the fix (tests/governance/fixtures/fp2y_defect_lines.json). Run: python3 -I tests/governance/test_kit_evidence_fp2y.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2y as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2y_defect_lines.json'), encoding='utf-8'))
MINE = ('cs-rodes', 'cs-cav', 'cs-hood', 'cs-johnson')


def codes(found):
    return sorted({c for c, _m in found})


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, line in FX['lines'].items():
            self.assertIn(code, codes(Q.line_findings(line)), code)

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        found = set()
        for line in FX['false_sentences']:
            self.assertIn('FP2Y_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])
            text = ' '.join(Q._texts(line))
            found |= {i for i, (rx, _w) in enumerate(Q.FALSE_SENTENCES) if rx.search(text)}
        self.assertEqual(found, set(range(len(Q.FALSE_SENTENCES))))

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP2Y_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': "Stuart's report of 3 July"}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'as the kit reckons it'}), [])


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_the_four_groups(self):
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
                        self.assertIn(c, Q.FP2Y_WARNING_CODES)


if __name__ == '__main__':
    unittest.main()
