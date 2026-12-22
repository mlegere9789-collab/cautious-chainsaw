"""Tests of the FP1 lane B mechanical rules of the kit evidence checker (tools/bt/kit_evidence_fp1b.py, hooked in kit_evidence_check.py): NOTE_OTHER_UNIT_SENTENCE, NOTE_FOX_STATE_VOLUME,
ANCHOR_LAYER_MISPRINT, ORGTABLE_DIVISION_CLAUSE and COMBINED_KINDS_UNPRINTED, and of the lines of us-2c-2d3d that carried those faults before lane B fixed them. The defect fixtures are lines as HEAD held
them (tests/governance/fixtures/fp1b_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp1b.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_fp1b as Q
import kit_evidence_rules as RU

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp1b_defect_lines.json'), encoding='utf-8'))
L = F['lines']


def live(i):
    g = i.split(':')[0]
    for l in open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8'):
        if '"%s"' % i in l[:90]:
            o = json.loads(l)
            if o.get('id') == i:
                return o


def codes(found):
    return sorted({c for c, _m in found})


def all_live_lines():
    for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
        if os.path.basename(f).startswith('examples'):
            continue
        for l in open(f, encoding='utf-8'):
            if l.startswith('{"type"') and '"evidence"' in l[:20]:
                yield json.loads(l)


EXPECT = {'us-2c-2d3d:0392': 'NOTE_OTHER_UNIT_SENTENCE', 'us-2c-2d3d:0397': 'NOTE_OTHER_UNIT_SENTENCE', 'us-2c-2d3d:0398': 'NOTE_OTHER_UNIT_SENTENCE', 'us-2c-2d3d:0399': 'NOTE_OTHER_UNIT_SENTENCE',
          'us-2c-2d3d:0400': 'NOTE_OTHER_UNIT_SENTENCE', 'us-2c-2d3d:0521': 'NOTE_FOX_STATE_VOLUME', 'us-2c-2d3d:0523': 'NOTE_FOX_STATE_VOLUME', 'us-2c-2d3d:0529': 'NOTE_FOX_STATE_VOLUME',
          'us-2c-2d3d:0183': 'ANCHOR_LAYER_MISPRINT', 'us-2c-2d3d:0318': 'ANCHOR_LAYER_MISPRINT', 'us-2c-2d3d:0015': 'ORGTABLE_DIVISION_CLAUSE', 'us-2c-2d3d:0511': 'COMBINED_KINDS_UNPRINTED',
          'us-2c-2d3d:0513': 'COMBINED_KINDS_UNPRINTED'}


class Rules(unittest.TestCase):
    def test_codes_are_in_the_contract_and_the_levels_are_as_declared(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.ADVISORY_CODES else 'error')

    def test_every_defect_line_of_the_fixture_is_a_hit(self):
        for i, want in EXPECT.items():
            self.assertIn(want, codes(Q.line_findings(L[i])), i)

    def test_a_line_of_the_owner_unit_is_no_hit_for_the_other_unit_sentence(self):
        o = copy.deepcopy(L['us-2c-2d3d:0392'])
        o['unit_id'] = 'us-2c-2d-webb-106pa'
        self.assertEqual(Q.other_unit_findings(o), [])

    def test_a_waiver_with_a_reason_clears_a_hit_and_a_stale_one_is_an_error(self):
        o = copy.deepcopy(L['us-2c-2d3d:0318'])
        o['waive_rules'] = {'ANCHOR_LAYER_MISPRINT': "the scan of Fox p. 223 prints WILLARD'S; the anchor keeps the layer's word as the verifier reads it"}
        errs, waived = RU.resolve(o, Q.line_findings(o))
        self.assertEqual(errs, [])
        self.assertEqual(waived, ['ANCHOR_LAYER_MISPRINT'])
        for a in o['anchor']:
            a['text'] = a['text'].replace("WILLAKD'S BRIGADE", '').strip()
        errs, _w = RU.resolve(o, Q.line_findings(o))
        self.assertEqual([c for c, _m in errs], ['WAIVER'])

    def test_only_evidence_lines_are_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'the Ohio volume (FOX-1889 p. 1-2)'}), [])


class TheFixedLines(unittest.TestCase):
    def test_the_live_lines_of_the_fixture_carry_no_hit(self):
        for i, want in EXPECT.items():
            o = live(i)
            self.assertIsNotNone(o, i)
            self.assertNotIn(want, codes(Q.line_findings(o)), i)

    def test_the_26_groups_hold_no_hit_of_the_four_error_rules(self):
        errs = [o['id'] for o in all_live_lines() for c, _m in Q.line_findings(o) if c in Q.CODES and c not in Q.ADVISORY_CODES and not (o.get('waive_rules') or {}).get(c)]
        self.assertEqual(errs, [])


if __name__ == '__main__':
    unittest.main()
