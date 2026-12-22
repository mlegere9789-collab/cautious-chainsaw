"""Tests of the QC-26 mechanical rules of the kit evidence checker, part B (tools/bt/kit_evidence_qc26b.py, hooked in kit_evidence_check.py): NULL_ASOF_DATED_NOTE, TIER_COMMANDER_ANCHORED and
ADDENDA_FOOTNOTE_OWN_REPORT. The defect fixtures are the lines as HEAD held them before the part B fixes (tests/governance/fixtures/qc26b_defect_lines.json: the defect lines and the controls); the population
tests read the committed evidence files: the rules have no unwaived hit in the 26 groups.
Run: python3 -I tests/governance/test_kit_evidence_qc26b.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_qc26b as Q
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc26b_defect_lines.json'), encoding='utf-8'))
L = FX['lines']
IDS = json.loads(FX['_doc'].split('ids by family: ', 1)[1])
_DOC, UNITS = K.unit_index()


def codes(o):
    e = UNITS[o['unit_id']][1] if o.get('unit_id') in UNITS else None
    return [c for c, _m in Q.line_findings(o, e)]


class NullAsofDatedNote(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in IDS['null']:
            self.assertIn('NULL_ASOF_DATED_NOTE', codes(L[i]), i)

    def test_controls_are_no_hit(self):
        for i in IDS['null_ctrl']:
            self.assertNotIn('NULL_ASOF_DATED_NOTE', codes(L[i]), i)

    def test_a_day_or_a_sentence_that_says_it_is_undated_is_no_hit(self):
        o = copy.deepcopy(L['army-hq:0125'])
        self.assertEqual(codes(o), ['NULL_ASOF_DATED_NOTE'])
        d = copy.deepcopy(o)
        d['as_of'] = '1863-04-29/1863-05-24'
        self.assertEqual(codes(d), [])
        u = copy.deepcopy(o)
        u['note'] = o['note'] + ' The report prints no day for the state, so the line carries no as_of.'
        self.assertEqual(codes(u), [])

    def test_the_date_must_stand_at_the_head_of_the_note(self):
        o = copy.deepcopy(L['army-hq:0125'])
        o['note'] = 'A passage of the report; ' + 'x' * 160 + ' it is dated 24 May 1863.'
        self.assertEqual(codes(o), [])

    def test_a_waiver_excuses_it(self):
        o = copy.deepcopy(L['army-hq:0125'])
        o['waive_rules'] = {'NULL_ASOF_DATED_NOTE': 'the report dates the paper, not the state'}
        errs, _w = RU.resolve(o, Q.line_findings(o))
        self.assertEqual([c for c, _m in errs if c == 'NULL_ASOF_DATED_NOTE'], [])


class TierCommanderAnchored(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in IDS['anchored']:
            self.assertEqual(codes(L[i]), ['TIER_COMMANDER_ANCHORED'], i)

    def test_a_damaged_name_in_the_anchor_is_no_hit(self):
        for i in IDS['anchored_damaged']:
            self.assertNotIn('TIER_COMMANDER_ANCHORED', codes(L[i]), i)

    def test_controls_are_no_hit(self):
        for i in IDS['anchored_ctrl']:
            self.assertEqual(codes(L[i]), [], i)

    def test_documented_is_no_hit(self):
        o = copy.deepcopy(L['cs-heth:0010'])
        o['tier'] = 'documented'
        self.assertEqual(codes(o), [])

    def test_another_note_is_no_hit(self):
        o = copy.deepcopy(L['cs-heth:0010'])
        o['note'] = 'The organization table prints the units and their commanders at the battle; the line is inferred because the quote does not hold the commander.'
        self.assertEqual(codes(o), [])


class AddendaFootnote(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in IDS['addenda']:
            self.assertEqual(codes(L[i]), ['ADDENDA_FOOTNOTE_OWN_REPORT'], i)

    def test_controls_are_no_hit(self):
        for i in IDS['addenda_ctrl']:
            self.assertEqual(codes(L[i]), [], i)

    def test_documented_with_the_report_named_is_a_hit(self):
        o = copy.deepcopy(L['cs-hood:0162'])
        o['tier'] = 'documented'
        self.assertEqual(codes(o), ['ADDENDA_FOOTNOTE_OWN_REPORT'])

    def test_another_footnote_is_not_read(self):
        o = copy.deepcopy(L['cs-rodes:0128'])
        o['note'] = "Footnote of the Addenda return against Lane's brigade total (389 killed and wounded)."
        self.assertEqual(codes(o), [])


class Population(unittest.TestCase):
    def test_no_unwaived_hit_in_the_26_groups(self):
        bad = []
        for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
            if os.path.basename(f).startswith('examples'):
                continue
            with open(f, encoding='utf-8') as fh:
                for ln in fh:
                    if not ln.strip():
                        continue
                    o = json.loads(ln)
                    if o.get('type') != 'evidence':
                        continue
                    e = UNITS[o['unit_id']][1] if o.get('unit_id') in UNITS else None
                    errs, _w = RU.resolve(o, Q.line_findings(o, e))
                    bad += [(o['id'], c) for c, _m in errs if c in Q.CODES]
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main()
