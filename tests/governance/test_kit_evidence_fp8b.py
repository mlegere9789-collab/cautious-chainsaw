"""Tests of the FP8 lane B rules of the kit evidence checker (tools/bt/kit_evidence_fp8b.py, hooked in kit_evidence_check.py): the stock sentence of the cavalry table that says the text layer misprints the
order of the columns (false for OR27-2 p. 291), the exact quote of a row of the organization table that ends on the layer's comma where the page prints a full stop, and a documented guns line whose state engaged
is carried by neither the quote nor an anchor. The defect fixtures are the lines as origin/main-2hmypf held them before the lane (tests/governance/fixtures/fp8b_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp8b.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp8b as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp8b_defect_lines.json'), encoding='utf-8'))


def codes(found):
    return sorted({c for c, _m in found})


class Rules(unittest.TestCase):
    def test_stock_sentence_lines_are_hits(self):
        for line in FX['stock_column_order']:
            self.assertIn('FP8B_STOCK_COLUMN_ORDER', codes(Q.line_findings(line)), line['id'])

    def test_row_end_comma_lines_are_hits(self):
        for line in FX['org_row_end_comma']:
            self.assertEqual(codes(Q.line_findings(line)), ['FP8B_ORGROW_END_COMMA'], line['id'])
            cut = dict(line, quote=line['quote'].rstrip()[:-1])
            self.assertEqual(codes(Q.line_findings(cut)), [], line['id'])

    def test_engaged_lines(self):
        self.assertEqual(codes(Q.line_findings(FX['engaged_not_carried'][0])), ['FP8B_ENGAGED_NOT_CARRIED'])
        anchored = dict(FX['engaged_not_carried'][0], anchor=[{'text': "Captains Moore's and Hart's batteries engaged their right battery", 'offset': 1}])
        self.assertEqual(codes(Q.line_findings(anchored)), [])

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP8B_WARNING_CODES else 'error')

    def test_gap_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'misprints the order of its two columns'}), [])


class LiveGroups(unittest.TestCase):
    def test_hits_in_the_26_groups(self):
        hits = []
        for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
            if os.path.basename(f).startswith('examples'):
                continue
            with open(f, encoding='utf-8') as fh:
                for l in fh:
                    if l.startswith('{"type":"evidence"') or l.startswith('{"type": "evidence"'):
                        o = json.loads(l)
                        for c, _m in Q.line_findings(o):
                            hits.append((o['id'], c))
        # the two error rules hold no hit; the warning rule held us-art-corps:0278 (a line of lane A) until lane A anchored the sentence 'In this engagement, or artillery duel' (FP8 lane A): no hit now, to be promoted
        self.assertEqual(sorted(h for h in hits if h[1] not in Q.FP8B_WARNING_CODES), [])
        self.assertEqual(sorted(h[0] for h in hits if h[1] in Q.FP8B_WARNING_CODES), [])


if __name__ == '__main__':
    unittest.main()
