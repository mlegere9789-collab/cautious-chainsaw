"""Tests of the QC-17 mechanical rules of the kit evidence checker (tools/bt/kit_evidence_qc17.py, hooked in kit_evidence_check.py):
QUOTE_NAMES_UNIT_NUM, BASIS_ADDENDA_PAGE, NOTE_RETURN_FIGURE, ROLL_ROW_AS_PRINTED.
The defect fixtures are the lines as the kit held them at the QC-17 snapshot 06a6fd16 (tests/governance/fixtures/qc17_defect_lines.json), so the tests do not depend on the data that the repair changed.
The population tests read the committed evidence files: the four rules have no unwaived hit in the 26 groups.
Run: python3 -I tests/governance/test_kit_evidence_qc17.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc17 as Q

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc17_defect_lines.json'), encoding='utf-8'))


def codes(o):
    return sorted({c for c, _m in Q.line_findings(o)})


class QuoteNamesUnitNum(unittest.TestCase):
    def test_spelled_and_damaged_ordinals(self):
        o = {'type': 'evidence', 'id': 'x:0001', 'unit_id': 'cs-3c-heth-davis-42ms', 'quote': 'Lieutenant-Colonel Moseley and Major Feeney, of the Forty-se^cond Mississippi',
             'note': 'The quoted passage does not name the unit by itself; the unit is read from the surrounding list or report heading, so the line is inferred.'}
        self.assertIn('QUOTE_NAMES_UNIT_NUM', codes(o))
        o['quote'] = 'Lieutenant-Colonel Moseley and Major Feeney, of the regiment'
        self.assertNotIn('QUOTE_NAMES_UNIT_NUM', codes(o))
        o['quote'] = 'Colonel Smith, of the Forty-second Alabama'                      # the number of another state
        self.assertNotIn('QUOTE_NAMES_UNIT_NUM', codes(o))

    def test_digits_and_the_snapshot_line(self):
        self.assertIn('QUOTE_NAMES_UNIT_NUM', codes(L['us-art-corps:0021']) + codes(L['cs-heth:0151']))
        o = copy.deepcopy(L['cs-heth:0151'])
        o['note'] = 'as_of is 1 July 1863.'
        self.assertNotIn('QUOTE_NAMES_UNIT_NUM', codes(o))

    def test_note_without_the_sentence_is_not_flagged(self):
        o = {'type': 'evidence', 'id': 'x:0001', 'unit_id': 'us-1c-3d-stone-150pa', 'quote': 'the One Hundred and Fiftieth Pennsylvania', 'note': 'The day is read from the report.'}
        self.assertEqual(codes(o), [])


class BasisAddendaPage(unittest.TestCase):
    def test_addenda_page_with_return_token(self):
        self.assertIn('BASIS_ADDENDA_PAGE', codes(L['cs-art-2c:0100']))
        o = copy.deepcopy(L['cs-art-2c:0100'])
        o['basis'] = 'corrected_return'
        self.assertNotIn('BASIS_ADDENDA_PAGE', codes(o))
        o = copy.deepcopy(L['cs-art-2c:0100'])
        o['printed_page'] = 331                                                         # Guild's return: casualty_return is right
        self.assertNotIn('BASIS_ADDENDA_PAGE', codes(o))


class NoteReturnFigure(unittest.TestCase):
    def test_other_total_without_conflict(self):
        o = L['us-1c:0280']
        self.assertIn('NOTE_RETURN_FIGURE', codes(o))
        o2 = copy.deepcopy(o)
        o2['conflict'] = {'key': 'us-1c-2d|casualties|loss-of-the-battle', 'alt': 'B'}
        self.assertNotIn('NOTE_RETURN_FIGURE', codes(o2))
        o3 = copy.deepcopy(o)
        o3['distinct_basis'] = 'the report counts 1 to 3 July, the return 1 to 4 July'
        self.assertNotIn('NOTE_RETURN_FIGURE', codes(o3))

    def test_same_figures_and_breakdowns_are_not_flagged(self):
        o = {'type': 'evidence', 'id': 'x:0001', 'field': 'casualties', 'value': {'total': 40, 'note': 'The return gives the same 40.'}, 'note': 'The Addenda gives 16 killed, 144 wounded, 517 captured.'}
        self.assertEqual(codes(o), [])
        o = {'type': 'evidence', 'id': 'x:0001', 'field': 'casualties', 'value': {'total': 40}, 'note': 'The return gives 400 in all.'}
        self.assertEqual(codes(o), [])                                                    # not the same quantity (ten times)


class RollRowAsPrinted(unittest.TestCase):
    def test_ditto_rank_and_heading_rank(self):
        self.assertIn('ROLL_ROW_AS_PRINTED', codes(L['us-1c:0796']))
        self.assertIn('ROLL_ROW_AS_PRINTED', codes(L['us-1c:0849']))
        o = copy.deepcopy(L['us-1c:0796'])
        o['value']['note'] = o['value']['note'].replace('the roll prints John P. Straw as 2d Lt.', 'the rank column prints a ditto; the rank at the battle is read from the remarks')
        self.assertNotIn('ROLL_ROW_AS_PRINTED', codes(o))

    def test_date_of_muster_text(self):
        self.assertIn('ROLL_ROW_AS_PRINTED', codes(L['us-1c:0817']))


class Population(unittest.TestCase):
    def test_no_unwaived_hit_in_the_26_groups(self):
        bad = []
        for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
            if os.path.basename(f) == 'examples.jsonl':
                continue
            for line in open(f, encoding='utf-8'):
                if not line.strip():
                    continue
                o = json.loads(line)
                for c, _m in Q.line_findings(o):
                    if c not in (o.get('waive_rules') or {}):
                        bad.append((o['id'], c))
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main()
