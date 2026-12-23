"""Tests of the FP5 fix lane D3 rules of the kit evidence checker (tools/bt/kit_evidence_fp2d3.py, hooked in kit_evidence_check.py): families that the second readers of FP5 confirmed in cs-art-3c, cs-cav, cs-early,
cs-heth, cs-rodes, cs-anderson, cs-art-2c, cs-hood, cs-johnson, cs-mclaws, cs-pender and cs-pickett. The defect fixtures are lines as origin/main-2hmypf (48b1fc57) held them before the fixes
(tests/governance/fixtures/fp2d3_defect_lines.json). Run: python3 -I tests/governance/test_kit_evidence_fp2d3.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2d3 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2d3_defect_lines.json'), encoding='utf-8'))
MINE = ('cs-art-3c', 'cs-cav', 'cs-early', 'cs-heth', 'cs-rodes', 'cs-anderson', 'cs-art-2c', 'cs-hood', 'cs-johnson', 'cs-mclaws', 'cs-pender', 'cs-pickett')


def codes(found):
    return sorted({c for c, _m in found})


def source_of(o, declared):
    sid = o.get('source_id')
    if not isinstance(sid, str):
        return None
    try:
        return K.get_source(sid, declared)
    except Exception:
        return None


def declared_of(path):
    d = {}
    for l in open(path, encoding='utf-8'):
        if l.startswith('{"type":"source"') or l.startswith('{"type": "source"'):
            o = json.loads(l)
            d[o['id']] = o
    return d


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, line in FX['lines'].items():
            self.assertIn(code, codes(Q.line_findings(line)), code)

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        for line in FX['false_sentences']:
            self.assertIn('FP2D3_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(line))) for line in FX['false_sentences']), rx.pattern)

    def test_total_label_printed_needs_the_layer(self):
        src = K.get_source('OR27-2')
        for line in FX['total_label']:
            self.assertIn('FP2D3_TOTAL_LABEL_PRINTED', codes(Q.line_findings(line, src)), line['id'])
            self.assertNotIn('FP2D3_TOTAL_LABEL_PRINTED', codes(Q.line_findings(line)), line['id'])

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP2D3_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'The OCR of this page is corrected from the scan.'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'OR27-3 (Correspondence, pp. 1058-1063)'}), [])

    def test_unit_cases(self):
        base = {'type': 'evidence', 'id': 'cs-x:0001', 'quote': 'x', 'note': 'x', 'value': {}}
        def cs(**kw):
            return codes(Q.line_findings(dict(base, **kw)))
        self.assertEqual(cs(quote_mode='ocr_corrected', note='a. The OCR of this page is corrected from the scan.'), ['FP2D3_NOTE_GENERIC_OCR'])
        self.assertEqual(cs(quote_mode='ocr_corrected', note='The text layer prints "WUliam" for "William".'), [])
        self.assertEqual(cs(note='printed in OR27-3 (Correspondence, pp. 1058-1063), headed'), ['FP2D3_ORG31_RANGE'])
        self.assertEqual(cs(note='printed in OR27-3 (Correspondence, pp. 1058-1065), headed'), [])
        self.assertEqual(cs(report_id='OR27-2-R551', waive_rules={'ASOF_SRC_DAY': "Colonel Young's letter is headed"}), ['FP2D3_WAIVER_YOUNG_RANK'])
        self.assertEqual(cs(report_id='OR27-2-R551', waive_rules={'ASOF_SRC_DAY': "Captain Young's letter is headed"}), [])
        self.assertEqual(cs(note="McClellan on Colonel Young's charge at Fairfield"), [])
        self.assertEqual(cs(quote_mode='image_row', quote="Nicliolls' Brigade.", note='the quote is the nearest printed label'), ['FP2D3_HEADING_MISPRINT_SILENT'])
        self.assertEqual(cs(quote_mode='image_row', quote="Nicliolls' Brigade.", note="the text layer's reading (\"Nicliolls' Brigade.\"; the scan prints \"Nicholls' Brigade.\")"), [])


class LiveGroups(unittest.TestCase):
    def hits(self, groups):
        out = []
        for g in groups:
            p = os.path.join(K.EV, g + '.jsonl')
            decl = declared_of(p)
            for l in open(p, encoding='utf-8'):
                if '"type":"evidence"' not in l[:24] and '"type": "evidence"' not in l[:24]:
                    continue
                o = json.loads(l)
                src = source_of(o, decl) if o.get('quote_mode') == 'image_row' and str(o.get('source_id', '')).startswith('OR27') else None
                for c, _m in Q.line_findings(o, src):
                    out.append((o['id'], c))
        return out

    def test_no_hit_in_the_twelve_groups(self):
        self.assertEqual(self.hits(MINE), [])

    def test_hits_outside_are_only_the_warning_codes(self):
        others = [os.path.basename(f)[:-6] for f in glob.glob(os.path.join(K.EV, '*.jsonl')) if os.path.basename(f)[:-6] not in MINE and not os.path.basename(f).startswith('examples')]
        for _id, c in self.hits(others):
            self.assertIn(c, Q.FP2D3_WARNING_CODES, _id)


if __name__ == '__main__':
    unittest.main()
