"""Tests of the FP1 lane D mechanical rules of the kit evidence checker (tools/bt/kit_evidence_fp1d.py, hooked in kit_evidence_check.py): NOTE_LINE_POINTER, NOTE_REANCHORED and NOTE_TITLE_CUT.
The defect fixtures are lines of us-3c-1d, us-3c-2d and us-2c-1d as HEAD held them before the lane fixed them (tests/governance/fixtures/fp1d_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp1d.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_fp1d as Q
import kit_evidence_rules as RU

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp1d_defect_lines.json'), encoding='utf-8'))['lines']
LANE_GROUPS = ('us-3c-1d', 'us-3c-2d', 'us-2c-1d')


def codes(found):
    return sorted({c for c, _m in found})


def live_lines(groups=None):
    for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
        g = os.path.basename(f)[:-6]
        if g.startswith('examples') or (groups and g not in groups):
            continue
        for l in open(f, encoding='utf-8'):
            if l.startswith('{') and '"evidence"' in l[:30]:
                yield json.loads(l)


class Rules(unittest.TestCase):
    def test_codes_are_in_the_contract_and_the_rule_table(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)

    def test_levels(self):
        self.assertEqual(RU.level('NOTE_REANCHORED'), 'error')
        self.assertEqual(RU.level('NOTE_TITLE_CUT'), 'error')
        self.assertEqual(RU.level('NOTE_LINE_POINTER'), 'warning')        # advisory until the other lanes' groups are clean

    def test_the_pre_fix_lines_are_hits(self):
        self.assertIn('NOTE_REANCHORED', codes(Q.line_findings(L['us-2c-1d:0316'])))
        self.assertIn('NOTE_TITLE_CUT', codes(Q.line_findings(L['us-2c-1d:0383'])))
        self.assertIn('NOTE_TITLE_CUT', codes(Q.line_findings(L['us-2c-1d:0415'])))
        for i in ('us-3c-1d:0156', 'us-3c-1d:0352', 'us-3c-2d:0034'):
            self.assertIn('NOTE_LINE_POINTER', codes(Q.line_findings(L[i])), i)

    def test_a_clean_note_and_a_gap_line_are_no_hit(self):
        o = copy.deepcopy(L['us-3c-2d:0034'])
        o['note'] = 'The footnote of the page is carried as a line of its own.'
        o['value'] = {'detail': 'The footnote of the page reads "x".'}
        self.assertEqual(Q.line_findings(o), [])
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': '(next line)'}), [])

    def test_the_quote_and_the_anchors_are_not_read(self):
        o = copy.deepcopy(L['us-3c-2d:0034'])
        o['note'] = 'ok'
        o['value'] = {}
        o['quote'] = 'the text (next line) of the source'
        o['anchor'] = [{'text': 'see its note', 'offset': 1}]
        self.assertEqual(Q.line_findings(o), [])

    def test_a_waiver_clears_a_hit_and_a_stale_waiver_is_an_error(self):
        o = copy.deepcopy(L['us-2c-1d:0316'])
        o['waive_rules'] = {'NOTE_REANCHORED': 'the sentence is a quotation of the source that names the re-anchoring in its own words'}
        errs, waived = RU.resolve(o, Q.line_findings(o))
        self.assertEqual([c for c, _m in errs if c == 'NOTE_REANCHORED'], [])
        o['note'] = 'clean'
        errs, waived = RU.resolve(o, Q.line_findings(o))
        self.assertIn('WAIVER', [c for c, _m in errs])


class TheFixedLines(unittest.TestCase):
    def test_no_line_of_the_three_groups_carries_a_hit(self):
        hits = [(o['id'], codes(Q.line_findings(o))) for o in live_lines(LANE_GROUPS) if Q.line_findings(o) and not set(Q.CODES) <= set((o.get('waive_rules') or {}))]
        self.assertEqual(hits, [])

    def test_the_named_lines(self):
        by = {o['id']: o for o in live_lines(LANE_GROUPS)}
        self.assertNotIn('Re-anchored', by['us-2c-1d:0316']['note'])
        self.assertIn('p. 760', by['us-2c-1d:0383']['note'])
        self.assertIn('148th Pennsylvania Volunteers, p. 760', by['us-2c-1d:0383']['note'])


if __name__ == '__main__':
    unittest.main()
