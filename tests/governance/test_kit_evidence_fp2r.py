"""Tests of the FP2 fix-lane-R rules of the kit evidence checker (tools/bt/kit_evidence_fp2r.py, hooked in kit_evidence_check.py): NOTE_REPORT_TITLE_WRONG, NOTE_OR_PART_WRONG, SIDEARM_LONG_ARM,
ANCHOR_OTHER_BATTERY, ASOF_END_CALENDAR, NOTE_LINE_ID_POINTER, DOC_NOTE_SEQUENCE_DAY. The defect fixtures are lines of the six groups of lane R as origin/main-2hmypf 50236b68 held them before the fixes
(tests/governance/fixtures/fp2r_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp2r.py"""
import copy, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_fp2r as Q
import kit_evidence_rules as RU

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2r_defect_lines.json'), encoding='utf-8'))
L, EXP = F['lines'], F['expected']


def codes(found):
    return sorted({c for c, _m in found})


class Raw:
    """what ANCHOR_OTHER_BATTERY reads of a Source: the text of the volume (OR27-1, held under tmp/)"""
    def __init__(self, path):
        self.raw = open(os.path.join(ROOT, path), encoding='utf-8', errors='replace', newline='').read()


OR271 = os.path.join('tmp', 'library', 'or27', 'cu31924077699761_djvu.txt')
HELD = os.path.exists(os.path.join(ROOT, OR271))


def findings(o):
    src = Raw(OR271) if (HELD and o.get('source_id') == 'OR27-1') else None
    return Q.line_findings(o, src)


class Rules(unittest.TestCase):
    def test_codes_are_in_the_contract_and_the_rule_codes_and_the_advisory_ones_are_warnings(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.ADVISORY_CODES else 'error', c)

    def test_every_defect_line_of_the_fixture_is_a_hit_of_its_code_and_of_no_other(self):
        self.assertGreaterEqual(len(L), 13)
        for i, o in L.items():
            if EXP[i] == 'ANCHOR_OTHER_BATTERY' and not HELD:
                continue
            self.assertEqual(codes(findings(o)), [EXP[i]], i)

    def test_the_seven_codes_are_each_covered_by_a_fixture_line(self):
        self.assertEqual(sorted(set(EXP.values())), sorted(Q.CODES))

    def test_the_fixed_forms_are_no_hit(self):
        o = copy.deepcopy(L['army-hq:0118']); o['note'] = o['note'].replace("(Revised Report of the Select Committee on the Soldiers' National Cemetery, 1867)", "(Revised Report made to the Legislature of Pennsylvania, 1867)")
        self.assertEqual(Q.line_findings(o), [])
        o = copy.deepcopy(L['us-5c:0251']); o['note'] = o['note'].replace('OR vol. 25 part 1', 'OR vol. 25 part 2')
        self.assertEqual(Q.line_findings(o), [])
        o = copy.deepcopy(L['us-cav:0269']); o['value']['weapons'] = [w for w in o['value']['weapons'] if 'carbine' not in w['printed']]
        self.assertEqual(Q.line_findings(o), [])
        o = copy.deepcopy(L['us-cav:0269']); o['kit_field'] = 'weapon'
        self.assertEqual(Q.line_findings(o), [])
        o = copy.deepcopy(L['us-art-corps:0208']); o['anchor'] = [a for a in o['anchor'] if 'Battery D' not in a['text']]
        self.assertEqual(findings(o), [])
        o = copy.deepcopy(L['army-hq:0108']); o['value']['items'][0]['share'] = None
        self.assertEqual(Q.line_findings(o), [])
        o = copy.deepcopy(L['army-hq:0108']); o['quote'] = 'some of the men were barefooted, his ragged clothes'
        self.assertEqual(Q.line_findings(o), [])
        o = copy.deepcopy(L['us-5c:0242']); o['note'] = o['note'].replace('the end of the window is the last day of April', 'the end of the window is the day of departure, 29 April')
        o['waive_rules']['ASOF_ENDPOINT'] = 'the end is the day of departure'
        self.assertEqual(Q.line_findings(o), [])
        o = copy.deepcopy(L['us-6c:0114']); o['note'] = o['note'].replace('(0113 and 0166)', '(OR27-1-R237 p. 688)')
        self.assertEqual(Q.line_findings(o), [])
        o = copy.deepcopy(L['us-art-corps:0142']); o['tier'] = 'inferred'
        self.assertEqual(Q.line_findings(o), [])

    def test_a_year_in_parentheses_and_a_reference_to_a_report_are_not_a_pointer(self):
        o = {'type': 'evidence', 'id': 'g:1', 'note': 'History of the Fifth Massachusetts Battery (1902), p. 4; OR27-1-R237 p. 688 (0.5 of a mile).'}
        self.assertEqual(Q.line_findings(o), [])

    def test_an_anchor_that_names_the_units_own_battery_letter_is_no_hit(self):
        o = copy.deepcopy(L['us-art-corps:0208']); o['unit_id'] = 'us-5c-art-1ohl'
        self.assertEqual(findings(o), [])


if __name__ == '__main__':
    unittest.main()
