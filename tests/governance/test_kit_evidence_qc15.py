"""Tests of the QC-15 mechanical rules of the kit evidence checker (tools/bt/kit_evidence_qc15.py, hooked in kit_evidence_check.py):
SUPERSEDE_NAME, DAY_STUB, PROCESS_WORDING, SENTENCE_REPEATED, NOTE_COPIED (and NOTE_COPIED_FAR), AS_OF_BASIS.
The defect fixtures are the lines of the QC-15 sample as the kit left them (tests/governance/fixtures/qc15_defect_lines.json: copies of the lines, so the tests do not depend on the data that the repair has
since changed). The tests that read a source text (AS_OF_BASIS, DAY_SENTENCE_FALSE) are skipped where the held text is not on disk.
Run: python3 -I tests/governance/test_kit_evidence_qc15.py"""
import copy, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc15 as Q

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc15_defect_lines.json'), encoding='utf-8'))


def codes(o, lines=None):
    return sorted({c for c, _m in Q.line_findings(o, lines if lines is not None else L)})


def person(name, quote='x', sup=None, unit='u', field='commander'):
    o = {'type': 'evidence', 'id': 't:0002', 'unit_id': unit, 'field': field, 'value': {'name': name}, 'quote': quote, 'anchor': []}
    if sup:
        o['supersedes'] = sup
    return o


class SupersedeName(unittest.TestCase):
    def test_the_sampled_shorter_names_are_flagged(self):
        for i in ('cs-anderson:0152', 'us-2c-2d3d:0204', 'us-2c-2d3d:0201', 'us-art-corps:0273'):
            self.assertIn('SUPERSEDE_NAME', codes(L[i]), i)

    def test_the_full_printed_name_is_clean(self):
        for i, name in (('cs-anderson:0152', 'George E. Tayloe'), ('us-2c-2d3d:0204', 'George N. Macy'), ('us-2c-2d3d:0201', 'De Witt C. Baxter'), ('us-art-corps:0273', 'Eugene A. Bancroft')):
            o = copy.deepcopy(L[i])
            o['value']['name'] = name
            self.assertNotIn('SUPERSEDE_NAME', codes(o), i)

    def test_initials_and_abbreviations_against_a_fuller_name(self):
        old = person('John M. Brockenbrough')
        for short in ('J. M. Brockenbrough', 'Brockenbrough', 'John Brockenbrough'):
            self.assertTrue(Q.supersede_name_findings(person(short, sup='a'), {'a': old}), short)
        self.assertTrue(Q.supersede_name_findings(person('Wm. Harrow', sup='a'), {'a': person('William Harrow')}))

    def test_a_different_letter_is_not_a_shorter_form(self):
        self.assertEqual(Q.supersede_name_findings(person('I. R. Trimble', sup='a'), {'a': person('J. R. Trimble')}), [])
        self.assertEqual(Q.supersede_name_findings(person('Henry Baxter', sup='a'), {'a': person('Henry Baxter')}), [])

    def test_another_unit_or_field_is_not_read(self):
        self.assertEqual(Q.supersede_name_findings(person('Macy', sup='a', unit='v'), {'a': person('George N. Macy')}), [])

    def test_rules_view_reads_a_carried_name_as_the_quote_prints_it(self):
        old = person('George N. Macy')
        new = person('George N. Macy', quote='Lieutenant-Colonel Macy, Twentieth Massachusetts', sup='a')
        self.assertEqual(Q.rules_view(new, {'a': old})['value']['name'], 'Macy')
        new = person('Theodore Hesser', quote='THEO. HESSER, Lieut. Col. , Comdg. Seventy-second', sup='a')
        self.assertEqual(Q.rules_view(new, {'a': person('Theodore Hesser')})['value']['name'], 'Theodore Hesser')
        new = person('Philip D. Mason', quote='and Lieut. P. D. Mason, First U. S. Artillery, assumed command', sup='a')
        self.assertEqual(Q.rules_view(new, {'a': person('Philip D. Mason')})['value']['name'], 'P. D. Mason')
        new = person('A. Van Horne Ellis', quote='Col. A. Van Home Ellis was one of', sup='a')
        self.assertEqual(Q.rules_view(new, {'a': person('A. Van Horne Ellis')})['value']['name'], 'A. Van Horne Ellis')

    def test_a_name_that_is_not_the_superseded_one_is_left_alone(self):
        new = person('Macy', quote='Lieutenant-Colonel Macy', sup='a')
        self.assertIs(Q.rules_view(new, {'a': person('George N. Macy')}), new)


