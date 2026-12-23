"""Tests of the FP4 fix lane C1 rules of the kit evidence checker (tools/bt/kit_evidence_fp2c1.py, hooked in kit_evidence_check.py): families that the second readers of FP4 confirmed in us-1c.
The defect fixtures are lines as origin/main-2hmypf (44237019) held them before the fixes (tests/governance/fixtures/fp2c1_defect_lines.json). Run: python3 -I tests/governance/test_kit_evidence_fp2c1.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2c1 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2c1_defect_lines.json'), encoding='utf-8'))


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
            self.assertIn('FP4C1_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])
            hit += 1
        self.assertEqual(hit, len(Q.FALSE_SENTENCES))

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP4C1_WARNING_CODES else 'error')

    def test_the_corrected_forms_are_no_hits(self):
        line = json.loads(json.dumps(FX['lines']['FP4C1_PAGE_NULL_SCAN_HELD']))
        line['printed_page'] = 29
        self.assertNotIn('FP4C1_PAGE_NULL_SCAN_HELD', codes(Q.line_findings(line)))
        line = json.loads(json.dumps(FX['lines']['FP4C1_SHARE_ALL_BAYONET_CHARGE']))
        line['value']['weapons'][0]['share'] = None
        self.assertNotIn('FP4C1_SHARE_ALL_BAYONET_CHARGE', codes(Q.line_findings(line)))
        line = json.loads(json.dumps(FX['lines']['FP4C1_RANK_ABBR_LAYER_SILENT']))
        line['note'] = 'The OCR reads "Brig. Gren. Gabriel R. Paul"; the scan reads "Brig. Gen. Gabriel R. Paul".'
        self.assertNotIn('FP4C1_RANK_ABBR_LAYER_SILENT', codes(Q.line_findings(line)))

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'us-1c:9', 'note': 'The quote and the text around it state no day', 'quote': 'after my capture'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'us-1c:8', 'note': 'x'}), [])


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_us_1c(self):
        hits = []
        for o in evidence_lines(os.path.join(K.EV, 'us-1c.jsonl')):
            for c, _m in Q.line_findings(o):
                hits.append((o['id'], c))
        self.assertEqual(hits, [])

    def test_hits_elsewhere_are_only_the_warning_codes(self):
        for f in glob.glob(os.path.join(K.EV, '*.jsonl')):
            for o in evidence_lines(f):
                for c, _m in Q.line_findings(o):
                    self.assertIn(c, Q.FP4C1_WARNING_CODES, o['id'])


if __name__ == '__main__':
    unittest.main()
