"""Tests of the FP3 fix lane Z rules of the kit evidence checker (tools/bt/kit_evidence_fp2z.py, hooked in kit_evidence_check.py): families that the second readers of FP3 confirmed in us-cav, us-5c, us-11c,
us-6c, us-art-corps and us-art-reserve-horse. The defect fixtures are lines as origin/main-2hmypf (bce5329c) held them before the fixes (tests/governance/fixtures/fp2z_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp2z.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2z as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2z_defect_lines.json'), encoding='utf-8'))
MINE = ('us-cav', 'us-5c', 'us-11c', 'us-6c', 'us-art-corps', 'us-art-reserve-horse')


def codes(found):
    return sorted({c for c, _m in found})


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, line in FX['lines'].items():
            self.assertIn(code, codes(Q.line_findings(line)), code)

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(l))) for l in FX['false_sentences']), rx.pattern)
        for line in FX['false_sentences']:
            self.assertIn('FP2Z_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP2Z_WARNING_CODES else 'error')

    def test_clean_lines_are_not_hits(self):
        base = {'type': 'evidence', 'id': 'us-cav:0900', 'source_id': 'us-cav:0001', 'printed_page': 296, 'quote': 'x', 'note': 'The Historical Sketch printed in the dedication section (p. 308).', 'value': {}}
        self.assertEqual(Q.line_findings(base), [])
        self.assertEqual(codes(Q.line_findings(dict(base, note='the sketch read at the monument dedication'))), ['FP2Z_DEDICATION_READ'])
        self.assertEqual(codes(Q.line_findings(dict(base, printed_page=None))), ['FP2Z_PAGE_NULL_SCAN_HELD'])
        self.assertEqual(Q.line_findings(dict(base, printed_page=None, source_id='us-cav:0007')), [])
        self.assertEqual(Q.line_findings(dict(base, note="the quote prints 'total loss' and no kinds, so killed is read")), [])
        self.assertEqual(codes(Q.line_findings(dict(base, note='the quote prints a corporal and a private killed'))), ['FP2Z_NOTE_QUOTE_PRINTS_KILLED'])
        self.assertEqual(Q.line_findings(dict(base, note='the quote prints a corporal and a private killed', quote='the loss of 2 men, killed')), [])

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'read at the monument dedication'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'twelve years after the war'}), [])


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_the_six_groups(self):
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
            if os.path.basename(f)[:-6] in MINE or os.path.basename(f).startswith('examples'):
                continue
            for l in open(f, encoding='utf-8'):
                if l.startswith('{"type":"evidence"') or l.startswith('{"type": "evidence"'):
                    for c, _m in Q.line_findings(json.loads(l)):
                        self.assertIn(c, Q.FP2Z_WARNING_CODES)


if __name__ == '__main__':
    unittest.main()
