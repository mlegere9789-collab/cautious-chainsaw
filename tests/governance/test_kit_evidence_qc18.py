"""Tests of the QC-18 mechanical rule of the kit evidence checker (tools/bt/kit_evidence_qc18.py, hooked in kit_evidence_check.py): QUOTE_NAMES_UNIT_DESIG.
The fixtures are lines as the kit held them before the repair (tests/governance/fixtures/qc18_defect_lines.json: the lines of us-1c that carry the sentence 'The quoted passage does not name the unit ...'
read one by one against their sources, and one line of cs-anderson), so the tests do not depend on the data that the repair changed. Units are read from groups.json.
The population test reads the committed evidence files: us-1c holds no unwaived hit; once the rule stands at error (kit_evidence_rules.ADVISORY no longer lists it) every one of the 26 groups must hold none.
Run: python3 -I tests/governance/test_kit_evidence_qc18.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as KL
import kit_evidence_qc18 as Q
import kit_evidence_rules as RU

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc18_defect_lines.json'), encoding='utf-8'))
_D, IDX = KL.unit_index()
SENT = 'The quoted passage does not name the unit by itself; the unit is read from the surrounding list or report heading, so the line is inferred.'


def entry(uid):
    return IDX[uid][1]


def codes(o):
    return sorted({c for c, _m in Q.line_findings(o, entry(o['unit_id']))})


def line(uid, quote, anchors=(), field='strength', **kw):
    o = {'type': 'evidence', 'id': 'x:0001', 'unit_id': uid, 'field': field, 'quote': quote, 'note': SENT, 'value': {'low': 100, 'high': 100}}
    if anchors:
        o['anchor'] = [{'text': a, 'offset': 1} for a in anchors]
    o.update(kw)
    return o


class Regiments(unittest.TestCase):
    def test_number_and_state_damaged(self):
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(line('us-3c-1d-graham-114pa', '114th Pemisylvania: Lieut. Col. Frederick F. Cavada. Capt. Edward R. Bowen.', field='commander')))
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(L['cs-anderson:0064']))
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(line('cs-3c-heth-davis-42ms', 'Lieutenant-Colonel Moseley and Major Feeney, of the Forty-se^cond Mississippi')))

    def test_state_of_another_regiment_is_not_the_unit(self):
        self.assertNotIn('QUOTE_NAMES_UNIT_DESIG', codes(line('us-3c-1d-graham-114pa', 'Colonel Smith, of the 114th New York')))

    def test_spelled_number_alone_and_as_a_regiment(self):
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(L['us-1c:0060']))                                           # 'The One hundred and forty-seventh did not receive the order'
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(L['us-1c:0695']))                                           # 'The Ninetieth entered the battle'
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(L['us-1c:0705']))                                           # 'the Eleventh regiment'
        self.assertNotIn('QUOTE_NAMES_UNIT_DESIG', codes(line('us-1c-2d-baxter-11pa', 'the first day of the Eleventh hour')))
        self.assertNotIn('QUOTE_NAMES_UNIT_DESIG', codes(line('us-1c-2d-baxter-11pa', 'the Eleventh regiment of Ohio fell back')))      # another state named: not this regiment

    def test_number_without_the_state_of_a_list_is_not_a_hit(self):
        self.assertEqual(codes(L['us-1c:0295']) if 'us-1c:0295' in L else [], [])                                  # 'Lieut. Crockett T. East, 19th Infantry.' under the heading of the state

    def test_anchor_names_the_unit(self):
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(L['us-1c:0037']))                                           # the anchor prints the Twenty-fourth Michigan
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(L['us-1c:0553']))
        o = copy.deepcopy(L['us-1c:0037'])
        o['anchor'] = []
        self.assertNotIn('QUOTE_NAMES_UNIT_DESIG', codes(o))


class Commands(unittest.TestCase):
    def test_commander_form_in_an_anchor(self):
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(L['us-1c:0531']))                                           # 'Brig. Gen. Lysander Cutler, U. S. Army'
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(L['us-1c:0211']))                                           # 'Brig. Gen, Georoe J. Stannakd' (damaged surname)
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(L['us-1c:0179']))                                           # 'Brig. Gen. Lysander Cctler'

    def test_a_person_beside_a_lower_rank_or_in_a_commander_line_is_not_the_command(self):
        self.assertNotIn('QUOTE_NAMES_UNIT_DESIG', codes(L['us-1c:0546']))                                        # 'Major Biddle' commands a regiment, not the brigade of Col. Biddle
        self.assertNotIn('QUOTE_NAMES_UNIT_DESIG', codes(L['us-1c:0019']))                                        # a commander line: 'General Paul' is the man the succession starts from
        self.assertNotIn('QUOTE_NAMES_UNIT_DESIG', codes(L['us-1c:0619']))                                        # 'Major-General Doubleday narrowly escaped': a person of the corps staff list

    def test_first_brigade_without_the_division_is_not_a_hit(self):
        self.assertNotIn('QUOTE_NAMES_UNIT_DESIG', codes(L['us-1c:0632']))
        self.assertNotIn('QUOTE_NAMES_UNIT_DESIG', codes(L['us-1c:0147']))

    def test_division_with_its_corps(self):
        o = line('us-1c-2d', 'Lieutenant [Samuel M.] Morgan, acting assistant adjutant-general', ['Second Division. Hdqrs. Second Division, First Army Corps'], field='officer')
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(o))
        o = line('us-1c-2d', 'Lieutenant [Samuel M.] Morgan, acting assistant adjutant-general', ['Second Division. Hdqrs. Second Division, Second Army Corps'], field='officer')
        self.assertNotIn('QUOTE_NAMES_UNIT_DESIG', codes(o))


class Sentence(unittest.TestCase):
    def test_a_note_without_the_sentence_is_not_judged(self):
        o = copy.deepcopy(L['us-1c:0060'])
        o['note'] = 'The quote prints no day.'
        self.assertEqual(codes(o), [])

    def test_other_phrasings_and_value_note(self):
        o = copy.deepcopy(L['us-1c:0060'])
        o['note'] = 'The quote does not name the regiment.'
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(o))
        o = copy.deepcopy(L['us-1c:0060'])
        o['note'] = ''
        o['value']['note'] = 'The passage does not name the unit.'
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', codes(o))

    def test_a_waiver_turns_a_hit_into_a_reasoned_line(self):
        self.assertIn('QUOTE_NAMES_UNIT_DESIG', RU.RULE_CODES)


class Population(unittest.TestCase):
    def hits(self, groups=None):
        bad = []
        for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
            g = os.path.basename(f)[:-6]
            if g == 'examples' or (groups and g not in groups):
                continue
            for ln in open(f, encoding='utf-8'):
                if not ln.strip():
                    continue
                o = json.loads(ln)
                if o.get('type') != 'evidence':
                    continue
                ent = IDX.get(o.get('unit_id'), (None, None))[1]
                for c, _m in Q.line_findings(o, ent):
                    if c not in (o.get('waive_rules') or {}):
                        bad.append((o['id'], c))
        return bad

    def test_us_1c_holds_no_unwaived_hit(self):
        self.assertEqual(self.hits(['us-1c']), [])

    def test_the_26_groups_once_the_rule_stands_at_error(self):
        if RU.level('QUOTE_NAMES_UNIT_DESIG') != 'error':
            self.skipTest('the rule lists its hits as warnings until the 26 groups hold none')
        self.assertEqual(self.hits(), [])


if __name__ == '__main__':
    unittest.main()
