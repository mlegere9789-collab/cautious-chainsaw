"""Tests of the FP8 lane A rules of the kit evidence checker (tools/bt/kit_evidence_fp8a.py, hooked in kit_evidence_check.py): sentences that the FP8 second readers found false and lane A rewrote, quotes that
keep a damaged word of the text layer with a silent note, an opening bracket whose closing bracket the layer printed as a letter, a documented 'engaged' that no quote or anchor carries, and the stock sentence
about the order of two columns of OR27-2 p. 291. The defect fixtures are the lines as origin/main-2hmypf (f88b09cd) held them (tests/governance/fixtures/fp8a_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp8a.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp8a as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp8a_defect_lines.json'), encoding='utf-8'))


def codes(found):
    return sorted({c for c, _m in found})


class Rules(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit(self):
        for key, code in (('false_sentences', 'FP8A_FALSE_SENTENCE'), ('layer_words', 'FP8A_LAYER_WORD_SILENT'), ('brackets', 'FP8A_BRACKET_MISPRINT_SILENT'),
                          ('engaged', 'FP8A_ENGAGED_UNSUPPORTED'), ('column_order', 'FP8A_COLUMN_ORDER_CLAIM')):
            for line in FX[key]:
                self.assertEqual(codes(Q.line_findings(line)), [code], line['id'])

    def test_each_false_sentence_and_layer_word_has_a_pre_fix_line(self):
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(line))) for line in FX['false_sentences']), rx.pattern)
        seen = {w for rx, w, _p in Q.LAYER_WORDS if any(rx.search(line['quote']) for line in FX['layer_words'])}
        self.assertTrue({'diiring', 'ofl&cer', 'wbo', 'Tery', 'pecuhar', 'isoth', "mai'ch", 'colorhearer', 'TOE', 'knap sacks', 'con trasted', 'Gradu ally', 'aiul', 'lorce'} <= seen)

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP8A_WARNING_CODES else 'error')

    def test_named_layer_word_is_no_hit(self):
        line = {'type': 'evidence', 'id': 'x:1', 'quote': "My loss diiring the two and a half hours' fighting was 7 men wounded", 'note': "The text layer prints 'diiring' for 'during'."}
        self.assertEqual(codes(Q.line_findings(line)), [])

    def test_the_24th_michigan_sentence_is_right(self):
        line = {'type': 'evidence', 'id': 'x:1', 'unit_id': 'us-1c-1d-meredith-24mi', 'note': "The same book prints (p. 142) that the regiment was furnished with the 'Black Hats' 'peculiar to the Iron Brigade'."}
        self.assertEqual(codes(Q.line_findings(line)), [])

    def test_gap_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': FX['column_order'][0]['note']}), [])


class LiveGroups(unittest.TestCase):
    def test_error_rules_have_no_hit_in_the_26_groups(self):
        hits = []
        for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
            if os.path.basename(f).startswith('examples'):
                continue
            with open(f, encoding='utf-8') as fh:
                for l in fh:
                    if l.strip():
                        o = json.loads(l)
                        hits += [(o['id'], c) for c, _m in Q.line_findings(o) if c not in Q.FP8A_WARNING_CODES]
        self.assertEqual(hits, [])

    def test_no_line_of_the_seven_groups_of_lane_a_holds_any_hit(self):
        hits = []
        for g in ('us-11c', 'army-hq', 'us-12c', 'us-1c', 'us-5c', 'us-art-corps', 'us-art-reserve-horse'):
            with open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8') as fh:
                for l in fh:
                    if l.strip():
                        o = json.loads(l)
                        hits += [(o['id'], c) for c, _m in Q.line_findings(o)]
        self.assertEqual(hits, [])


if __name__ == '__main__':
    unittest.main()
