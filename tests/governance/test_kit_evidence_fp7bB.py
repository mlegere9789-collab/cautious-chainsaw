"""Tests of the FP7b fix lane B rules of the kit evidence checker (tools/bt/kit_evidence_fp7bB.py, hooked in kit_evidence_check.py): families that the second readers of FP7b confirmed in cs-cav, cs-johnson,
cs-art-1c, cs-art-2c, cs-mclaws, cs-pickett and cs-rodes. The defect fixtures are lines as origin/main-2hmypf (c6c4ef9b) held them before the fixes (tests/governance/fixtures/fp7bb_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp7bB.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp7bB as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp7bb_defect_lines.json'), encoding='utf-8'))
MINE = ('cs-cav', 'cs-johnson', 'cs-art-1c', 'cs-art-2c', 'cs-art-3c', 'cs-mclaws', 'cs-pickett', 'cs-rodes', 'cs-heth', 'cs-anderson', 'cs-early', 'cs-hood', 'cs-pender')


def codes(found):
    return sorted({c for c, _m in found})


def source_of(o):
    sid = o.get('source_id')
    if not isinstance(sid, str) or not sid.startswith('OR-25'):
        return None
    try:
        return K.get_source(sid)
    except Exception:
        return None


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, lines in FX['lines'].items():
            for line in lines:
                src = source_of(line)
                if code == 'FP7BB_LAYER_DASH_CLAIM' and src is None:
                    continue                                   # the held text of OR-25-1 is not in this checkout
                self.assertIn(code, codes(Q.line_findings(line, src)), (code, line['id']))

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(line))) for line in FX['lines']['FP7BB_FALSE_SENTENCE']), rx.pattern)

    def test_each_anchor_token_of_the_table_is_in_a_pre_fix_line_or_a_unit_case(self):
        seen = ' '.join(a['text'] for line in FX['lines']['FP7BB_ANCHOR_MISPRINT_SILENT'] for a in line.get('anchor', []))
        for w, _s in Q.ANCHOR_TOKENS:
            self.assertTrue(w in seen or w in ('Kershaw^s', 'Barksdale^s'), w)

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP7BB_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'the inclosures there (OR27-2-R565, pp. 712-714)'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'quote': 'x'}), [])

    def test_unit_cases(self):
        base = {'type': 'evidence', 'id': 'cs-x:0001', 'quote': 'x', 'note': 'x', 'value': {}}

        def cs(**kw):
            return codes(Q.line_findings(dict(base, **kw)))
        self.assertEqual(cs(note="Where the print does not add: the printed total (80 officers, 723 in the aggregate) is not the sum of the five regiment rows (79 officers)."), ['FP7BB_FALSE_SENTENCE'])
        self.assertEqual(cs(note='and the paragraph that follows opens "On July 2".'), ['FP7BB_FALSE_SENTENCE'])
        self.assertEqual(cs(note='and the second paragraph after it opens "On July 2".'), [])
        self.assertEqual(cs(anchor=[{'text': "Barksdale^s Brigade.", 'offset': 1}]), ['FP7BB_ANCHOR_MISPRINT_SILENT'])
        self.assertEqual(cs(anchor=[{'text': "Barksdale^s Brigade.", 'offset': 1}], note="The anchor keeps the text layer's \"Barksdale^s\" for \"Barksdale's\"."), [])
        self.assertEqual(cs(quote_mode='image_row', quote='Total M 356 317 731'), ['FP7BB_ROW_LETTER_SILENT'])
        self.assertEqual(cs(quote_mode='image_row', quote='Total M 356 317 731', note='The text layer prints M for the killed figure 58.'), [])
        self.assertEqual(cs(quote_mode='image_row', quote="Maj. J. A. Smith 356 317"), [])
        self.assertEqual(cs(quote='Total M 356 317 731'), [])
        self.assertEqual(Q.row_letter_tokens('Total M 356 317 731'), ['M'])
        self.assertEqual(Q.row_letter_tokens('Capt. A. B. Smith.'), [])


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

    def test_no_hit_in_the_thirteen_groups(self):
        self.assertEqual(self.hits(MINE), [])

    def test_no_hit_in_the_other_groups_either(self):
        # FP7BB_ROW_LETTER_SILENT was a warning until lane R2 named the layer's letter on the 12 lines of us-1c, us-2c-1d, us-3c-2d and us-6c and promoted it: the 26 groups hold no hit
        others = [os.path.basename(f)[:-6] for f in glob.glob(os.path.join(K.EV, '*.jsonl')) if os.path.basename(f)[:-6] not in MINE and not os.path.basename(f).startswith('examples')]
        self.assertEqual(self.hits(others), [])


if __name__ == '__main__':
    unittest.main()
