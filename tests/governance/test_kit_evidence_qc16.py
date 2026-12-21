"""Tests of the QC-16 mechanical rules of the kit evidence checker (tools/bt/kit_evidence_qc16.py, hooked in kit_evidence_check.py):
PROCESS_PRODUCT, DAY_SUPPORT_FOREIGN, DAY_ANCHOR_FAR, PRINTED_NAMES, TIER_UNIT_NAME.
The defect fixtures are the lines as the kit held them at the QC-16 snapshot (tests/governance/fixtures/qc16_defect_lines.json), so the tests do not depend on the data that the repair changed.
The population tests read the committed evidence files: the five error rules have no unwaived hit in the 26 groups.
Run: python3 -I tests/governance/test_kit_evidence_qc16.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc16 as Q

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc16_defect_lines.json'), encoding='utf-8'))


def codes(o):
    return sorted({c for c, _m in Q.line_findings(o)})


class ProcessProduct(unittest.TestCase):
    def test_battle_theatre_phrase_is_flagged_in_note_and_waiver(self):
        self.assertIn('PROCESS_PRODUCT', codes(L['us-2c-2d3d:0469']))
        o = copy.deepcopy(L['us-2c-2d3d:0469'])
        o['note'] = 'Ward prints no day for the campaign.'
        self.assertIn('PROCESS_PRODUCT', codes(o))            # the waiver reason still carries it
        o['waive_rules'] = {'ASOF_ENDPOINT': 'The span is not printed by the book; the line is inferred.'}
        self.assertNotIn('PROCESS_PRODUCT', codes(o))

    def test_general_wording_class(self):
        for t in ('the window the Battle Theatre models', 'as the theatre shows it', 'for the animation of the march', 'the viewer draws it'):
            o = {'type': 'evidence', 'id': 'x:0001', 'note': t, 'value': {}}
            self.assertIn('PROCESS_PRODUCT', codes(o), t)
        o = {'type': 'evidence', 'id': 'x:0001', 'note': 'the theatre of war in Virginia', 'value': {}}
        self.assertNotIn('PROCESS_PRODUCT', codes(o))


class PrintedNamesOrdinals(unittest.TestCase):
    def line(self, quote, printed, anchors=()):
        return {'type': 'evidence', 'id': 'x:0001', 'tier': 'inferred', 'basis': 'regimental_history', 'quote': quote, 'anchor': [{'text': a, 'offset': 1} for a in anchors],
                'value': {'items': [{'printed': printed, 'item_id': None}]}}

    def test_spelled_ordinal_prints_its_number(self):
        o = self.line('came upon the colors of the One hundred and thirty-fourth New York lying on the ground', 'the colors of the 134th New York')
        self.assertNotIn('PRINTED_NAMES', codes(o))
        o = self.line('came upon the colors of the One hundred and thirty-fourth New York lying on the ground', 'the colors of the 154th New York')
        self.assertIn('PRINTED_NAMES', codes(o))

    def test_anchor_carries_the_name_and_the_rule_is_an_error(self):
        o = self.line('the flag was only saved by an officer', 'the flag saved by Captain Norris')
        self.assertIn('PRINTED_NAMES', codes(o))
        o['anchor'] = [{'text': 'Captain Norris of the Seventh Tennessee', 'offset': 1}]
        self.assertNotIn('PRINTED_NAMES', codes(o))
        import kit_evidence_rules as RU
        self.assertEqual(RU.level('PRINTED_NAMES'), 'error')


class DayRules(unittest.TestCase):
    def test_other_month_day_token_is_no_support(self):
        self.assertIn('DAY_SUPPORT_FOREIGN', codes(L['us-3c-1d:0286']))        # 'On the 4th of November' stood for 4 July
        self.assertIn('DAY_SUPPORT_FOREIGN', codes(L['us-1c:0439']))           # 'on the 3d of May' stood for 3 July

    def test_ocr_year_is_not_a_foreign_year(self):
        o = {'type': 'evidence', 'tier': 'documented', 'as_of': '1863-07-01', 'quote': 'went into action July 1, 1803, near the town', 'anchor': [], 'basis': 'report_text'}
        self.assertNotIn('DAY_SUPPORT_FOREIGN', codes(o))
        o['quote'] = 'went into action July 1, 1865, near the town'
        self.assertIn('DAY_SUPPORT_FOREIGN', codes(o))

    def test_far_anchor_in_a_plain_volume(self):
        for i in ('cs-cav:0192', 'us-1c:0465', 'us-3c-2d:0188', 'us-2c-2d3d:0379'):
            self.assertIn('DAY_ANCHOR_FAR', codes(L[i]), i)
        self.assertNotIn('DAY_ANCHOR_FAR', codes(L['us-3c-1d:0286']))          # a state volume: the report bounds it

    def test_inferred_lines_are_not_read(self):
        o = copy.deepcopy(L['cs-cav:0192']); o['tier'] = 'inferred'
        self.assertEqual([c for c in codes(o) if c.startswith('DAY_')], [])


class PrintedNames(unittest.TestCase):
    def test_words_that_the_quote_does_not_carry(self):
        self.assertIn('PRINTED_NAMES', codes(L['army-hq:0044']))               # 'like a short Springfield rifle, made to sling'
        self.assertIn('PRINTED_NAMES', codes(L['army-hq:0140']))               # 'with four compartments'

    def test_ocr_damage_within_two_letters_is_the_word(self):
        o = {'type': 'evidence', 'tier': 'inferred', 'quote': 'of EngHsh make took their place', 'anchor': [], 'value': {'weapons': [{'printed': 'a weapon of English make'}]}}
        self.assertNotIn('PRINTED_NAMES', codes(o))


class TierUnitName(unittest.TestCase):
    def test_unit_not_in_plan_named_by_nothing(self):
        for i in ('us-1c:0377', 'army-hq:0022', 'cs-art-3c:0059', 'us-2c-1d:0118'):
            self.assertIn('TIER_UNIT_NAME', codes(L[i]), i)

    def test_commander_in_brackets_names_the_unit(self):
        o = {'type': 'evidence', 'tier': 'documented', 'unit_id': None, 'unit_name': 'Company C (Wingfield), Sumter Battalion', 'quote': 'Captain [John T.] Wingfield, consisting of two 20-pounder Parrotts', 'anchor': []}
        self.assertNotIn('TIER_UNIT_NAME', codes(o))

    def test_inferred_lines_are_not_read(self):
        o = copy.deepcopy(L['us-1c:0377']); o['tier'] = 'inferred'
        self.assertNotIn('TIER_UNIT_NAME', codes(o))


class Population(unittest.TestCase):
    def test_error_rules_have_no_unwaived_hit(self):
        bad = []
        for p in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
            if p.endswith('examples.jsonl'):
                continue
            for ln in open(p, encoding='utf-8').read().split('\n'):
                if not ln.strip():
                    continue
                o = json.loads(ln)
                w = o.get('waive_rules') or {}
                for c, _m in Q.line_findings(o):
                    if c not in w:
                        bad.append((o.get('id'), c))
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main()
