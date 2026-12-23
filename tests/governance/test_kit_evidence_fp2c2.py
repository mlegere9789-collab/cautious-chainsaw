"""Tests of the FP4 fix lane C2 rules of the kit evidence checker (tools/bt/kit_evidence_fp2c2.py, hooked in kit_evidence_check.py): families that the second readers of FP4 confirmed in us-2c-2d3d and us-2c-1d.
The defect fixtures are lines as origin/main-2hmypf (44237019) held them before the fixes (tests/governance/fixtures/fp2c2_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp2c2.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2c2 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2c2_defect_lines.json'), encoding='utf-8'))
MINE = ('us-2c-2d3d', 'us-2c-1d')


def codes(found):
    return sorted({c for c, _m in found})


def evidence_lines(groups=None):
    for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
        g = os.path.basename(f)[:-6]
        if g.startswith('examples') or (groups is not None and g not in groups):
            continue
        for l in open(f, encoding='utf-8'):
            if l.startswith('{"type":"evidence"') or l.startswith('{"type": "evidence"'):
                yield g, json.loads(l)


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, line in FX['lines'].items():
            self.assertIn(code, codes(Q.line_findings(line)), code)

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(l))) for l in FX['false_sentences']), rx.pattern)
        for line in FX['false_sentences']:
            self.assertIn('FP2C2_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP2C2_WARNING_CODES else 'error')

    def test_clean_lines_are_not_hits(self):
        base = {'type': 'evidence', 'id': 'us-2c-2d3d:0900', 'source_id': 'MN-1ST-1916', 'printed_page': 346, 'quote': 'x', 'note': 'x', 'value': {}}
        self.assertEqual(Q.line_findings(base), [])
        self.assertEqual(codes(Q.line_findings(dict(base, printed_page=None))), ['FP2C2_PAGE_NULL_HELD'])
        self.assertEqual(Q.line_findings(dict(base, printed_page=None, source_id='us-2c-2d3d:0001')), [])
        self.assertEqual(codes(Q.line_findings(dict(base, quote='S. W. CURTIS, Major, Commanding Begiment.'))), ['FP2C2_LAYER_LETTER_SILENT'])
        self.assertEqual(Q.line_findings(dict(base, quote='S. W. CURTIS, Major, Commanding Begiment.', note="the layer prints 'Begiment' where the scan prints 'Regiment'")), [])
        self.assertEqual(Q.line_findings(dict(base, quote='On July 1 was the day')), [])

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'the evening of the 2d'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'commencing fire in the evening of 2 July'}), [])


class LiveGroups(unittest.TestCase):
    def test_error_rule_has_no_hit_in_any_group(self):
        hits = [(o['id'], c) for _g, o in evidence_lines() for c, _m in Q.line_findings(o) if c not in Q.FP2C2_WARNING_CODES]
        self.assertEqual(hits, [])

    def test_warning_rules_hit_only_where_other_lanes_own_the_lines(self):
        pg = set()
        for f in glob.glob(os.path.join(K.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'fp4', 'fix', 'IDS-PG*.json')):
            pg |= set(json.load(open(f, encoding='utf-8')).get('page_ids', []))
        for g, o in evidence_lines():
            for c, _m in Q.line_findings(o):
                if g in MINE:
                    self.assertEqual(c, 'FP2C2_PAGE_NULL_HELD', o['id'])
                    self.assertIn(o['id'], pg, o['id'])


if __name__ == '__main__':
    unittest.main()
