"""Tests of the FP4 fix lane C5 rules of the kit evidence checker (tools/bt/kit_evidence_fp2c5.py, hooked in kit_evidence_check.py): families that the second readers of FP4 confirmed in cs-cav, cs-johnson,
cs-pender, cs-anderson, cs-early, cs-pickett, cs-hood, cs-art-1c, cs-art-2c, cs-rodes, cs-mclaws and cs-heth. The defect fixtures are lines as origin/main-2hmypf (44237019) held them before the fixes
(tests/governance/fixtures/fp2c5_defect_lines.json). Run: python3 -I tests/governance/test_kit_evidence_fp2c5.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2c5 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2c5_defect_lines.json'), encoding='utf-8'))
MINE = ('cs-cav', 'cs-johnson', 'cs-pender', 'cs-anderson', 'cs-early', 'cs-pickett', 'cs-hood', 'cs-art-1c', 'cs-art-2c', 'cs-rodes', 'cs-mclaws', 'cs-heth')


def codes(found):
    return sorted({c for c, _m in found})


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, line in FX['lines'].items():
            self.assertIn(code, codes(Q.line_findings(line)), code)

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        for line in FX['false_sentences']:
            self.assertIn('FP2C5_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(line))) for line in FX['false_sentences']), rx.pattern)

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP2C5_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'Ool.'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'p. 236'}), [])

    def test_the_table_names_only_groups_of_the_lane(self):
        for g, _s in Q.HELD_PAGE_SOURCES:
            self.assertIn(g, MINE)


class LiveGroups(unittest.TestCase):
    def test_no_error_hit_in_any_group_and_no_hit_at_all_in_the_twelve(self):
        hits = []
        for f in glob.glob(os.path.join(K.EV, '*.jsonl')):
            for l in open(f, encoding='utf-8'):
                if l.startswith('{"type":"evidence"') or l.startswith('{"type": "evidence"'):
                    o = json.loads(l)
                    mine = os.path.basename(f)[:-6] in MINE
                    for c, _m in Q.line_findings(o):
                        if mine or c not in Q.FP2C5_WARNING_CODES:
                            hits.append((o['id'], c))
        self.assertEqual(hits, [])


if __name__ == '__main__':
    unittest.main()
