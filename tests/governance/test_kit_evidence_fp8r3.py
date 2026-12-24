"""Tests of the FP8 residual lane R3 rules of the kit evidence checker (tools/bt/kit_evidence_fp8r3.py, hooked in kit_evidence_check.py): quotes that keep a word, a hyphen spacing or a glyph of the text layer while
the note is silent, and a documented line that names a battery by its captain only. The defect fixtures are the lines as origin/main-2hmypf at 421aa08c held them (tests/governance/fixtures/fp8r3_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp8r3.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp8r3 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp8r3_defect_lines.json'), encoding='utf-8'))


def codes(found):
    return sorted({c for c, _m in found})


class Rules(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit(self):
        for key, code in (('layer_words', 'FP8R3_LAYER_WORD_SILENT'), ('hyphen_space', 'FP8R3_HYPHEN_SPACE_SILENT'), ('glyph', 'FP8R3_GLYPH_SILENT'), ('brackets', 'FP8R3_BRACKET_SPACE_SILENT'), ('marks', 'FP8R3_MARK_SPACING_SILENT'), ('dashes', 'FP8R3_DASH_FORM_SILENT'), ('by_captain', 'FP8R3_UNIT_BY_CAPTAIN_DOCUMENTED')):
            for line in FX[key]:
                self.assertIn(code, codes(Q.line_findings(line)), line['id'])

    def test_each_layer_word_has_a_pre_fix_line(self):
        for rx, _w, _p in Q.LAYER_WORDS:
            self.assertTrue(any(rx.search(line['quote']) for line in FX['layer_words']), rx.pattern)

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP8R3_WARNING_CODES else 'error')

    def test_named_layer_word_is_no_hit(self):
        line = {'type': 'evidence', 'id': 'x:1', 'quote': 'the battle of Gettys burg was', 'note': "The text layer splits 'Gettys burg' where the page prints 'Gettys-' / 'burg'."}
        self.assertEqual(codes(Q.line_findings(line)), [])

    def test_inferred_battery_by_captain_is_no_hit(self):
        line = dict(FX['by_captain'][0], tier='inferred')
        self.assertEqual(codes(Q.line_findings(line)), [])

    def test_gap_lines_are_not_read(self):
        self.assertEqual(Q.line_findings(dict(FX['layer_words'][0], type='gap')), [])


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
