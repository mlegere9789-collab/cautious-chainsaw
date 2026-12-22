"""Tests of the QC-24 mechanical rules, part A, of the kit evidence checker (tools/bt/kit_evidence_qc24a.py and tools/bt/kit_evidence_noteclaims.py, hooked in kit_evidence_check.py):
NOTE_QUOTE_UNPRINTED, NOTE_PAGE_OF_CLAIM, NOTE_DAYHOUR_UNPRINTED, NOTE_NAME_UNPRINTED.
The defect fixtures are the lines as the kit held them at the QC-24 snapshot (tests/governance/fixtures/qc24a_defect_lines.json); the texts the rules read are the held sources under tmp/ (a test that
needs a text that is not held is skipped, not failed).
Run: python3 -I tests/governance/test_kit_evidence_qc24a.py"""
import json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_noteclaims as N
import kit_evidence_qc24a as Q
import kit_evidence_rules as RU

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc24a_defect_lines.json'), encoding='utf-8'))


def run(o, group=None, **fix):
    """the findings of the rules for a line of the fixture (or a changed copy of it), read against the real texts of its group"""
    g = group or o['id'].split(':')[0]
    gi = F['groups'][g]
    lines = {s: {'source_id': s} for s in gi['sources']}
    try:
        src = K.get_source(o['source_id'], gi['declared'])
    except (KeyError, OSError, FileNotFoundError) as e:
        raise unittest.SkipTest('source not held: %s' % e)
    st = o['offset']
    return Q.line_findings(o, src, st, st + len(o['quote']), lines, gi['declared'])


def codes(o, **kw):
    return sorted({c for c, _m in run(o, **kw)})


def edited(i, **changes):
    o = json.loads(json.dumps(F['lines'][i]))
    o.update(changes)
    return o


class QuoteUnprinted(unittest.TestCase):
    def test_the_loyal_gentleman_here(self):
        self.assertIn('NOTE_QUOTE_UNPRINTED', codes(F['lines']['army-hq:0144']))

    def test_the_corrected_note_is_clean(self):
        o = edited('army-hq:0144', note="A newspaper of 26 June 1863 prints a dispatch: the information came from 'a highly intelligent sympathizer just from Western Maryland', whose account was "
                   "'seriously related by the gentleman in question to a loyal gentleman'; 'the relator further says that all the rebel officers have been newly uniformed and equipped'.")
        self.assertEqual(codes(o), [])

    def test_in_the_evening_of_2_july(self):
        self.assertIn('NOTE_QUOTE_UNPRINTED', codes(F['lines']['us-3c-2d:0091']))

    def test_a_phrase_of_another_held_text_of_the_group_is_printed(self):
        self.assertNotIn('NOTE_QUOTE_UNPRINTED', codes(F['lines']['us-2c-1d:0185']))        # Child's roster is a source of the group

    def test_a_phrase_of_the_scan_is_not_read_against_the_text_layer(self):
        o = edited('us-3c-2d:0091', note="The scan prints 'in the evening of 2 July' where the text layer misreads it.")
        self.assertNotIn('NOTE_QUOTE_UNPRINTED', codes(o))

    def test_a_damaged_word_is_read_approximately(self):
        o = edited('army-hq:0144', note="The dispatch says 'the relator further says that all the rebel offlcers have been newly uniformed'.")
        self.assertNotIn('NOTE_QUOTE_UNPRINTED', codes(o))


class PageOfClaim(unittest.TestCase):
    def test_return_row_cited_at_the_page_before(self):
        for i in ('us-2c-2d3d:0451', 'us-2c-2d3d:0453'):
            self.assertIn('NOTE_PAGE_OF_CLAIM', codes(F['lines'][i]), i)

    def test_the_right_page_is_clean(self):
        o = edited('us-2c-2d3d:0453', note=F['lines']['us-2c-2d3d:0453']['note'].replace('(OR27-1-R013 p. 176) has 714 for Willard\'s brigade (OR27-1 p. 177)', '(OR27-1-R013 p. 177) has 714 for Willard\'s brigade'))
        self.assertNotIn('NOTE_PAGE_OF_CLAIM', codes(o))

    def test_the_part_number_of_the_citation_is_not_a_figure(self):
        o = edited('us-2c-2d3d:0453', note="The table of the report (OR27-1, R013 p. 177) has 714 for Willard's brigade.")
        self.assertNotIn('NOTE_PAGE_OF_CLAIM', codes(o))
        o = edited('us-2c-2d3d:0453', note="The table of the report (OR27, 1, R013 p. 177) has 714 for Willard's brigade.")
        self.assertNotIn('NOTE_PAGE_OF_CLAIM', codes(o))


