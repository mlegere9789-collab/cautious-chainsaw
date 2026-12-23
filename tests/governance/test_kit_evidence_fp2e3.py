"""Tests of the FP6 fix lane E3 rules of the kit evidence checker (tools/bt/kit_evidence_fp2e3.py, hooked in kit_evidence_check.py): families that the second readers of FP6 confirmed in cs-anderson,
cs-art-1c, cs-art-3c, cs-cav, cs-early, cs-heth, cs-hood, cs-johnson, cs-mclaws, cs-rodes and cs-art-2c. The defect fixtures are lines as origin/main-2hmypf (c024faa3) held them before the fixes
(tests/governance/fixtures/fp2e3_defect_lines.json). Run: python3 -I tests/governance/test_kit_evidence_fp2e3.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2e3 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2e3_defect_lines.json'), encoding='utf-8'))
MINE = ('cs-anderson', 'cs-art-1c', 'cs-art-3c', 'cs-cav', 'cs-early', 'cs-heth', 'cs-hood', 'cs-johnson', 'cs-mclaws', 'cs-rodes', 'cs-art-2c')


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
        for code, line in FX['lines'].items():
            self.assertIn(code, codes(Q.line_findings(line, source_of(line))), code)

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        for line in FX['false_sentences']:
            self.assertIn('FP6E3_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(line))) for line in FX['false_sentences']), rx.pattern)

    def test_total_label_in_block_needs_the_layer(self):
        src = K.get_source('OR27-2')
        for line in FX['total_label']:
            self.assertIn('FP6E3_TOTAL_LABEL_IN_BLOCK', codes(Q.line_findings(line, src)), line['id'])
            self.assertNotIn('FP6E3_TOTAL_LABEL_IN_BLOCK', codes(Q.line_findings(line)), line['id'])

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP6E3_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'The OCR of this page lacks this row label'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'The OCR of this page lacks this row label'}), [])

    def test_unit_cases(self):
        base = {'type': 'evidence', 'id': 'cs-x:0001', 'quote': 'x', 'note': 'x', 'value': {}}
        def cs(**kw):
            return codes(Q.line_findings(dict(base, **kw)))
        self.assertEqual(cs(quote_mode='image_row', value={'label_read': 'Total Third Army Corps'}, note='The OCR of these pages lacks most division labels: the quote is a heading.'), ['FP6E3_CORPS_TOTAL_LABEL'])
        self.assertEqual(cs(quote_mode='image_row', value={'label_read': 'Anderson\'s division'}, note='The OCR of these pages lacks most division labels: the quote is a heading.'), [])
        self.assertEqual(cs(value={'rank_printed': 'Lt. Col.'}, source_id='OR27-2'), ['FP6E3_RANK_PRINTED_LT'])
        self.assertEqual(cs(value={'rank_printed': 'Lieut. Col.'}, source_id='OR27-2'), [])
        self.assertEqual(cs(quote='to abandon two rifled pieces behwiging to Captain', note='x'), ['FP6E3_MISPRINT_QUOTE_SILENT'])
        self.assertEqual(cs(quote='to abandon two rifled pieces behwiging to Captain', note='The text layer prints "behwiging" for "belonging".'), [])
        self.assertEqual(cs(field='guns', basis='report_text', quote='with six of my rifled pieces', value={'pieces': [{'printed': 'six of the battalion rifled pieces'}]}), ['FP6E3_PRINTED_NOT_IN_QUOTE'])
        self.assertEqual(cs(field='guns', basis='report_text', quote='with six of my rifled pieces', value={'pieces': [{'printed': 'six of my rifled pieces'}]}), [])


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

    def test_no_hit_in_the_eleven_groups(self):
        self.assertEqual(self.hits(MINE), [])

    def test_hits_outside_are_only_the_warning_codes(self):
        others = [os.path.basename(f)[:-6] for f in glob.glob(os.path.join(K.EV, '*.jsonl')) if os.path.basename(f)[:-6] not in MINE and not os.path.basename(f).startswith('examples')]
        for _id, c in self.hits(others):
            self.assertIn(c, Q.FP6E3_WARNING_CODES, _id)


if __name__ == '__main__':
    unittest.main()
