"""Tests of the FP1 lane C rules of the kit evidence checker (tools/bt/kit_evidence_fp1c.py, hooked in kit_evidence_check.py): NOTE_LAYER_ORDER_FALSE, NOTE_LAYER_MISQUOTE, STRENGTH_CAVEAT_NOT_CARRIED,
SCAN_HELD_WAIVER_FALSE and TIME_OF_DAY_NOTE_VS_BASIS. The defect fixtures are lines of us-11c and us-12c as HEAD held them before the fixes (tests/governance/fixtures/fp1c_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp1c.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_fp1c as Q
import kit_evidence_rules as RU

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp1c_defect_lines.json'), encoding='utf-8'))
L, G = F['lines'], F['groups']


def codes(found):
    return sorted({c for c, _m in found})


class Rules(unittest.TestCase):
    def test_codes_are_in_the_contract_and_the_levels_are_as_declared(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.ADVISORY_CODES else 'error')

    def test_order_claim(self):
        for i in G['order']:
            self.assertEqual(codes(Q.line_findings(L[i])), ['NOTE_LAYER_ORDER_FALSE'], i)
        for i in G['order_true']:
            self.assertNotIn('NOTE_LAYER_ORDER_FALSE', codes(Q.line_findings(L[i])), i)

    def test_misquotes(self):
        for i in G['misquote']:
            self.assertIn('NOTE_LAYER_MISQUOTE', codes(Q.line_findings(L[i])), i)

    def test_misquote_is_gone_when_the_note_says_what_the_scan_prints(self):
        o = copy.deepcopy(L['us-12c:0105'])
        o['note'] = o['note'].replace("July 3'", "July 2'")
        self.assertNotIn('NOTE_LAYER_MISQUOTE', codes(Q.line_findings(o)))

    def test_caveat(self):
        for i in G['caveat']:
            self.assertEqual(codes(Q.line_findings(L[i])), ['STRENGTH_CAVEAT_NOT_CARRIED'], i)
        o = copy.deepcopy(L['us-11c:0164'])
        o['value']['scope'] = "Eleventh Army Corps total; its Artillery Brigade row 'Does not include Battery K, First Ohio Light Artillery'"
        self.assertEqual(Q.line_findings(o), [])

    def test_held_waiver(self):
        for i in G['held']:
            self.assertIn('SCAN_HELD_WAIVER_FALSE', codes(Q.line_findings(L[i])), i)

    def test_time_of_day(self):
        for i in G['time']:
            self.assertIn('TIME_OF_DAY_NOTE_VS_BASIS', codes(Q.line_findings(L[i])), i)
        o = copy.deepcopy(L['us-12c:0201'])
        o['note'] = o['note'].replace('on the evening of 2 July', 'on the afternoon of 2 July')
        self.assertNotIn('TIME_OF_DAY_NOTE_VS_BASIS', codes(Q.line_findings(o)))

    def test_waiver_clears_an_error_hit(self):
        o = dict(L['us-11c:0164'], waive_rules={'STRENGTH_CAVEAT_NOT_CARRIED': 'the total is quoted for the infantry rows only and the scope names them in the note of the corps line'})
        errs, waived = RU.resolve(o, Q.line_findings(o))
        self.assertEqual(waived, ['STRENGTH_CAVEAT_NOT_CARRIED'])

    def test_a_gap_line_is_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'out of order'}), [])


class Live(unittest.TestCase):
    def test_no_error_level_hit_in_the_26_groups(self):
        bad = []
        for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
            if os.path.basename(f).startswith('examples'):
                continue
            for l in open(f, encoding='utf-8'):
                if l.startswith('{"type"') and '"evidence"' in l[:20]:
                    o = json.loads(l)
                    for c, _m in Q.line_findings(o):
                        if c not in Q.ADVISORY_CODES and not (o.get('waive_rules') or {}).get(c):
                            bad.append((o['id'], c))
        self.assertEqual(bad, [])

    def test_the_two_groups_of_lane_c_hold_no_advisory_hit_either(self):
        bad = []
        for g in ('us-11c', 'us-12c'):
            for l in open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8'):
                if l.startswith('{"type"') and '"evidence"' in l[:20]:
                    o = json.loads(l)
                    bad += [(o['id'], c) for c, _m in Q.line_findings(o)]
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main()
