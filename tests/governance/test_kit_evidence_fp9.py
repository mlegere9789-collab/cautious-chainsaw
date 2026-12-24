"""Tests of the FP9 fix lane rules of the kit evidence checker (tools/bt/kit_evidence_fp9.py, hooked in kit_evidence_check.py): a note that says two printings use the same words, a basis kind that names
the wrong column, a place of another date, quotes that keep a lost apostrophe, a colon, a stray mark or a layer word while the note is silent, a share that the source does not print, a documented line whose
corps is read from the heading, a tier reason that is no reason and a layer-only page that the note does not name. The defect fixtures are the lines as origin/main-2hmypf at dde2e198 held them
(tests/governance/fixtures/fp9_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp9.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp9 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp9_defect_lines.json'), encoding='utf-8'))
RULE_OF = {'same_words': 'FP9_SAME_WORDS_CLAIM', 'basis_total': 'FP9_BASIS_TABLE_TOTAL', 'place': 'FP9_PLACE_OTHER_DATE', 'apostrophe': 'FP9_APOSTROPHE_SILENT', 'colon': 'FP9_ORGROW_COLON_SILENT',
           'stray': 'FP9_STRAY_QUOTEMARK_SILENT', 'ocr_token': 'FP9_OCR_TOKEN_SILENT', 'hyphen_dot': 'FP9_HYPHEN_FOR_DOT_SILENT', 'share': 'FP9_SHARE_FLAG_UNPRINTED',
           'generic_corps': 'FP9_GENERIC_CORPS_DOCUMENTED', 'tier_scan': 'FP9_TIER_REASON_SCAN', 'layer_only': 'FP9_LAYER_ONLY_PAGE_UNSTATED'}


def codes(found):
    return sorted({c for c, _m in found})


class Rules(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit(self):
        for key, code in RULE_OF.items():
            self.assertTrue(FX[key], key)
            for line in FX[key]:
                self.assertIn(code, codes(Q.line_findings(line)), line['id'])

    def test_every_rule_has_a_fixture(self):
        self.assertEqual(sorted(RULE_OF.values()), sorted(Q.CODES))

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP9_WARNING_CODES else 'error')

    def test_named_apostrophe_is_no_hit(self):
        line = dict(FX['apostrophe'][0], note=FX['apostrophe'][0].get('note', '') + " The text layer prints 'HETH S' where the page prints \"HETH'S\" with an apostrophe.")
        self.assertNotIn('FP9_APOSTROPHE_SILENT', codes(Q.line_findings(line)))

    def test_corps_named_by_an_anchor_or_inferred_is_no_hit(self):
        line = FX['generic_corps'][0]
        self.assertNotIn('FP9_GENERIC_CORPS_DOCUMENTED', codes(Q.line_findings(dict(line, tier='inferred'))))
        self.assertNotIn('FP9_GENERIC_CORPS_DOCUMENTED', codes(Q.line_findings(dict(line, anchor=[{'text': 'commanding Second Army Corps.', 'offset': 1}]))))

    def test_share_with_a_quantity_word_is_no_hit(self):
        line = json.loads(json.dumps(FX['share'][0]))
        line['quote'] = 'all the colors were saved'
        self.assertNotIn('FP9_SHARE_FLAG_UNPRINTED', codes(Q.line_findings(line)))

    def test_layer_only_page_named_in_note_or_field_is_no_hit(self):
        line = FX['layer_only'][0]
        self.assertNotIn('FP9_LAYER_ONLY_PAGE_UNSTATED', codes(Q.line_findings(dict(line, note=line['note'] + ' Source p. 40.'))))
        self.assertNotIn('FP9_LAYER_ONLY_PAGE_UNSTATED', codes(Q.line_findings(dict(line, printed_page=40))))

    def test_gap_lines_are_not_read(self):
        self.assertEqual(Q.line_findings(dict(FX['same_words'][0], type='gap')), [])


class LiveGroups(unittest.TestCase):
    def test_no_line_of_the_26_groups_holds_a_hit(self):
        hits = []
        for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
            if os.path.basename(f).startswith('examples'):
                continue
            with open(f, encoding='utf-8') as fh:
                for l in fh:
                    if l.strip():
                        o = json.loads(l)
                        for c, _m in Q.line_findings(o):
                            hits.append((o['id'], c))
        self.assertEqual(hits, [])


if __name__ == '__main__':
    unittest.main()
