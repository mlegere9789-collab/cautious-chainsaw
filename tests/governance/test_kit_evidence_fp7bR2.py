"""Tests of the FP7b residual lane R2 rule of the kit evidence checker (tools/bt/kit_evidence_fp7bR2.py, hooked in kit_evidence_check.py): sentences that lane R2 found false against the source and rewrote
(a unit said to be named only by the heading of a report whose body names it; the text layer said to print hyphens where it prints em dashes). The defect fixtures are the notes as origin/main-2hmypf (df16f34c)
held them (tests/governance/fixtures/fp7br2_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp7bR2.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp7bR2 as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp7br2_defect_lines.json'), encoding='utf-8'))


def codes(found):
    return sorted({c for c, _m in found})


class Rules(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit(self):
        for line in FX['false_sentences']:
            self.assertEqual(codes(Q.line_findings(line)), ['FP7BR2_FALSE_SENTENCE'], line['id'])

    def test_each_sentence_of_the_table_has_a_pre_fix_line(self):
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(line['note']) for line in FX['false_sentences']), rx.pattern)

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP7BR2_WARNING_CODES else 'error')

    def test_the_rewritten_sentence_is_no_hit(self):
        line = {'type': 'evidence', 'id': 'x:1', 'note': "the Second Corps is named by the report heading (anchor) and by the narrative of the report ('On the morning of June 28, the Second Corps marched', p. 367), not by the quoted sentence."}
        self.assertEqual(codes(Q.line_findings(line)), [])

    def test_gap_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': FX['false_sentences'][0]['note']}), [])


class LiveGroups(unittest.TestCase):
    def test_no_line_of_the_26_groups_holds_a_hit(self):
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
        self.assertEqual(hits, [])


if __name__ == '__main__':
    unittest.main()
