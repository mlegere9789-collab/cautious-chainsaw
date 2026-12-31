"""Tests of the audit of the person-field gaps (tools/bt/kit_person_audit.py) and of the state in which it left the evidence files and the record.
Run: python3 -I tests/governance/test_kit_person_audit.py"""
import glob, gzip, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_person_audit as A
import kit_gap_precision as GP

EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')
REC = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'gap-search-record.json.gz')
PERSON_FIELDS = {'commander', 'officer'}
FIGURE_RULES = {'X0_FORM', 'X1_ARM', 'X2_SCOPE', 'X5_CONTEXT', 'X0_FORM_CS', 'X1_ARM_CS', 'X2_SCOPE_CS', 'X5_CONTEXT_CS', 'X2_SCOPE_2C'}


def gaps():
    for fp in sorted(glob.glob(os.path.join(EV, '*.jsonl'))):
        if os.path.basename(fp).startswith('examples'):
            continue
        with open(fp, encoding='utf-8') as f:
            for raw in f:
                if '"gap"' not in raw:
                    continue
                o = json.loads(raw)
                if o.get('type') == 'gap':
                    yield os.path.basename(fp)[:-6], o


class Mentions(unittest.TestCase):
    def test_designations_in_their_printed_forms(self):
        t = 'The 13th Mississippi, Col. J. W. Carter, the Seventeenth Mississippi and the 18th Ga. and the One hundred and forty-eighth Pennsylvania.'
        got = [t[s:e] for s, e in A.mentions('cs-mclaws:0151', t)]
        self.assertEqual(got, ['13th Mississippi', 'Seventeenth Mississippi', '18th Ga.'])
        got = [t[s:e] for s, e in A.mentions('us-2c-1d:0264', 'Caldwell and the One hundred and forty-eighth Pennsylvania, 148th Penn.')]
        self.assertEqual(len(got), 3)

    def test_a_surname_with_the_ocr_hyphen(self):
        self.assertEqual(len(A.mentions('cs-art-3c:0108', "Crenshaw's battery and the Cren- shaw guns")), 2)

    def test_ocr_forms_of_the_number(self):
        t = 'the l3th Mass. and the 7 Ind'
        self.assertEqual(len(A.mentions('us-1c:0682', t)), 2)


class Persons(unittest.TestCase):
    def test_rank_and_name_either_side(self):
        t = 'the Third Brigade, Col. Paul Frank. The 57th New York, Lieut. Col. Alford B. Chapman; Brooke, colonel of the 53d'
        ps = A.persons(t, 0, len(t))
        names = {n.split()[-1] for r, n, p in ps}
        self.assertTrue({'Frank', 'Chapman', 'Brooke'} <= names, names)

    def test_classes(self):
        row = ['ck', 'rel', 100, 110, 'x' * 100 + 'Zook, Col. Paul Frank.' + 'y' * 100, 0, ['rel']]
        self.assertEqual(A.classify(row), 'D')
        quiet = ['ck', 'rel', 100, 110, 'x' * 300 + 'Caldwell commanded' + 'y' * 300, 0, ['rel']]
        self.assertEqual(A.classify(quiet), 'N')

    def test_succession_words(self):
        for t in ('took command of the brigade', 'Colonel Brooke assumed command', 'the ranking officer after the battle', 'was succeeded by', 'devolved upon him'):
            self.assertTrue(A.SUCC2_RX.search(t), t)
        self.assertFalse(A.SUCC2_RX.search('Colonel Brooke, commanding the brigade, moved forward'))


class State(unittest.TestCase):
    """The person-field gaps that this audit rewrote carry person-field rules, measured at 400 or more with no miss, and no figure rule."""

    def setUp(self):
        with gzip.open(REC, 'rt', encoding='utf-8') as f:
            self.rec = json.load(f)

    def test_person_rules_are_measured(self):
        for rid in ('PX_CONTEXT_2C1D', 'PX_QUIET_2C1D', 'PX_NOBATTLE_1C'):
            r = self.rec['precision']['rules'][rid]
            self.assertGreaterEqual(r['sample'], 400, rid)
            self.assertEqual(r['misses'], 0, rid)
            self.assertEqual(GP.rule_findings(rid, r), [], rid)

    def test_no_figure_rule_sets_a_person_field_mention_aside(self):
        bad = []
        for grp, g in gaps():
            fields = set(g.get('fields') or [g.get('field')])
            if not (fields & PERSON_FIELDS) or g.get('result') != 'not_found':
                continue
            sa = ((g.get('scope') or {}).get('precision') or {}).get('set_aside') or {}
            hit = set(sa) & FIGURE_RULES
            if hit and g['id'] not in ('us-2c-2d3d:0517',):             # the 25 arm-rule mentions of this gap were all read again (its note says so)
                bad.append((g['id'], sorted(hit)))
        self.assertEqual(bad, [])

    def test_the_wrong_gaps_left_the_files(self):
        ids = {g['id'] for _grp, g in gaps()}
        self.assertNotIn('cs-art-3c:0108', ids)
        self.assertNotIn('cs-mclaws:0151', ids)
        for grp, g in gaps():
            if g['id'] == 'us-art-corps:0312':
                self.assertNotIn('commander', g['fields'])

    def test_the_lines_that_took_their_place(self):
        want = {('cs-art-3c', 'cs-3c-res-art-pegram-crenshaw'): 'A. B. Johnston',      # DEC-RECON-ROSTER-2: CS.ART.Crenshaw is a unit of the roster (its lines name the roster id since the evidence re-key)
                 ('cs-mclaws', 'cs-1c-mclaws-barksdale-13ms'): 'J. W. Carter', ('cs-mclaws', 'cs-1c-mclaws-wofford-16ga'): 'Goode Bryan',
                ('us-art-corps', 'us-1c-art-1nye'): 'Gilbert H. Reynolds'}
        found = set()
        for grp in {k[0] for k in want}:
            with open(os.path.join(EV, grp + '.jsonl'), encoding='utf-8') as f:
                for raw in f:
                    o = json.loads(raw)
                    if o.get('type') == 'evidence' and o.get('field') == 'commander' and (grp, o['unit_id']) in want and o['value']['name'] == want[(grp, o['unit_id'])]:
                        found.add((grp, o['unit_id']))
        self.assertEqual(found, set(want))


if __name__ == '__main__':
    unittest.main()
