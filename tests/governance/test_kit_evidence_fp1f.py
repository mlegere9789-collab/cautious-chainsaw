"""Tests of the FP1 fix-lane-F rules of the kit evidence checker (tools/bt/kit_evidence_fp1f.py, hooked in kit_evidence_check.py): WAIVER_SCAN_HELD, QUOTE_MODE_NO_CORRECTION,
NOTE_BADGE_TEMPLATE_OFF_FIELD, DETAIL_COMPANIES_PRESENT, KIND_TOTAL_WITH_RANK, AS_OF_CONTEXT_CIRCULAR. The defect fixtures are lines of us-5c, us-6c and us-cav as HEAD held them before the fixes
(tests/governance/fixtures/fp1f_defect_lines.json); a test that needs a source that is not held is skipped, not failed.
Run: python3 -I tests/governance/test_kit_evidence_fp1f.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_fp1f as Q
import kit_evidence_rules as RU

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp1f_defect_lines.json'), encoding='utf-8'))
L, EXP = F['lines'], F['expected']
SOURCES = json.load(open(os.path.join(K.EV, 'sources.json'), encoding='utf-8'))['sources']


class Light:
    """what the rules read of a Source (its record and the path of its text), without building the full source model"""
    def __init__(self, rec):
        self.rec = rec
        self.path = os.path.join(K.ROOT, rec['local_path'])


def source_of(o):
    sid = o.get('source_id')
    if sid in SOURCES:
        return Light(SOURCES[sid])
    g = o['id'].split(':')[0]
    for l in open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8'):
        if l.startswith('{"type":"source"') and '"%s"' % sid in l[:60]:
            return Light(json.loads(l))
    return None


def codes(found):
    return sorted({c for c, _m in found})


class Rules(unittest.TestCase):
    def test_codes_are_errors_in_the_contract_and_a_waiver_can_excuse_them(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'error')

    def test_every_defect_line_of_the_fixture_is_a_hit_of_its_code(self):
        self.assertGreaterEqual(len(L), 12)
        seen = 0
        for i, o in L.items():
            src = source_of(o)
            if o.get('source_id') and src is None:
                continue
            seen += 1
            self.assertEqual(codes(Q.line_findings(o, src)), [EXP[i]], i)
        self.assertGreaterEqual(seen, 8)

    def test_a_line_of_another_group_is_not_read_until_enforce_all(self):
        o = copy.deepcopy(L['us-5c:0073']); o['id'] = 'us-12c:0900'
        self.assertEqual(Q.line_findings(o), [])
        Q.ENFORCE_ALL = True
        try:
            self.assertEqual(codes(Q.line_findings(o)), ['DETAIL_COMPANIES_PRESENT'])
        finally:
            Q.ENFORCE_ALL = False

    def test_the_fixed_forms_are_no_hit(self):
        o = copy.deepcopy(L['us-5c:0073']); o['value']['detail'] = "Six companies, as the table prints the regiment ('six companies')."
        self.assertEqual(Q.line_findings(o), [])
        o = copy.deepcopy(L['us-5c:0194']); o['value']['killed'] = {'enlisted': 8}
        self.assertEqual(Q.line_findings(o), [])
        o = copy.deepcopy(L['us-6c:0248']); o['note'] = o['note'].replace('for the badge', 'for the arm')
        self.assertEqual(Q.line_findings(o), [])
        o = copy.deepcopy(L['us-5c:0044']); o.pop('quote_mode'); o.pop('image')
        self.assertEqual(Q.line_findings(o, source_of(o)), [])

    def test_a_kind_total_without_a_printed_rank_is_no_hit(self):
        o = copy.deepcopy(L['us-5c:0194']); o['quote'] = 'the regiment lost 8 killed, 60 wounded and 3 missing.'
        self.assertEqual(Q.line_findings(o), [])

    def test_a_waiver_with_a_reason_clears_a_hit(self):
        o = copy.deepcopy(L['us-5c:0073']); o['waive_rules'] = {'DETAIL_COMPANIES_PRESENT': 'the table prints the word present beside the count in this regiment entry'}
        errs, waived = RU.resolve(o, Q.line_findings(o))
        self.assertFalse(errs); self.assertEqual(waived, ['DETAIL_COMPANIES_PRESENT'])

    def test_the_live_lines_of_the_three_groups_are_clean(self):
        n = 0
        for g in Q.ENFORCED_GROUPS:
            for l in open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8'):
                if not l.startswith('{"type":"evidence"'):
                    continue
                o = json.loads(l)
                src = source_of(o) if o.get('source_id') else None
                if o.get('source_id') and src is None:
                    continue
                n += 1
                self.assertEqual(Q.line_findings(o, src), [], o['id'])
        self.assertGreater(n, 400)


if __name__ == '__main__':
    unittest.main()
