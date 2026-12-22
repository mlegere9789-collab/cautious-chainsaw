"""Tests of the QC-21 mechanical rules, part A, of the kit evidence checker (tools/bt/kit_evidence_qc21a.py, hooked in kit_evidence_check.py):
NOTE_LETTER_ADDRESSEE, NOTE_LETTER_UNPRINTED, NOTE_UNIT_ONLY_HEADING, NOTE_NEAREST_LABEL_OWN, NOTE_RETURN_COLUMNS, NOTE_SCOPE_ARMY_WIDE, PRINTED_SUM_NOT_SAID, TOTAL_ROW_OTHER_BRIGADE,
SHOES_ITEM_NOT_FOOTWEAR, VALUE_NOTE_TRUNCATED, SHARE_BELOW_PRINTED_WORD, STATEMENT_QUANTIFIER, NOTE_FIRST_NAMED_AFTER.
The defect fixtures are the lines as the kit held them at the QC-21 snapshot e6afc733 (tests/governance/fixtures/qc21a_defect_lines.json).
The population test reads the committed evidence files: the thirteen rules have no unwaived hit in the 26 groups (the letter rules and NOTE_FIRST_NAMED_AFTER are read with the source text where the volume is held under tmp/).
Run: python3 -I tests/governance/test_kit_evidence_qc21a.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc21a as Q
import kit_evidence_rules as RU

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc21a_defect_lines.json'), encoding='utf-8'))


def codes(o, raw=None, start=None, end=None):
    return sorted({c for c, _m in Q.line_findings(o, raw, start, end)})


def letter_raw(heading, quote):
    raw = 'Pennsylvania at Gettysburg. ' + heading + ' SIR: As requested in your letter, I have the honor to furnish the following information. Mustered in, 1861. Strength at Gettysburg. ' + quote + ' Losses at Gettysburg.'
    return raw, raw.index(quote)


class SnapshotLines(unittest.TestCase):
    def test_return_columns_and_scope_sentences(self):
        self.assertIn('NOTE_RETURN_COLUMNS', codes(L['cs-anderson:0137']))
        self.assertIn('NOTE_SCOPE_ARMY_WIDE', codes(L['cs-early:0137']))

    def test_nearest_label_that_is_the_rows_own(self):
        for i in ('cs-cav:0113', 'cs-johnson:0063'):
            self.assertIn('NOTE_NEAREST_LABEL_OWN', codes(L[i]), i)

    def test_total_row_quoted_by_the_next_heading(self):
        self.assertIn('TOTAL_ROW_OTHER_BRIGADE', codes(L['cs-mclaws:0067']))

    def test_printed_sum_not_said(self):
        for i in ('cs-johnson:0241', 'cs-hood:0094', 'cs-art-1c:0073', 'cs-rodes:0109'):
            self.assertIn('PRINTED_SUM_NOT_SAID', codes(L[i]), i)

    def test_value_rules(self):
        self.assertIn('SHOES_ITEM_NOT_FOOTWEAR', codes(L['cs-anderson:0197']))
        for i in ('us-1c:0210', 'us-1c:0180'):
            self.assertIn('VALUE_NOTE_TRUNCATED', codes(L[i]), i)
        self.assertIn('SHARE_BELOW_PRINTED_WORD', codes(L['army-hq:0089']))
        self.assertIn('STATEMENT_QUANTIFIER', codes(L['cs-hood:0173']))

    def test_unit_named_by_an_anchor_while_the_note_says_heading_only(self):
        for i in ('us-3c-1d:0182', 'us-2c-2d3d:0203', 'cs-pickett:0045'):
            self.assertIn('NOTE_UNIT_ONLY_HEADING', codes(L[i]), i)

    def test_the_thirteen_rules_are_registered(self):
        for c in Q.CODES:
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'error')
        self.assertEqual(len(Q.CODES), 13)


class Letters(unittest.TestCase):
    base = {'type': 'evidence', 'id': 'us-5c:0001', 'field': 'strength', 'tier': 'documented', 'source_id': 'PA-GB-1914-v2', 'quote': 'Present for duty June 30, 28 officers and 392 men.', 'value': {}}

    def test_addressee_other_than_the_board(self):
        raw, s = letter_raw('WASHINGTON, June 21, 1888. Major SAMUEL HARPER, Pittsburgh, Pa.:', self.base['quote'])
        o = dict(self.base, note="Letter of the Adjutant General's Office to the Pennsylvania Board of Commissioners (1888-89).")
        self.assertIn('NOTE_LETTER_ADDRESSEE', codes(o, raw, s, s + 40))

    def test_secretary_of_the_board_is_the_board(self):
        raw, s = letter_raw("WASHINGTON, November 8, 1889. Colonel JOHN P. NICHOLSON, Secretary Penn'a Board of Commissioners:", self.base['quote'])
        o = dict(self.base, note="Letter of the Adjutant General's Office to Colonel John P. Nicholson, Secretary of the Pennsylvania Board of Commissioners.")
        self.assertNotIn('NOTE_LETTER_ADDRESSEE', codes(o, raw, s, s + 40))

    def test_wrong_month_of_the_letter(self):
        raw, s = letter_raw('WASHINGTON, September 1, 1888. Major SAMUEL HARPER, Pittsburgh, Pa.:', self.base['quote'])
        o = dict(self.base, note='Letter of August 1888: "The number carried into action is not of record."')
        self.assertIn('NOTE_LETTER_ADDRESSEE', codes(o, raw, s, s + 40))

    def test_day_before_the_march_and_last_return(self):
        raw, s = letter_raw('WASHINGTON, June 21, 1888. Major SAMUEL HARPER, Pittsburgh, Pa.:', self.base['quote'])
        for note in ('the figure is the return of 30 June 1863, the day before the march.', 'The return of 30 June 1863 is the last before the battle.'):
            self.assertIn('NOTE_LETTER_UNPRINTED', codes(dict(self.base, note=note), raw, s, s + 40), note)

    def test_quoted_not_of_record_that_the_letter_does_not_print(self):
        raw, s = letter_raw('WASHINGTON, June 21, 1888. Major SAMUEL HARPER, Pittsburgh, Pa.:', self.base['quote'])
        o = dict(self.base, note='It states the number carried into action as "not of record".')
        self.assertIn('NOTE_LETTER_UNPRINTED', codes(o, raw, s, s + 40))
        raw2, s2 = letter_raw('WASHINGTON, June 21, 1888. Major SAMUEL HARPER, Pittsburgh, Pa.:', self.base['quote'] + ' Number carried into action not of record.')
        self.assertNotIn('NOTE_LETTER_UNPRINTED', codes(o, raw2, s2, s2 + 40))

    def test_other_sources_are_not_read(self):
        raw, s = letter_raw('WASHINGTON, June 21, 1888. Major SAMUEL HARPER, Pittsburgh, Pa.:', self.base['quote'])
        o = dict(self.base, source_id='OR27-1', note='the return of 30 June 1863, the day before the march.')
        self.assertEqual([], codes(o, raw, s, s + 40))


class Rows(unittest.TestCase):
    row = {'type': 'evidence', 'id': 'cs-johnson:0001', 'unit_id': 'cs-2c-johnson-nicholls-2la', 'field': 'strength', 'tier': 'inferred', 'quote': 'Field return of troops.',
           'value': {'men': 'aggregate', 'row': [21, 165, 187], 'row_columns': ['present_officers', 'present_men', 'aggregate_present'], 'low': 187, 'high': 187}, 'note': 'Field return.'}

    def test_three_column_return_whose_aggregate_differs(self):
        self.assertIn('PRINTED_SUM_NOT_SAID', codes(self.row))
        said = dict(self.row, note='The printed aggregate, 187, differs from the sum of the two present-for-duty columns, 21 + 165 = 186.')
        self.assertNotIn('PRINTED_SUM_NOT_SAID', codes(said))

    def test_a_row_that_adds_is_not_a_hit(self):
        o = dict(self.row, value=dict(self.row['value'], row=[21, 165, 186], low=186, high=186))
        self.assertNotIn('PRINTED_SUM_NOT_SAID', codes(o))

    def test_waived_arithmetic_reason_must_reach_the_note(self):
        o = {'type': 'evidence', 'id': 'cs-hood:0001', 'field': 'casualties', 'tier': 'documented', 'quote': 'x', 'note': 'The Addenda compilation.',
             'waive_rules': {'ROW_ARITHMETIC': 'the printed brigade total (74 killed) is the figure supplied by the brigade, not the sum of the regiment rows (76 killed)'}, 'value': {}}
        self.assertIn('PRINTED_SUM_NOT_SAID', codes(o))
        o2 = dict(o, note='The Addenda compilation. Where the print does not add: the printed brigade total (74 killed) is the figure supplied by the brigade, not the sum of the regiment rows (76 killed).')
        self.assertNotIn('PRINTED_SUM_NOT_SAID', codes(o2))

    def test_return_columns_sentence_only_on_the_boilerplate(self):
        o = dict(self.row, note='This row is of the field return for 20 July (p. 291), which prints the columns present for duty (officers, men), aggregate present; it has no effective-total column.')
        self.assertNotIn('NOTE_RETURN_COLUMNS', codes(o))

    def test_scope_sentence_only_on_the_shoes(self):
        arms = {'type': 'evidence', 'id': 'cs-early:0001', 'field': 'arms', 'kit_field': 'weapon', 'tier': 'inferred', 'quote': 'x', 'note': 'Army-wide statement of Early about the whole army at the start of the campaign.', 'value': {}}
        self.assertNotIn('NOTE_SCOPE_ARMY_WIDE', codes(arms))
        self.assertIn('NOTE_SCOPE_ARMY_WIDE', codes(dict(arms, field='dress', kit_field='shoes')))

    def test_own_label_and_heading(self):
        o = {'type': 'evidence', 'id': 'cs-cav:0001', 'field': 'casualties', 'quote_mode': 'image_row', 'tier': 'documented', 'quote': '9th Virginia', 'value': {'label_read': '9th Virginia'},
             'note': 'The OCR of this page lacks most row labels; the quote is the nearest printed label (the heading of the brigade) and the row was read from the scan.'}
        self.assertIn('NOTE_NEAREST_LABEL_OWN', codes(o))
        self.assertNotIn('NOTE_NEAREST_LABEL_OWN', codes(dict(o, quote="Hampton's Brigade.", value={'label_read': '1st North Carolina'})))
        self.assertNotIn('NOTE_NEAREST_LABEL_OWN', codes(dict(o, note="The quote is this row's own printed label, as the text layer reads it.")))

    def test_total_row_with_its_anchor_is_not_a_hit(self):
        o = {'type': 'evidence', 'id': 'cs-mclaws:0001', 'field': 'casualties', 'quote_mode': 'image_row', 'tier': 'documented', 'quote': 'Total. Semmes^ Brigade.', 'value': {'label_read': 'Total (Kershaw)'}, 'note': 'x'}
        self.assertIn('TOTAL_ROW_OTHER_BRIGADE', codes(o))
        self.assertNotIn('TOTAL_ROW_OTHER_BRIGADE', codes(dict(o, anchor=[{'text': "Kershaw's Brigade.", 'offset': 1}])))
        self.assertNotIn('TOTAL_ROW_OTHER_BRIGADE', codes(dict(o, quote='Total. Kershaw^s Brigade.')))


class Values(unittest.TestCase):
    base = {'type': 'evidence', 'id': 't:0001', 'field': 'dress', 'kit_field': 'shoes', 'tier': 'inferred', 'quote': 'ragged and barefooted'}

    def test_ragged_is_not_footwear(self):
        self.assertIn('SHOES_ITEM_NOT_FOOTWEAR', codes(dict(self.base, value={'items': [{'printed': 'barefooted'}, {'printed': 'ragged'}]})))
        self.assertNotIn('SHOES_ITEM_NOT_FOOTWEAR', codes(dict(self.base, value={'items': [{'printed': 'barefooted'}, {'printed': 'white leggings'}, {'printed': 'bare feet'}]})))

    def test_note_cut_at_the_cap(self):
        cut = 'x' * 296 + ' the'
        self.assertEqual(300, len(cut))
        self.assertIn('VALUE_NOTE_TRUNCATED', codes(dict(self.base, field='casualties', kit_field=None, value={'note': cut})))
        self.assertNotIn('VALUE_NOTE_TRUNCATED', codes(dict(self.base, field='casualties', kit_field=None, value={'note': cut[:-1] + '.'})))

    def test_predominate_is_a_majority_word(self):
        o = dict(self.base, kit_field='headgear', value={'items': [{'printed': 'felt hats', 'share': 'some', 'note': 'felt hats predominate in the division'}]})
        self.assertIn('SHARE_BELOW_PRINTED_WORD', codes(o))
        self.assertNotIn('SHARE_BELOW_PRINTED_WORD', codes(dict(o, value={'items': [{'printed': 'felt hats', 'share': 'most', 'note': 'felt hats predominate'}]})))
        self.assertNotIn('SHARE_BELOW_PRINTED_WORD', codes(dict(o, value={'items': [{'printed': 'carbines', 'share': 'minority', 'note': 'partly armed by the counties'}]}, quote='most of them were sporting guns')))

    def test_many_for_a_few(self):
        o = dict(self.base, kit_field='flag_or_instrument', quote='retaining them there with a few men', value={'statement': 'many men stayed with the colors', 'items': []})
        self.assertIn('STATEMENT_QUANTIFIER', codes(o))
        self.assertNotIn('STATEMENT_QUANTIFIER', codes(dict(o, value={'statement': 'the colors were left with a few men', 'items': []})))

    def test_day_first_named_after_the_quote(self):
        raw = 'On the 2d the lieutenant visited the field. ' + 'x' * 1500 + ' Captain Mass was wounded. The night of July 1 was anxious.'
        s = raw.index('Captain Mass')
        o = dict(self.base, field='officer', kit_field=None, quote='Captain Mass was wounded', note='the narrative; the 2d is first named after the quote.', value={'name': 'Mass'})
        self.assertIn('NOTE_FIRST_NAMED_AFTER', codes(o, raw, s, s + 20))
        self.assertNotIn('NOTE_FIRST_NAMED_AFTER', codes(o, 'Captain Mass was wounded. On the 2d the army moved.', 0, 20))


class Unit(unittest.TestCase):
    def test_a_sentence_that_names_the_unit_in_an_anchor_beside_the_quote(self):
        o = dict(L['us-3c-1d:0182'])
        self.assertIn('NOTE_UNIT_ONLY_HEADING', codes(o))
        far = dict(o, anchor=[dict(o['anchor'][0], offset=o['offset'] - 5000)])
        self.assertNotIn('NOTE_UNIT_ONLY_HEADING', codes(far))
        said = dict(o, note=o['note'].replace('no single passage holds both the man and the unit', 'two passages carry them'))
        self.assertNotIn('NOTE_UNIT_ONLY_HEADING', codes(dict(said, note="The unit is named by an anchor ('The One hundred and Twenty-fourth New York'), the man by the quote.")))


class Population(unittest.TestCase):
    def test_no_unwaived_hit_in_the_26_groups(self):
        import kit_evidence_lib as K
        bad = []
        for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
            g = os.path.basename(f)[:-6]
            if g == 'examples':
                continue
            lines = [json.loads(l) for l in open(f, encoding='utf-8') if l.strip()]
            declared = {o['id']: o for o in lines if o.get('type') == 'source'}
            for o in lines:
                if o.get('type') != 'evidence':
                    continue
                raw = start = None
                if (o.get('source_id') or '').startswith('PA-GB-1914') or any(isinstance(t, str) and 'first named after' in t for _p, t in Q.texts(o)):
                    try:
                        src = K.get_source(o['source_id'], declared)
                        raw, start = src.raw, o.get('offset')
                    except Exception:
                        raw = start = None
                waived = set((o.get('waive_rules') or {}))
                for c, m in Q.line_findings(o, raw, start, None):
                    if c not in waived:
                        bad.append('%s %s %s' % (o['id'], c, m[:90]))
        self.assertEqual([], bad)


if __name__ == '__main__':
    unittest.main()
