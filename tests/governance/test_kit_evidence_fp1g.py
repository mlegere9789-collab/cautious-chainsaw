"""Tests of the FP1 lane G rules of the kit evidence checker (tools/bt/kit_evidence_fp1g.py, hooked in kit_evidence_check.py): NOTE_FALSE_CORRECTION_CLAIM (error), LABEL_READ_ORDINAL,
VALUE_PRINTED_LAYER_MISPRINT and DAMAGED_QUOTE_NOTE_SILENT (advisory), and the lines of the six groups of the lane as the FP1 snapshot held them before the fixes
(tests/governance/fixtures/fp1g_defect_lines.json). Run: python3 -I tests/governance/test_kit_evidence_fp1g.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_fp1g as Q
import kit_evidence_rules as RU

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp1g_defect_lines.json'), encoding='utf-8'))
L = F['lines']
GROUPS = ('cs-art-1c', 'cs-art-2c', 'cs-art-3c', 'cs-cav', 'cs-anderson', 'cs-early')


def codes(found):
    return sorted({c for c, _m in found})


class Rules(unittest.TestCase):
    def test_codes_are_in_the_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS)); self.assertIn(c, RU.RULE_CODES)
        self.assertEqual(RU.level('NOTE_FALSE_CORRECTION_CLAIM'), 'error')
        for c in Q.ADVISORY_CODES:
            self.assertEqual(RU.level(c), 'warning')

    def test_snapshot_lines_are_hits(self):
        for code, ids in F['expect'].items():
            for i in ids:
                self.assertIn(code, codes(Q.line_findings(L[i])), i)

    def test_false_claim_cleared_by_mode_or_waiver(self):
        o = copy.deepcopy(L['cs-art-3c:0046'])
        self.assertEqual(codes(Q.line_findings(o)), ['NOTE_FALSE_CORRECTION_CLAIM'])
        o2 = dict(o, quote_mode='ocr_corrected')
        self.assertNotIn('NOTE_FALSE_CORRECTION_CLAIM', codes(Q.line_findings(o2)))
        w = dict(o, waive_rules={'NOTE_FALSE_CORRECTION_CLAIM': 'the quote is the raw text layer and the note describes the scan reading of the line before it'})
        errs, waived = RU.resolve(w, Q.line_findings(w))
        self.assertEqual(waived, ['NOTE_FALSE_CORRECTION_CLAIM'])

    def test_label_and_printed_variants(self):
        o = copy.deepcopy(L['cs-anderson:0078'])
        self.assertIn('LABEL_READ_ORDINAL', codes(Q.line_findings(o)))
        o['value']['label_read'] = o['value']['label_read'].replace('3rd', '3d')
        self.assertNotIn('LABEL_READ_ORDINAL', codes(Q.line_findings(o)))
        p = copy.deepcopy(L['cs-art-1c:0095'])
        p['value']['pieces'][0]['printed'] = 'two 10-pounder Parrotts'
        self.assertNotIn('VALUE_PRINTED_LAYER_MISPRINT', codes(Q.line_findings(p)))

    def test_damage_cleared_by_a_note_sentence(self):
        o = copy.deepcopy(L['cs-art-3c:0099'])
        o['note'] += " The text layer prints (^'irgi^ia) for (Virginia)."
        self.assertNotIn('DAMAGED_QUOTE_NOTE_SILENT', codes(Q.line_findings(o)))


class Live(unittest.TestCase):
    def test_the_six_groups_hold_no_hit(self):
        for g in GROUPS:
            for l in open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8'):
                if l.startswith('{"type":"evidence"'):
                    o = json.loads(l)
                    own = [c for c, _m in Q.line_findings(o) if c not in (o.get('waive_rules') or {})]
                    self.assertEqual(own, [], o['id'])


if __name__ == '__main__':
    unittest.main()
