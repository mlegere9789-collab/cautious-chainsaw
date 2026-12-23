"""Tests of the FP2 lane P rules of the kit evidence checker (tools/bt/kit_evidence_fp2p.py, hooked in kit_evidence_check.py): CITATION_YEAR_MISMATCH, SUPERSEDES_OTHER_FACT,
SPAN_SENTENCE_DAYS_PRINTED and BASIS_KIND_NOT_NAMED. The defect fixtures are lines of us-1c and us-12c as the snapshot held them before the fixes (tests/governance/fixtures/fp2p_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp2p.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_fp2p as Q
import kit_evidence_rules as RU

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2p_defect_lines.json'), encoding='utf-8'))
L, G = F['lines'], F['groups']


def codes(found):
    return sorted({c for c, _m in found})


class Rules(unittest.TestCase):
    def test_codes_are_in_the_contract_and_the_levels_are_as_declared(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.ADVISORY_CODES else 'error')

    def test_citation_year(self):
        o = L['us-1c:0498']
        self.assertEqual(codes(Q.line_findings(o, lines=L)), ['CITATION_YEAR_MISMATCH'])
        fixed = copy.deepcopy(o)
        fixed['value']['note'] = fixed['value']['note'].replace('Warren, 1889', 'Warren, 1890')
        self.assertEqual(Q.line_findings(fixed, lines=L), [])

    def test_supersedes_another_event(self):
        o = L['us-1c:0648']
        self.assertEqual(codes(Q.line_findings(o, lines=L)), ['SUPERSEDES_OTHER_FACT'])
        fixed = {k: v for k, v in o.items() if k != 'supersedes'}
        self.assertEqual(Q.line_findings(fixed, lines=L), [])

    def test_a_supersession_of_the_same_fact_is_not_a_hit(self):
        p = {'type': 'evidence', 'id': 'g:1', 'unit_id': 'u', 'field': 'officer', 'value': {'name': 'Kress', 'event': 'killed'}}
        o = {'type': 'evidence', 'id': 'g:2', 'unit_id': 'u', 'field': 'officer', 'value': {'name': 'John A. Kress', 'event': 'killed'}, 'supersedes': 'g:1'}
        self.assertEqual(Q.line_findings(o, lines={'g:1': p, 'g:2': o}), [])

    def test_span_sentence(self):
        for i in G['span']:
            self.assertEqual(codes(Q.line_findings(L[i], lines=L)), ['SPAN_SENTENCE_DAYS_PRINTED'], i)
        o = copy.deepcopy(L['us-1c:0638'])
        o['as_of_basis'] = o['as_of_basis'][:1]
        self.assertNotIn('SPAN_SENTENCE_DAYS_PRINTED', codes(Q.line_findings(o, lines=L)))

    def test_kind_not_named(self):
        for i in G['kind']:
            self.assertEqual(codes(Q.line_findings(L[i], lines=L)), ['BASIS_KIND_NOT_NAMED'], i)
        o = copy.deepcopy(L['us-1c:0454'])
        o['basis'] = 'estimate_in_report'
        self.assertEqual(Q.line_findings(o, lines=L), [])

    def test_clean_lines_are_not_hit(self):
        for i in G['clean']:
            self.assertEqual(Q.line_findings(L[i], lines=L), [], i)

    def test_waiver_clears_an_error_hit(self):
        o = dict(L['us-1c:0638'], waive_rules={'SPAN_SENTENCE_DAYS_PRINTED': 'the two days of the span are printed in the report and the sentence is kept for the reason named in the note of the line'})
        errs, waived = RU.resolve(o, Q.line_findings(o, lines=L))
        self.assertEqual(waived, ['SPAN_SENTENCE_DAYS_PRINTED'])

    def test_a_gap_line_is_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'is the span the statement describes'}), [])


class Live(unittest.TestCase):
    def test_no_error_level_hit_in_the_26_groups(self):
        bad = []
        for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
            if os.path.basename(f).startswith('examples'):
                continue
            objs = [json.loads(l) for l in open(f, encoding='utf-8') if l.strip()]
            lines = {o['id']: o for o in objs if isinstance(o, dict) and 'id' in o}
            for o in objs:
                if isinstance(o, dict) and o.get('type') == 'evidence':
                    for c, _m in Q.line_findings(o, lines=lines):
                        if c not in Q.ADVISORY_CODES and not (o.get('waive_rules') or {}).get(c):
                            bad.append((o['id'], c))
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main()