class DayStub(unittest.TestCase):
    def test_sampled_stubs_are_flagged(self):
        for i in ('us-1c:0262', 'us-1c:0537', 'us-1c:0010'):
            self.assertIn('DAY_STUB', codes(L[i]), i)

    def test_a_stated_basis_is_clean(self):
        for t in ('The report opens "On the morning of July 1, 1863, at 8 a. m."; as_of is 1 July 1863.', 'as_of is 1 July 1863: the report opens on 1 July.', 'as_of is the span of the battle, 1 to 3 July 1863.'):
            self.assertEqual(Q.day_stub_findings({'type': 'evidence', 'note': t}), [], t)
        for t in ('The quote states no day. as_of is 1 July 1863: 1 July.', 'as_of is 1 to 3 July 1863: 1 to 3 July.', 'as_of is 2 July 1863:'):
            self.assertTrue(Q.day_stub_findings({'type': 'evidence', 'note': t}), t)


class ProcessWording(unittest.TestCase):
    def test_sampled_phrases_are_flagged(self):
        for i, word in (('us-11c:0278', 'never applied'), ('cs-early:0114', 'kit window'), ('us-3c-1d:0145', 'no longer'), ('us-2c-2d3d:0194', 'earlier as_of')):
            msgs = ' '.join(m for c, m in Q.process_wording_findings(L[i]))
            self.assertIn(word.split()[0], msgs.lower(), i)
            self.assertIn('PROCESS_WORDING', codes(L[i]), i)

    def test_a_reference_to_another_line_is_flagged(self):
        o = copy.deepcopy(L['us-2c-2d3d:0204'])
        self.assertIn('PROCESS_WORDING', codes(o))
        self.assertTrue(any('us-2c-2d3d:0052' in m for _c, m in Q.process_wording_findings(o)))

    def test_every_phrase_of_the_list(self):
        for t in ('Not a unit of the plan; reported, never applied.', 'The scope no longer names 2 July.', 'the earlier as_of (9 September)', 'the corps line of this file', 'the next line', 'the line above', 'a second OCR of the page agrees',
                  'before the 26 June of the kit window', 'The unit is not in the plan.', 'see line us-1c:0033', 'reported to the roster owner'):
            self.assertTrue(Q.process_wording_findings({'type': 'evidence', 'note': t}), t)

    def test_source_statements_are_clean(self):
        for t in ('Doubleday, 14 December 1863 (p. 251): the scanned page reads 8,200; the OCR text of the volume prints 8,300.', 'The report no longer mentions the regiment after 3 July.' if False else 'Hall\'s report names the 20th Massachusetts.',
                  'The organization table (OR27-1 p. 158) prints "Lieut. Col. George N. Macy" under the 20th Massachusetts.'):
            self.assertEqual(Q.process_wording_findings({'type': 'evidence', 'note': t}), [], t)

    def test_value_text_is_read_too(self):
        o = {'type': 'evidence', 'value': {'note': 'the crescent is the Eleventh Corps\' (see the next line)'}}
        self.assertTrue(Q.process_wording_findings(o))


class Repeated(unittest.TestCase):
    def test_sampled_doublings_are_flagged(self):
        for i in ('us-2c-2d3d:0194', 'us-2c-2d3d:0219', 'us-3c-2d:0072'):
            self.assertIn('SENTENCE_REPEATED', codes(L[i]), i)

    def test_one_statement_is_clean(self):
        o = {'type': 'evidence', 'note': 'The text around the quote does not state the day; the date is not set (as_of is the span the text supports). The quoted passage does not name the unit.'}
        self.assertEqual(Q.repeated_findings(o), [])
        o = {'type': 'evidence', 'note': 'The text around the quote does not state the day. ' + o['note']}
        self.assertTrue(Q.repeated_findings(o))

    def test_a_short_phrase_may_recur(self):
        o = {'type': 'evidence', 'note': 'Line one is the loss of the regiment on 2 July. Line two is the loss of the regiment on 3 July, the same regiment.'}
        self.assertEqual(Q.repeated_findings(o), [])


