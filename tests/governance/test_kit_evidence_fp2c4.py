"""Tests of the FP4 fix lane C4 rules of the kit evidence checker (tools/bt/kit_evidence_fp2c4.py, hooked in kit_evidence_check.py): families that the second readers of FP4 confirmed in army-hq, us-12c,
us-art-corps, us-cav, us-11c and us-art-reserve-horse. The defect fixtures are lines as origin/main-2hmypf (44237019) held them before the fixes (tests/governance/fixtures/fp2c4_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp2c4.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2c4 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2c4_defect_lines.json'), encoding='utf-8'))
MINE = ('army-hq', 'us-12c', 'us-art-corps', 'us-cav', 'us-11c', 'us-art-reserve-horse')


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
        for line in FX['false_sentences']:
            self.assertIn('FP2C4_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])
        for rx, _why in Q.FALSE_SENTENCES[:4]:
            self.assertTrue(any(rx.search(' '.join(Q._texts(line))) for line in FX['false_sentences']), rx.pattern)

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP2C4_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'were parked at Westminster during the battle'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'p. 236 to p. 238'}), [])


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_the_six_groups(self):
        hits = []
        for g in MINE:
            for o in evidence_lines(os.path.join(K.EV, g + '.jsonl')):
                for c, _m in Q.line_findings(o):
                    hits.append((o['id'], c))
        self.assertEqual(hits, [])

    def test_hits_outside_are_only_the_warning_codes(self):
        for f in glob.glob(os.path.join(K.EV, '*.jsonl')):
            if os.path.basename(f)[:-6] in MINE:
                continue
            for o in evidence_lines(f):
                for c, _m in Q.line_findings(o):
                    self.assertIn(c, Q.FP2C4_WARNING_CODES)


if __name__ == '__main__':
    unittest.main()