class DayHour(unittest.TestCase):
    def test_the_2d_that_the_report_does_not_print(self):
        self.assertIn('NOTE_DAYHOUR_UNPRINTED', codes(F['lines']['cs-johnson:0163']))

    def test_a_day_the_report_prints_is_clean(self):
        o = edited('cs-johnson:0163', note="The regiment's own report (OR27-2-R493 pp. 527-528) prints the march of Wednesday, July 1, and says that on July 4 the regiment was beyond Gettysburg.")
        self.assertNotIn('NOTE_DAYHOUR_UNPRINTED', codes(o))

    def test_a_day_of_the_notes_own_is_not_attributed_to_the_report(self):
        o = edited('cs-johnson:0163', note="The unit was not engaged on 1 July: the report (OR27-2-R493 p. 527) prints the march of July 1; so no loss of it is dated 2 July.")
        self.assertNotIn('NOTE_DAYHOUR_UNPRINTED', codes(o))

    def test_an_hour_the_report_does_not_print(self):
        o = edited('cs-johnson:0163', note="The regiment's own report (OR27-2-R493 p. 527) says that the regiment was ordered forward at 7 a. m. on the 3d.")
        self.assertIn('NOTE_DAYHOUR_UNPRINTED', codes(o))


class NameUnprinted(unittest.TestCase):
    def test_the_hagerstown_informant(self):
        self.assertIn('NOTE_NAME_UNPRINTED', codes(F['lines']['army-hq:0144']))

    def test_a_name_of_the_passage_is_clean(self):
        o = edited('army-hq:0144', note="A dispatch from a Maryland sympathizer told 'a loyal gentleman' that all the rebel officers had new uniforms.")
        self.assertNotIn('NOTE_NAME_UNPRINTED', codes(o))

    def test_a_negated_name_is_not_a_claim(self):
        o = edited('army-hq:0144', note="The passage names no place for the informant, Hagerstown least of all.")
        self.assertNotIn('NOTE_NAME_UNPRINTED', codes(o))


class Distance(unittest.TestCase):
    def test_a_heading_said_to_stand_before_the_quote_that_stands_after_it(self):
        self.assertIn('NOTE_DISTANCE_OF_CLAIM', codes(F['lines']['us-2c-2d3d:0554']))

    def test_the_heading_after_the_quote_at_its_distance_is_clean(self):
        o = F['lines']['us-2c-2d3d:0554']
        n = o['note'].replace("two pages before", "about 12,600 characters after the quote")
        self.assertNotIn('NOTE_DISTANCE_OF_CLAIM', codes(edited('us-2c-2d3d:0554', note=n)))

    def test_a_window_that_is_said_to_name_only_one_day(self):
        self.assertIn('NOTE_DISTANCE_OF_CLAIM', codes(F['lines']['us-3c-1d:0233']))

    def test_the_window_sentence_without_other_days_is_clean(self):
        o = edited('us-3c-1d:0233', note="The address of the 57th: the 200 characters before the quote name only the fight (the guns, the line).")
        self.assertNotIn('NOTE_DISTANCE_OF_CLAIM', codes(o))


class Contract(unittest.TestCase):
    def test_codes_are_rule_codes_with_an_error_description(self):
        for c in Q.CODES:
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'error')
            self.assertIn(c, K.ERRORS)

    def test_a_gap_line_and_a_line_without_a_source_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:0001', 'note': "'not printed anywhere in the held texts at all'"}), [])
        self.assertEqual(Q.line_findings(dict(F['lines']['army-hq:0144'])), [])

    def test_note_texts_are_the_note_and_the_notes_of_the_value(self):
        o = {'note': 'a', 'value': {'note': 'b', 'detail': 'c', 'items': [{'printed': 'p', 'note': 'd'}], 'statement': 'e'}}
        self.assertEqual(sorted(t for _p, t in N.note_texts(o)), ['a', 'b', 'c', 'd'])

    def test_the_skeleton_sets_aside_case_space_punctuation_hyphenation_and_ocr_letters(self):
        self.assertEqual(N.sk('sympathiz-\ner  Western Maryland.'), N.sk('Sympathizer western maryland'))
        self.assertEqual(N.sk('Lieut. Col. Tayloe'), N.sk('Lieut Col Taylo e'.replace(' e', 'e')))


if __name__ == '__main__':
    unittest.main()