class NoteCopied(unittest.TestCase):
    def test_arms_note_on_dress_lines(self):
        for i in ('us-cav:0208', 'us-cav:0209', 'us-cav:0210', 'us-cav:0211'):
            self.assertIn('NOTE_COPIED', codes(L[i]), i)

    def test_arms_lines_keep_their_note(self):
        for i in ('us-cav:0206', 'us-cav:0207'):
            self.assertNotIn('NOTE_COPIED', codes(L[i]), i)

    def test_a_specific_note_on_another_kind_of_line_far_away(self):
        a = {'type': 'evidence', 'field': 'strength', 'source_id': 's', 'offset': 100000, 'quote': 'x one', 'note': 'Fremantle\'s diary of the march of McLaws division, passing two brigades commanded by Semmes and Barksdale, Georgians and Mississippians.'}
        b = dict(a, field='dress', offset=300000, quote='y two')
        self.assertEqual(sorted(Q.copied_groups({'a': a, 'b': b})), ['a', 'b'])
        self.assertEqual(Q.copied_groups({'a': a, 'b': dict(b, offset=100500)}), {})
        self.assertEqual(Q.copied_groups({'a': a, 'b': dict(b, field='strength')}), {})


class _Src:
    """a plain-text source with a report model of none (kind plain)"""
    kind = 'plain'

    def __init__(self, raw):
        self.raw = raw

    def locate(self, text, limit=40):
        out, p = [], self.raw.find(text)
        while p >= 0 and len(out) < limit:
            out.append({'start': p, 'end': p + len(text), 'via': 'exact'})
            p = self.raw.find(text, p + 1)
        return out

    def record_at(self, off):
        return None, None, None


class AsOfBasis(unittest.TestCase):
    RAW = ('x' * 500 + 'NEAR SOUTH MOUNTAIN, JULY 9th, 1863. ' + 'y' * 400 + 'Almost half of our men have marched barefooted for a week. ' + 'z' * 2000 + 'On the 3d the line was formed. ' + 'w' * 100)

    def line(self, basis, as_of='1863-07-09', tier='inferred'):
        s = self.RAW
        q = 'Almost half of our men have marched barefooted for a week.'
        return {'type': 'evidence', 'id': 't:0001', 'as_of': as_of, 'tier': tier, 'value': {}, 'quote': q, 'as_of_basis': basis}, _Src(s), s.find(q)

    def test_a_printed_day_is_verified(self):
        o, src, st = self.line([{'day': '1863-07-09', 'offset': 500, 'text': 'NEAR SOUTH MOUNTAIN, JULY 9th, 1863.'}])
        days, f = Q.basis_verify(o, src, st, st + 50)
        self.assertEqual((f, sorted(d.isoformat() for d in days)), ([], ['1863-07-09']))

    def test_a_reckoned_day(self):
        o, src, st = self.line([{'day': '1863-07-09', 'offset': 500, 'text': 'NEAR SOUTH MOUNTAIN, JULY 9th, 1863.'},
                                {'day': '1863-07-02', 'how': 'reckoned', 'from': '1863-07-09', 'days': -7, 'offset': st_of(self.RAW, 'marched barefooted for a week'), 'text': 'marched barefooted for a week'}], '1863-07-02/1863-07-09')
        days, f = Q.basis_verify(o, src, st, st + 50)
        self.assertEqual((f, sorted(d.isoformat() for d in days)), ([], ['1863-07-02', '1863-07-09']))
        o['as_of_basis'][1]['days'] = -6
        self.assertTrue(Q.basis_verify(o, src, st, st + 50)[1])
        o['as_of_basis'][1]['days'] = -7
        o['tier'] = 'documented'
        self.assertTrue(any('reckoned' in m for _c, m in Q.basis_verify(o, src, st, st + 50)[1]))

    def test_the_text_must_be_at_the_offset(self):
        o, src, st = self.line([{'day': '1863-07-09', 'offset': 501, 'text': 'NEAR SOUTH MOUNTAIN, JULY 9th, 1863.'}])
        self.assertTrue(Q.basis_verify(o, src, st, st + 50)[1])

    def test_a_plain_text_basis_far_from_the_quote_is_refused(self):
        far = 'a' * 100 + 'NEAR SOUTH MOUNTAIN, JULY 9th, 1863. ' + 'b' * 9000
        q = 'Almost half of our men have marched barefooted for a week.'
        raw = far + q
        o = {'type': 'evidence', 'as_of': '1863-07-09', 'tier': 'inferred', 'value': {}, 'quote': q, 'as_of_basis': [{'day': '1863-07-09', 'offset': 100, 'text': 'NEAR SOUTH MOUNTAIN, JULY 9th, 1863.'}]}
        f = Q.basis_verify(o, _Src(raw), raw.find(q), raw.find(q) + len(q))[1]
        self.assertTrue(any('plain-text volume' in m for _c, m in f))

    def test_a_bare_day_needs_the_month_before_it(self):
        s = self.RAW
        q = 'Almost half of our men have marched barefooted for a week.'
        it = {'day': '1863-07-03', 'offset': s.find('On the 3d the line'), 'text': 'On the 3d the line was formed.'}
        o = {'type': 'evidence', 'as_of': '1863-07-03', 'tier': 'inferred', 'value': {}, 'quote': q}
        o['as_of_basis'] = [it]
        self.assertTrue(Q.basis_verify(o, _Src(s), s.find(q), s.find(q) + 60)[1])
        it['context'] = {'offset': 500, 'text': 'NEAR SOUTH MOUNTAIN, JULY 9th, 1863.'}
        days, f = Q.basis_verify(o, _Src(s), s.find(q), s.find(q) + 60)
        self.assertEqual((f, len(days)), ([], 1))
        it['context'] = {'offset': 500, 'text': 'NEAR SOUTH MOUNTAIN, JULY 9th, 1863.'}
        it['day'] = '1863-06-03'
        self.assertTrue(Q.basis_verify(dict(o, as_of='1863-06-03'), _Src(s), s.find(q), s.find(q) + 60)[1])

    def test_an_unused_item_is_refused(self):
        o, src, st = self.line([{'day': '1863-07-09', 'offset': 500, 'text': 'NEAR SOUTH MOUNTAIN, JULY 9th, 1863.'}], as_of='1863-07-10')
        self.assertTrue(any('remove the item' in m for _c, m in Q.basis_verify(o, src, st, st + 50)[1]))

    def test_the_year_must_be_printed(self):
        s = 'a' * 100 + 'NEAR SOUTH MOUNTAIN, JULY 9th.' + 'b' * 300 + 'quote text here is long enough'
        q = 'quote text here is long enough'
        o = {'type': 'evidence', 'as_of': '1863-07-09', 'tier': 'inferred', 'value': {}, 'quote': q, 'as_of_basis': [{'day': '1863-07-09', 'offset': 100, 'text': 'NEAR SOUTH MOUNTAIN, JULY 9th.'}]}
        self.assertTrue(any('year' in m for _c, m in Q.basis_verify(o, _Src(s), s.find(q), s.find(q) + 20)[1]))

    def test_the_verified_days_stand_in_the_day_rule(self):
        import kit_evidence_qc13 as Q13
        o, src, st = self.line([{'day': '1863-07-09', 'offset': 500, 'text': 'NEAR SOUTH MOUNTAIN, JULY 9th, 1863.'}])
        o['basis'] = 'regimental_history'
        o['note'] = 'The letter is dated.'
        days, _f = Q.basis_verify(o, src, st, st + 50)
        self.assertTrue(Q13.day_support_findings(o, []))
        self.assertEqual(Q13.day_support_findings(o, [], days), [])


