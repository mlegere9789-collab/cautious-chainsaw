"""Tests of the FP7 fix lane F3 rules of the kit evidence checker (tools/bt/kit_evidence_fp2f3.py, hooked in kit_evidence_check.py): families that the second readers of FP7 confirmed in cs-anderson,
cs-art-1c, cs-art-2c, cs-art-3c, cs-cav, cs-hood, cs-johnson, cs-pender, cs-pickett and cs-rodes. The defect fixtures are lines as origin/main-2hmypf (de641a7e) held them before the fixes
(tests/governance/fixtures/fp2f3_defect_lines.json). Run: python3 -I tests/governance/test_kit_evidence_fp2f3.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2f3 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2f3_defect_lines.json'), encoding='utf-8'))
MINE = ('cs-anderson', 'cs-art-1c', 'cs-art-2c', 'cs-art-3c', 'cs-cav', 'cs-hood', 'cs-johnson', 'cs-pender', 'cs-pickett', 'cs-rodes')


def codes(found):
    return sorted({c for c, _m in found})


def source_of(o):
    sid = o.get('source_id')
    if not isinstance(sid, str) or not sid.startswith('OR27'):
        return None
    try:
        return K.get_source(sid)
    except Exception:
        return None


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, lines in FX['lines'].items():
            for line in lines:
                self.assertIn(code, codes(Q.line_findings(line, source_of(line))), (code, line['id']))

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        for line in FX['false_sentences']:
            self.assertIn('FP7F3_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(line))) for line in FX['false_sentences']), rx.pattern)

    def test_name_quote_rule_needs_the_layer(self):
        for line in FX['lines']['FP7F3_NAME_QUOTE_NO_IMAGE_READ']:
            self.assertNotIn('FP7F3_NAME_QUOTE_NO_IMAGE_READ', codes(Q.line_findings(line)), line['id'])

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP7F3_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'The index of OR27-3 heads the battery as \'Crenshaw\'s (William G.) Artillery\''}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'quote': 'a.nd'}), [])

    def test_unit_cases(self):
        base = {'type': 'evidence', 'id': 'cs-x:0001', 'quote': 'x', 'note': 'x', 'value': {}}

        def cs(**kw):
            return codes(Q.line_findings(dict(base, **kw)))
        self.assertEqual(cs(quote='gallantry a.nd energy'), ['FP7F3_LAYER_TOKEN_SILENT'])
        self.assertEqual(cs(quote='gallantry a.nd energy', note="The quote keeps the text layer's 'a.nd'; the scan prints 'and'."), [])
        self.assertEqual(cs(quote='Capt. J. L. Massie.', quote_mode='ocr_corrected', image_read={'printed_reading': 'Capt. J. L. M>issie.'}), ['FP7F3_LAYER_TOKEN_SILENT'])
        self.assertEqual(cs(note="The index of OR27-3 heads the battery as 'Crenshaw's (William G.) Artillery'."), ['FP7F3_FALSE_SENTENCE'])
        self.assertEqual(cs(note="The index of OR27-3 (p. 1098) heads the battery 'Crenshaw's (W. G.) Artillery. See Virginia Troops, Confederate.'"), [])
        row = {'row': [229, 1269, 375, 1873], 'label_read': "Total Johnson's division"}
        self.assertEqual(cs(quote_mode='image_row', quote='Total 10 40 50 229 1.269 375', value=row, note="The quote is this row's own printed label, as the text layer reads it."), ['FP7F3_FALSE_SENTENCE'])
        self.assertEqual(cs(quote_mode='image_row', quote='Total 229 1.269 375 1,873', value=row, note="The quote is this row's own printed label, as the text layer reads it."), [])
        self.assertEqual(cs(quote_mode='image_row', quote='32d North Carolina', value={'row': [26, 116, 142]}, note="The quote is this row's own printed label, as the text layer reads it."), [])
        self.assertEqual(Q.foreign_figures('Total .58 308 61 481', [58, 302, 61, 421]), [])


class LiveGroups(unittest.TestCase):
    def hits(self, groups):
        out = []
        for g in groups:
            p = os.path.join(K.EV, g + '.jsonl')
            for l in open(p, encoding='utf-8'):
                if '"type":"evidence"' not in l[:24] and '"type": "evidence"' not in l[:24]:
                    continue
                o = json.loads(l)
                for c, _m in Q.line_findings(o, source_of(o)):
                    out.append((o['id'], c))
        return out

    def test_no_hit_in_the_ten_groups(self):
        self.assertEqual(self.hits(MINE), [])

    def test_hits_outside_are_only_the_warning_codes(self):
        others = [os.path.basename(f)[:-6] for f in glob.glob(os.path.join(K.EV, '*.jsonl')) if os.path.basename(f)[:-6] not in MINE and not os.path.basename(f).startswith('examples')]
        for _id, c in self.hits(others):
            self.assertIn(c, Q.FP7F3_WARNING_CODES, _id)


if __name__ == '__main__':
    unittest.main()
