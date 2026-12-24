"""Tests of the FP7b lane C rules of the kit evidence checker (tools/bt/kit_evidence_fp7bC.py, hooked in kit_evidence_check.py): a check that miscounts the figures of a return row, a rank_printed that drops the
ordinal the quote prints, and sentences that the FP7b second readers found false. The defect fixtures are lines as origin/main-2hmypf (c6c4ef9b) held them before the lane C fixes
(tests/governance/fixtures/fp7bc_defect_lines.json); the controls are the fixed lines, which the rules must not flag.
Run: python3 -I tests/governance/test_kit_evidence_fp7bC.py"""
import json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp7bC as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp7bc_defect_lines.json'), encoding='utf-8'))


def codes(found):
    return sorted({c for c, _m in found})


class Rules(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, lines in FX['lines'].items():
            for line in lines:
                self.assertIn(code, codes(Q.line_findings(line)), '%s %s' % (code, line['id']))

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP7BC_WARNING_CODES else 'error')

    def test_fixed_lines_are_no_hit(self):
        for line in FX['controls']['fixed']:
            self.assertEqual(codes(Q.line_findings(line)), [], line['id'])

    def test_check_count_words_and_digits(self):
        line = json.loads(json.dumps(FX['lines']['FP7BC_CHECK_FIGURE_COUNT'][0]))
        for ck, hit in (('the four figures add to the printed aggregate 80', False), ('the 4 figures add to the printed aggregate 80', False),
                        ('the five figures add to the printed aggregate 80', True), ('the 5 figures add to the printed aggregate 80', True)):
            line['checks'] = [ck]
            self.assertEqual('FP7BC_CHECK_FIGURE_COUNT' in codes(Q.line_findings(line)), hit, ck)

    def test_rank_printed_with_ordinal_is_no_hit(self):
        line = json.loads(json.dumps(FX['lines']['FP7BC_RANK_PRINTED_ORDINAL'][0]))
        line['value']['rank_printed'] = 'Second Lieut.'
        self.assertEqual(codes(Q.line_findings(line)), [])
        line['value']['rank_printed'] = 'Lieut.'
        self.assertEqual(codes(Q.line_findings(line)), ['FP7BC_RANK_PRINTED_ORDINAL'])

    def test_26_groups_hold_no_hit(self):
        import glob
        for p in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
            with open(p, encoding='utf-8') as fh:
                for l in fh:
                    o = json.loads(l)
                    self.assertEqual(Q.line_findings(o), [], o.get('id'))


if __name__ == '__main__':
    unittest.main()