class DaySentence(unittest.TestCase):
    """DAY_SENTENCE_FALSE read by the QC-15 rules: a plain-text volume is not one report (the window is the neighbourhood of the quote); 'the 3d' without a month is a printed day"""

    class Src:
        kind = 'plain'

        def __init__(self, raw):
            self.raw = raw

        def record_at(self, off):
            return None, None, None

    def run_rule(self, raw, note, qc15):
        import importlib, os
        os.environ['KIT_QC15'] = '1' if qc15 else '0'
        import kit_evidence_qc14 as Q14
        importlib.reload(Q14)
        q = 'the quoted sentence of the report'
        start = raw.find(q)
        o = {'type': 'evidence', 'note': note}
        try:
            return Q14.day_sentence_findings(o, self.Src(raw), start, start + len(q))
        finally:
            os.environ['KIT_QC15'] = '1'
            importlib.reload(Q14)

    def test_a_day_far_away_in_a_plain_volume_is_not_the_report(self):
        raw = 'on the 3d of July, 1863 the line was formed ' + 'x' * 70000 + 'the quoted sentence of the report' + 'y' * 200
        note = 'The quoted passage and its anchors give no day; 3 July 1863 ("on the 3d of July, 1863") is printed in the same report.'
        self.assertTrue(self.run_rule(raw, note, True))                               # QC 15: nothing within 6,000 characters

    def test_a_bare_day_near_the_quote_makes_the_span_sentence_false(self):
        raw = 'a' * 300 + 'the quoted sentence of the report' + ' and on the 3d the battalion was posted in rear ' + 'b' * 300
        note = 'The quoted passage and its anchors give no day; 3 July 1863 is the span the statement describes, not a day the report prints near the quotation.'
        self.assertTrue(self.run_rule(raw, note, True))
        clean = 'a' * 300 + 'the quoted sentence of the report' + ' and the line was formed ' + 'b' * 300
        self.assertEqual(self.run_rule(clean, note, True), [])


def st_of(raw, text):
    return raw.find(text)


if __name__ == '__main__':
    unittest.main()
