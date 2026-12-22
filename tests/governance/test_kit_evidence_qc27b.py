"""Tests of the QC-27 mechanical rules of the kit evidence checker, part B (tools/bt/kit_evidence_qc27b.py, hooked in kit_evidence_check.py): ASOF_BEFORE_LEDGER_ARRIVAL, WEAPONS_COMPANIES_UNCARRIED,
SUPERSEDE_CAVEAT_LOST and ANCHOR_AFTER_SIGNATURE. The defect fixtures are the lines as HEAD held them before the part B fixes (tests/governance/fixtures/qc27b_defect_lines.json: the defect lines and the
controls); the population tests read the committed evidence files: the rules have no unwaived hit in the 26 groups.
Run: python3 -I tests/governance/test_kit_evidence_qc27b.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_qc27b as Q
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc27b_defect_lines.json'), encoding='utf-8'))
L = FX['lines']
IDS = json.loads(FX['_doc'].split('ids by family: ', 1)[1])


def codes(o, lines=None, raw=None, start=None, end=None):
    return [c for c, _m in Q.line_findings(o, lines, raw, start, end)]


class AsofBeforeLedgerArrival(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in IDS['arrival']:
            self.assertIn('ASOF_BEFORE_LEDGER_ARRIVAL', codes(L[i]), i)

    def test_controls_are_no_hit(self):
        for i in IDS['arrival_ctrl']:
            self.assertNotIn('ASOF_BEFORE_LEDGER_ARRIVAL', codes(L[i]), i)

    def test_a_start_on_the_gate_day_is_no_hit(self):
        o = copy.deepcopy(L['us-5c:0279'])
        o['as_of'] = '1863-07-02'
        self.assertEqual(codes(o), [])

    def test_a_table_row_is_no_hit(self):
        o = copy.deepcopy(L['us-5c:0279'])
        o['basis'] = 'organization_table'
        self.assertEqual(codes(o), [])

    def test_a_first_day_printed_by_an_anchor_is_no_hit(self):
        o = copy.deepcopy(L['us-5c:0279'])
        o['anchor'] = [{'text': 'On the evening of July 1 the regiment lay at Hanover', 'offset': 1}]
        self.assertEqual(codes(o), [])

    def test_a_waiver_excuses_it(self):
        o = copy.deepcopy(L['us-5c:0279'])
        o['waive_rules'] = {'ASOF_BEFORE_LEDGER_ARRIVAL': 'the line is of the march of 1 July, before the arrival of the unit on the field'}
        errs, _w = RU.resolve(o, Q.line_findings(o))
        self.assertEqual([c for c, _m in errs if c == 'ASOF_BEFORE_LEDGER_ARRIVAL'], [])

    def test_event_floors_and_conventions_are_not_gates(self):
        self.assertEqual(Q.gate_of('us-1c-3d-stannard-13vt')[0], 'us-1c-3d')          # the event floor of the Vermont brigade is no gate: the division's date floor stands
        self.assertEqual(Q.gate_of('cs-1c-pickett-1va')[0], 'cs-1c')                 # a named-period convention is no gate
        self.assertNotIn('us-1c-3d-stannard', Q.gates())
        self.assertNotIn('cs-1c-pickett', Q.gates())


class WeaponsCompaniesUncarried(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in IDS['companies']:
            self.assertEqual(codes(L[i]), ['WEAPONS_COMPANIES_UNCARRIED'], i)

    def test_controls_are_no_hit(self):
        for i in IDS['companies_ctrl']:
            self.assertEqual(codes(L[i]), [], i)

    def test_carrying_the_companies_clears_it(self):
        o = copy.deepcopy(L['us-cav:0268'])
        o['value']['weapons'][0]['companies'] = 'A, B, E and F'
        self.assertEqual(codes(o), [])

    def test_a_quote_without_companies_is_no_hit(self):
        o = copy.deepcopy(L['us-cav:0268'])
        o['quote'] = 'the balance of the regiment present remained mounted with drawn sabers'
        self.assertEqual(codes(o), [])


class SupersedeCaveatLost(unittest.TestCase):
    def lines(self):
        return {i: L[i] for i in IDS['caveat'] + IDS['caveat_support'] + IDS['caveat_ctrl']}

    def test_snapshot_line(self):
        self.assertEqual(codes(L['us-1c:0463'], self.lines()), ['SUPERSEDE_CAVEAT_LOST'])

    def test_the_caveat_in_a_note_clears_it(self):
        o = copy.deepcopy(L['us-1c:0463'])
        o['note'] = "The volume's note to its list (p. 58) says that the numbers of the inscription are those reporting present for duty at the last roll-call before the battle; the list has 100 men and 6 officers more."
        self.assertEqual(codes(o, self.lines()), [])

    def test_a_superseded_line_without_a_caveat_is_no_hit(self):
        self.assertEqual(codes(L['us-3c-1d:0284'], self.lines()), [])


class AnchorAfterSignature(unittest.TestCase):
    def setUp(self):
        self.src = K.get_source('OR27-2')

    def span(self, o):
        h = self.src.locate(o['quote'])
        return h[0]['start'], h[0]['end']

    def test_snapshot_lines(self):
        for i in IDS['signature']:
            s, e = self.span(L[i])
            self.assertEqual(codes(L[i], None, self.src.raw, s, e), ['ANCHOR_AFTER_SIGNATURE'], i)

    def test_control_is_no_hit(self):
        for i in IDS['signature_ctrl']:
            s, e = self.span(L[i])
            self.assertEqual(codes(L[i], None, self.src.raw, s, e), [], i)


class Population(unittest.TestCase):
    """The rules have no unwaived hit in the 26 groups (the checker's own hook reads the same findings)."""

    def test_no_unwaived_hit(self):
        bad = []
        for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
            g = os.path.basename(f)[:-6]
            if g == 'examples':
                continue
            rows = [json.loads(x) for x in open(f, encoding='utf-8') if x.strip()]
            d = {o['id']: o for o in rows if 'id' in o}
            for o in rows:
                if o.get('type') != 'evidence':
                    continue
                w = o.get('waive_rules') or {}
                for c, _m in Q.line_findings(o, d):
                    if c not in w:
                        bad.append((o['id'], c))
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main()
