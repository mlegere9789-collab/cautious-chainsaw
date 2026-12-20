"""Red-first tests of the kit evidence rules added after QC 3 (tools/bt/kit_evidence_rules.py, run by kit_evidence_check.py).
Seven classes of defect that sampling kept missing are now checker ERRORS: ASOF_NARROW, ASOF_POINT, TIER_UNIT, VALUE_NAMES, FIGURE_DISAGREE, ENLISTED, HEDGE
(plus WAIVER for a malformed waiver and ANCHOR for an anchor that is not in the source).
Run: python3 -I tests/governance/test_kit_evidence_rules.py"""
import copy, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_check as C
import kit_evidence_rules as RU

TMP = os.path.join(ROOT, 'tmp', 'kit-plan', 'selftest')
os.makedirs(TMP, exist_ok=True)

REG = {'name': '57th PA', 'name_printed': '57th', 'level': 'regiment', 'search_terms': ['57th Pennsylvania', 'Fifty-seventh Pennsylvania']}
BRIG = {'name': 'Graham', 'name_printed': 'Graham', 'level': 'brigade', 'search_terms': ["Graham's"]}


def ev(**kw):
    o = {'type': 'evidence', 'id': 't:0001', 'unit_id': 'u', 'field': 'commander', 'basis': 'report_text', 'tier': 'documented', 'as_of': '1863-07-02', 'source_id': 'S', 'quote': 'x',
         'value': {'name': 'John Smith', 'rank': 'Colonel', 'order': 1}}
    o.update(kw)
    return o


def codes(o, entry=REG, anchor=''):
    return sorted({c for c, _m in RU.line_findings(o, entry, anchor)})


def final(o, entry=REG, anchor=''):
    errs, waived = RU.resolve(o, RU.line_findings(o, entry, anchor))
    return sorted({c for c, _m in errs}), sorted(waived)


class AsOf(unittest.TestCase):
    def test_point_date_for_a_stated_span(self):
        o = ev(quote='During the three days the Fifty-seventh Pennsylvania lost 40 men and Colonel Smith was in command.')
        self.assertIn('ASOF_NARROW', codes(o))

    def test_span_phrase_with_the_day_stated_in_the_quote(self):
        o = ev(as_of='1863-07-01', quote='The Fifty-seventh Pennsylvania, Colonel Smith, during the action of July 1, at Gettysburg, was in command.')
        self.assertNotIn('ASOF_NARROW', codes(o))

    def test_span_phrase_with_another_day_stated_still_flags(self):
        o = ev(as_of='1863-07-01', quote='The Fifty-seventh Pennsylvania, Colonel Smith, during the action of July 2, at Gettysburg, was in command.')
        self.assertIn('ASOF_NARROW', codes(o))

    def test_range_is_fine_for_a_span(self):
        o = ev(as_of='1863-07-01/1863-07-03', quote='During the three days the Fifty-seventh Pennsylvania was commanded by Colonel Smith.')
        self.assertNotIn('ASOF_NARROW', codes(o))

    def test_invented_hour(self):
        o = ev(as_of='1863-07-01T21:00', quote='That night the Fifty-seventh Pennsylvania, Colonel Smith, marched, July 1.')
        self.assertIn('ASOF_HOUR', codes(o))

    def test_stated_hour_is_fine(self):
        o = ev(as_of='1863-07-02T16:00', quote='At 4 p. m. on the 2d the Fifty-seventh Pennsylvania, Colonel Smith, advanced.')
        self.assertNotIn('ASOF_NARROW', codes(o))

    def test_as_of_narrower_than_the_period_of_the_value(self):
        v = {'killed': {}, 'wounded': {}, 'missing': {}, 'total': 5, 'period': '1863-07-01/1863-07-04'}
        o = ev(field='casualties', basis='report_statement', value=v, as_of='1863-07-02', quote='The Fifty-seventh Pennsylvania lost 5 on July 2.')
        self.assertIn('ASOF_NARROW', codes(o))

    def test_range_mentioned_in_quote_not_covered(self):
        o = ev(as_of='1863-07-02/1863-07-03', quote='On July 1, 2 and 3 the Fifty-seventh Pennsylvania, Colonel Smith, fought.')
        self.assertIn('ASOF_NARROW', codes(o))

    def test_point_date_not_stated_on_narrative(self):
        o = ev(quote='Colonel Smith commanded the Fifty-seventh Pennsylvania.')
        self.assertIn('ASOF_POINT', codes(o))

    def test_point_date_stated(self):
        o = ev(quote='On the 2d Colonel Smith commanded the Fifty-seventh Pennsylvania.')
        self.assertNotIn('ASOF_POINT', codes(o))

    def test_spelled_day_pins(self):
        o = ev(as_of='1862-01-16', quote='On the sixteenth of January the men of the Fifty-seventh Pennsylvania, Colonel Smith, exchanged arms.')
        self.assertNotIn('ASOF_POINT', codes(o))

    def test_spelled_day_after_the_month_and_with_punctuation(self):
        o = ev(as_of='1863-04-14', quote='On the morning of April fourteenth, orders were received by the Fifty-seventh Pennsylvania, Colonel Smith.')
        self.assertNotIn('ASOF_POINT', codes(o))
        o = ev(as_of='1863-07-02', quote='Colonel Smith of the Fifty-seventh Pennsylvania was killed on the second day of July, 1863.')
        self.assertNotIn('ASOF_POINT', codes(o))

    def test_clock_time_after_a_day_is_not_a_second_day(self):
        o = ev(as_of='1863-07-04', quote='JULY 4th, 6 P. M. The Fifty-seventh Pennsylvania, Colonel Smith, was in line.')
        self.assertEqual(codes(o), [])

    def test_a_count_after_a_date_is_not_a_second_day(self):
        o = ev(as_of='1863-06-30', basis='present_for_duty', quote='Present for duty June 30, 24 officers and 545 men of the Fifty-seventh Pennsylvania, Colonel Smith.')
        self.assertNotIn('ASOF_NARROW', codes(o))

    def test_other_months_pin_a_day(self):
        o = ev(as_of='1861-10-15', quote='On October 15 the men of the Fifty-seventh Pennsylvania, Colonel Smith, received muskets.')
        self.assertNotIn('ASOF_POINT', codes(o))
        o = ev(as_of='1863-05-27', note='the entry for 27 May 1863', quote='The Fifty-seventh Pennsylvania, Colonel Smith, was furnished with hats.')
        self.assertNotIn('ASOF_POINT', codes(o))
        o = ev(as_of='1863-05-27', quote='The Fifty-seventh Pennsylvania, Colonel Smith, was furnished with hats on the 12th of May.')
        self.assertIn('ASOF_POINT', codes(o))

    def test_table_basis_point_date_is_fine(self):
        o = ev(basis='organization_table', quote='57th Pennsylvania, Col. John Smith.')
        self.assertNotIn('ASOF_POINT', codes(o))

    def test_relative_day_does_not_pin(self):
        o = ev(quote='On the first day Colonel Smith commanded the Fifty-seventh Pennsylvania.')
        self.assertIn('ASOF_POINT', codes(o))

    def test_first_second_third_day_names_the_day_of_the_battle(self):
        o = ev(as_of='1863-07-01', quote='The command of the Fifty-seventh Pennsylvania, Colonel Smith, devolved upon me during the engagement of the first day.')
        self.assertEqual(codes(o), [])
        o = ev(as_of='1863-07-02', quote='Just before the opening of the fight on the second day the roll of the Fifty-seventh Pennsylvania, Colonel Smith, was called.')
        self.assertEqual(codes(o), [])
        o = ev(as_of='1863-07-03', quote='Just before the opening of the fight on the second day the roll of the Fifty-seventh Pennsylvania, Colonel Smith, was called.')
        self.assertIn('ASOF_POINT', codes(o))

    def test_waiver_with_reason(self):
        o = ev(quote='Colonel Smith commanded the Fifty-seventh Pennsylvania.', waive_rules={'ASOF_POINT': 'the report states the date in its heading, which is the one day the report covers'})
        self.assertEqual(final(o)[0], [])
        self.assertEqual(final(o)[1], ['ASOF_POINT'])

    def test_waiver_without_reason_is_an_error(self):
        o = ev(quote='Colonel Smith commanded the Fifty-seventh Pennsylvania.', waive_rules={'ASOF_POINT': ''})
        self.assertIn('WAIVER', final(o)[0])
        o = ev(quote='Colonel Smith commanded the Fifty-seventh Pennsylvania.', waive_rules={'NO_SUCH_RULE': 'a reason long enough to be a reason for waiving'})
        self.assertIn('WAIVER', final(o)[0])


class Names(unittest.TestCase):
    def test_documented_unit_not_named(self):
        o = ev(as_of='1863-07-01/1863-07-03', quote='Colonel Smith was wounded and the command devolved on the major.')
        self.assertIn('TIER_UNIT', codes(o))

    def test_unit_named_spelled_out(self):
        o = ev(as_of='1863-07-01/1863-07-03', quote='The Fifty-seventh Pennsylvania was commanded by Colonel Smith.')
        self.assertNotIn('TIER_UNIT', codes(o))

    def test_unit_named_by_figure(self):
        o = ev(as_of='1863-07-01/1863-07-03', quote='The 57th Pa., Colonel Smith, held the road.')
        self.assertNotIn('TIER_UNIT', codes(o))

    def test_brigade_named_by_commander(self):
        o = ev(as_of='1863-07-01/1863-07-03', quote="Graham's brigade, Colonel Smith commanding.")
        self.assertNotIn('TIER_UNIT', codes(o, BRIG))

    def test_inferred_tier_is_not_held_to_it(self):
        o = ev(tier='inferred', note='the report of the division', as_of='1863-07-01/1863-07-03', quote='Colonel Smith was wounded.')
        self.assertNotIn('TIER_UNIT', codes(o))

    def test_anchor_names_the_unit(self):
        o = ev(as_of='1863-07-01/1863-07-03', quote='Colonel Smith was wounded.')
        self.assertIn('TIER_UNIT', codes(o))
        self.assertNotIn('TIER_UNIT', codes(o, anchor='Report of Colonel John Smith, Fifty-seventh Pennsylvania Infantry.'))

    def test_person_not_in_quote(self):
        o = ev(as_of='1863-07-01/1863-07-03', quote='The Fifty-seventh Pennsylvania lost its colonel; the major commanded.')
        self.assertIn('VALUE_NAMES', codes(o))

    def test_person_in_quote_or_anchor(self):
        o = ev(as_of='1863-07-01/1863-07-03', quote='The Fifty-seventh Pennsylvania lost its colonel; the major commanded.')
        self.assertNotIn('VALUE_NAMES', codes(o, anchor='Report of Col. John Smith, Fifty-seventh Pennsylvania.'))
        o = ev(as_of='1863-07-01/1863-07-03', quote='The Fifty-seventh Pennsylvania, Col. John Smith, held.')
        self.assertNotIn('VALUE_NAMES', codes(o))

    def test_person_name_tolerates_ocr(self):
        o = ev(as_of='1863-07-01/1863-07-03', quote='The Fifty-seventh Pennsylvania, Col. John Smilh, held.')
        self.assertNotIn('VALUE_NAMES', codes(o))

    def test_inferred_person_named_in_note(self):
        o = ev(tier='inferred', note='Colonel Smith is named in the heading of the report', as_of='1863-07-01/1863-07-03', quote='The Fifty-seventh Pennsylvania held.')
        self.assertNotIn('VALUE_NAMES', codes(o))


def strength(low, high, men='officers_and_men', basis='taken_into_action', **kw):
    return ev(field='strength', basis=basis, value={'low': low, 'high': high, 'men': men}, as_of='1863-07-01/1863-07-03', **kw)


class Enlisted(unittest.TestCase):
    def test_enlisted_only_without_statement(self):
        o = strength(300, 300, men='enlisted_only', quote='The Fifty-seventh Pennsylvania went in with 300 men.')
        self.assertIn('ENLISTED', codes(o))

    def test_enlisted_only_with_statement(self):
        o = strength(300, 300, men='enlisted_only', quote='The Fifty-seventh Pennsylvania went in with 300 enlisted men, exclusive of officers.')
        self.assertNotIn('ENLISTED', codes(o))

    def test_enlisted_only_ocr_damaged_officers(self):
        o = strength(348, 348, men='enlisted_only', quote='The Fifty-seventh Pennsylvania went into the engagement with 348 men and 35 ofiicers.')
        self.assertNotIn('ENLISTED', codes(o))

    def test_enlisted_only_with_officers_additional(self):
        o = strength(114, 114, men='enlisted_only', quote='The Fifty-seventh Pennsylvania took in 114 muskets and 12 company officers.')
        self.assertNotIn('ENLISTED', codes(o))

    def test_enlisted_only_table_with_officer_column(self):
        o = strength(300, 300, men='enlisted_only', basis='present_for_duty', quote='57th Pennsylvania')
        o['value'].update({'row': [10, 300, 310], 'row_columns': ['present_officers', 'present_men', 'aggregate_present']})
        self.assertNotIn('ENLISTED', codes(o))

    def test_waived(self):
        o = strength(300, 300, men='enlisted_only', quote='The Fifty-seventh Pennsylvania went in with 300 men.', waive_rules={'ENLISTED': 'the heading of the return reads enlisted men and the row has no officer cell'})
        self.assertEqual(final(o)[0], [])


class Hedge(unittest.TestCase):
    def test_bound_without_hedge(self):
        for phrase in ('less than', 'not more than', 'about', 'over', 'upward of'):
            o = strength(100, 100, basis='estimate_in_report', quote='The Fifty-seventh Pennsylvania had %s 100 men.' % phrase)
            self.assertIn('HEDGE', codes(o), phrase)

    def test_bound_with_hedge(self):
        o = strength(0, 100, basis='estimate_in_report', quote='The Fifty-seventh Pennsylvania had less than 100 men.', hedge={'word': 'less than', 'bound': 'upper'})
        self.assertNotIn('HEDGE', codes(o))

    def test_hedge_word_must_be_in_the_quote(self):
        o = strength(100, 100, basis='estimate_in_report', quote='The Fifty-seventh Pennsylvania had 100 men.', hedge={'word': 'about', 'bound': 'approx'})
        self.assertIn('HEDGE', codes(o))

    def test_hedge_bound_must_fit_the_word(self):
        o = strength(0, 100, basis='estimate_in_report', quote='The Fifty-seventh Pennsylvania had less than 100 men.', hedge={'word': 'less than', 'bound': 'lower'})
        self.assertIn('HEDGE', codes(o))

    def test_scarcely_is_an_upper_bound(self):
        o = strength(100, 100, basis='estimate_in_report', quote='Captain Smith taking command, and though scarcely 100 men were present')
        self.assertIn('HEDGE', codes(o))
        o['hedge'] = {'word': 'scarcely', 'bound': 'upper'}
        self.assertNotIn('HEDGE', codes(o))
        o['hedge'] = {'word': 'scarcely', 'bound': 'lower'}
        self.assertIn('HEDGE', codes(o))

    def test_did_not_fall_short_of_is_a_lower_bound(self):
        v = {'killed': {}, 'wounded': {}, 'missing': {}, 'total': None, 'period': '1863-07-01', 'scope': 'brigade', 'combined': [{'kinds': ['killed', 'wounded'], 'total': 500}]}
        o = ev(field='casualties', basis='report_statement', value=v, as_of='1863-07-01', quote='The loss of the brigade in killed and wounded did not fall short of 500, on July 1.')
        self.assertIn('HEDGE', codes(o))
        o['hedge'] = {'word': 'did not fall short of', 'bound': 'lower'}
        self.assertNotIn('HEDGE', codes(o))
        o['hedge'] = {'word': 'did not fall short of', 'bound': 'upper'}
        self.assertIn('HEDGE', codes(o))

    def test_over_without_a_number_is_not_a_bound(self):
        o = strength(100, 100, quote='The Fifty-seventh Pennsylvania went over the wall with 100 men.')
        self.assertNotIn('HEDGE', codes(o))


def cas(lid, total, basis='report_statement', as_of='1863-07-01/1863-07-03', period=None, **kw):
    v = {'killed': {}, 'wounded': {}, 'missing': {}, 'total': total, 'period': period or as_of}
    return (lid, ev(id=lid, field='casualties', basis=basis, value=v, as_of=as_of, **kw))


class Disagree(unittest.TestCase):
    def test_different_totals_same_unit_same_period(self):
        out = RU.disagreements([cas('t:0001', 904, basis='casualty_return'), cas('t:0002', 897)], set())
        self.assertIn('t:0002', out)

    def test_same_totals_agree(self):
        self.assertEqual(RU.disagreements([cas('t:0001', 904, basis='casualty_return'), cas('t:0002', 904)], set()), {})

    def test_shared_conflict_key_is_fine(self):
        a, b = cas('t:0001', 904), cas('t:0002', 897)
        a[1]['conflict'] = {'key': 'u|casualties|x', 'alt': 'A'}
        b[1]['conflict'] = {'key': 'u|casualties|x', 'alt': 'B'}
        self.assertEqual(RU.disagreements([a, b], {'t:0001', 't:0002'}), {})

    def test_distinct_basis_declaration(self):
        a, b = cas('t:0001', 904), cas('t:0002', 897, period='1863-07-01/1863-07-02')
        b[1]['distinct_basis'] = 'the statement counts the first two days only; the return counts July 1 to 3'
        self.assertEqual(RU.disagreements([a, b], set()), {})

    def test_false_distinct_basis(self):
        a, b = cas('t:0001', 904), cas('t:0002', 897)
        b[1]['distinct_basis'] = 'a different count of the same period and kinds'
        self.assertIn('t:0002', RU.disagreements([a, b], set()))

    def test_disjoint_periods_do_not_compete(self):
        a, b = cas('t:0001', 40, as_of='1863-07-01', period='1863-07-01'), cas('t:0002', 50, as_of='1863-07-03', period='1863-07-03')
        self.assertEqual(RU.disagreements([a, b], set()), {})

    def test_different_units_do_not_compete(self):
        a, b = cas('t:0001', 40), cas('t:0002', 50)
        b[1]['unit_id'] = 'other'
        self.assertEqual(RU.disagreements([a, b], set()), {})

    def test_strength_overlapping_figures_differ(self):
        a = ('t:0001', strength(300, 300, basis='estimate_in_report', id='t:0001'))
        b = ('t:0002', strength(350, 350, id='t:0002'))
        self.assertIn('t:0002', RU.disagreements([a, b], set()))

    def test_strength_different_dates_do_not_compete(self):
        a = ('t:0001', strength(300, 300, id='t:0001'))
        b = ('t:0002', strength(350, 350, id='t:0002'))
        a[1]['as_of'] = '1863-06-30'
        self.assertEqual(RU.disagreements([a, b], set()), {})


class Anchor(unittest.TestCase):
    def test_anchor_must_be_a_list_of_text_and_offset(self):
        errs = RU.shape_errors(ev(anchor='the heading'))
        self.assertIn('ANCHOR', [c for c, _m in errs])
        self.assertEqual(RU.shape_errors(ev(anchor=[{'text': 'Report of Colonel John Smith, Fifty-seventh Pennsylvania Infantry.', 'offset': 10}])), [])

    def test_hedge_shape(self):
        self.assertIn('HEDGE', [c for c, _m in RU.shape_errors(ev(hedge='about'))])


# ------------------------------------------------------------------------------------------------------------------------------
# QC 4 classes (4 December 2026): distinct_basis, anchors, waivers, as_of widening
def cas_full(lid, k, w, m=None, basis='casualty_return', period='1863-07-01/1863-07-03', quote='x', scope='brigade', **kw):
    v = {'killed': {'total': k}, 'wounded': {'total': w}, 'missing': {'total': m} if m is not None else {}, 'total': k + w + (m or 0), 'period': period, 'scope': scope}
    return (lid, ev(id=lid, field='casualties', basis=basis, value=v, as_of=period, quote=quote, **kw))


def agg(lid, total, quote, period='1863-07-01/1863-07-04', scope='regiment'):
    v = {'killed': {}, 'wounded': {}, 'missing': {}, 'total': total, 'period': period, 'scope': scope}
    return (lid, ev(id=lid, field='casualties', basis='report_statement', value=v, as_of=period, quote=quote))


def day_line(lid, day):
    return (lid, ev(id=lid, as_of=day, quote='x'))


class DistinctBasisTightened(unittest.TestCase):
    def test_same_period_shared_kind_differs_is_a_conflict_not_a_basis(self):
        a = cas_full('t:0001', 12, 58)
        b = cas_full('t:0002', 12, 78, 10, basis='corrected_return')
        b[1]['distinct_basis'] = 'This line and t:0001 count different things (kinds killed, wounded, missing against killed, wounded), so their figures are not rival values.'
        out = RU.disagreements([a, b], set())
        self.assertIn('t:0002', out)
        self.assertIn('conflict', out['t:0002'])

    def test_kinds_are_read_from_the_quote(self):
        a = cas_full('t:0001', 17, 90, 2, period='1863-07-01/1863-07-04', scope='regiment')
        b = agg('t:0002', 108, 'The loss of the regiment in killed, wounded, and missing was 108.')
        b[1]['distinct_basis'] = 'This line and t:0001 count different things (kinds [] against killed, wounded, missing), so their figures are not rival values.'
        self.assertIn('t:0002', RU.disagreements([a, b], set()))

    def test_return_heading_period_is_not_the_engagement_window(self):
        a = cas_full('t:0001', 114, 338, 39, period='1863-07-01/1863-07-04')
        b = agg('t:0002', 525, 'The loss of the brigade on the 2d and 3d was 43 officers and 482 men.', period='1863-07-02/1863-07-03', scope='brigade')
        b[1]['distinct_basis'] = 'This line and t:0001 count different things (period 2-3 July against 1-4 July), so their figures are not rival values.'
        lines = [a, b, day_line('t:0003', '1863-07-02'), day_line('t:0004', '1863-07-03')]
        self.assertIn('t:0002', RU.disagreements(lines, set()))

    def test_a_really_narrower_period_is_a_distinct_basis(self):
        a = cas_full('t:0001', 114, 338, 39, period='1863-07-01/1863-07-04')
        b = agg('t:0002', 525, 'The loss of the brigade on the 2d and 3d was 43 officers and 482 men.', period='1863-07-02/1863-07-03', scope='brigade')
        b[1]['distinct_basis'] = 'This line and t:0001 count different things (period 2-3 July against 1-4 July), so their figures are not rival values.'
        lines = [a, b, day_line('t:0003', '1863-07-01'), day_line('t:0004', '1863-07-03')]
        self.assertEqual(RU.disagreements(lines, set()), {})

    def test_a_different_scope_is_a_distinct_basis(self):
        a = cas_full('t:0001', 40, 100, 5, scope='brigade')
        b = cas_full('t:0002', 6, 30, 1, scope='artillery battalion', basis='report_statement')
        b[1]['distinct_basis'] = 'the second line counts the attached artillery battalion only, the first the infantry brigade'
        self.assertEqual(RU.disagreements([a, b], set()), {})


A_DATE = 'The Fifty-seventh Pennsylvania was fought on the afternoon of Tuesday, July 1st.'


def anch(text, ctx=''):
    return {'text': text, 'offset': 1, 'ctx': ctx or text}


def acodes(o, anchors, entry=REG):
    return sorted({c for c, _m in RU.line_findings(o, entry, ' '.join(a['text'] for a in anchors), anchors=anchors)})


class AnchorTightened(unittest.TestCase):
    def smith(self, **kw):
        return ev(value={'name': 'W. R. Smith', 'rank': 'Colonel', 'order': 1}, as_of='1863-07-01/1863-07-03', quote='ordered to report to the commanding general', **kw)

    def test_other_man_of_the_same_surname_is_wrong(self):
        o = self.smith()
        self.assertIn('ANCHOR', acodes(o, [anch('Col. Van H. Smith, Fifty-seventh Pennsylvania. Lieut. Col. R.')]))

    def test_full_name_and_unit_is_enough(self):
        o = self.smith()
        self.assertEqual(acodes(o, [anch('Col. W. R. Smith, Fifty-seventh Pennsylvania.')]), [])

    def test_name_without_the_unit_does_not_tie_person_to_unit(self):
        o = self.smith()
        self.assertIn('ANCHOR', acodes(o, [anch('Report of Col. W. R. Smith.')]))

    def test_surname_alone_is_weak(self):
        o = self.smith()
        self.assertIn('ANCHOR', acodes(o, [anch('Report of Col. Smith, Fifty-seventh Pennsylvania.')]))

    def test_given_name_or_initial_matches_either_way(self):
        o = ev(value={'name': 'Freeman Conner', 'rank': 'Lieutenant Colonel', 'order': 2}, as_of='1863-07-01/1863-07-03', quote='the command of the regiment upon myself')
        self.assertEqual(acodes(o, [anch('Lieut. Col. Freeman Conner, Fifty-seventh Pennsylvania')]), [])
        self.assertEqual(acodes(o, [anch('Lieut. Col. F. Conner, Fifty-seventh Pennsylvania')]), [])

    def test_a_day_anchor_of_another_year_is_wrong(self):
        o = ev(field='arms', kit_field='weapon', value={'weapons': []}, as_of='1863-07-01', basis='regimental_history', tier='inferred', note='n', quote='exchanged it for the Springfield rifle')
        self.assertIn('ANCHOR', acodes(o, [anch(A_DATE, ctx='the battle of Malvern Hill, July 1st, 1862, ' + A_DATE)]))
        self.assertNotIn('ANCHOR', acodes(o, [anch(A_DATE, ctx='the battle of Gettysburg 1863, ' + A_DATE)]))

    def test_a_different_man_does_not_stand_in_for_the_designation(self):
        entry = {'name': "Andrews' battalion", 'name_printed': "Andrews' battalion", 'level': 'artillery_battalion', 'search_terms': ["Andrews' battalion"]}
        o = ev(field='roster', value={'designation': "Andrews' battalion", 'kind': 'artillery_battalion'}, tier='inferred', note='the table of the division', as_of='1863-07-01/1863-07-03', quote='Artillery. Maj. J. W. Latimer.')
        self.assertIn('VALUE_NAMES', acodes(o, [anch("l.)th Louisiana, Maj. Andrew Brady. Jones' Brigade.")], entry))


class WaiverTightened(unittest.TestCase):
    def test_hours_not_in_the_text_cannot_be_waived(self):
        o = ev(as_of='1863-07-01T10:00/1863-07-01T16:00', quote='On the morning of July 1 the Fifty-seventh Pennsylvania, Colonel Smith, marched.',
               waive_rules={'ASOF_NARROW': "the hour bounds 10:00 and 16:00 are the kit's declared limits of that part of the day"})
        errs, _w = final(o)
        self.assertIn('ASOF_HOUR', errs)
        self.assertIn('WAIVER', errs)

    def test_stale_waiver_is_an_error(self):
        o = ev(quote='On the 2d Colonel Smith commanded the Fifty-seventh Pennsylvania.', waive_rules={'ASOF_POINT': 'the report states the date in its heading, which is the one day the report covers'})
        self.assertIn('WAIVER', final(o)[0])

    def test_waiver_that_cites_hour_bounds_without_an_hour(self):
        o = ev(as_of='1863-07-01', quote='During the three days the Fifty-seventh Pennsylvania, Colonel Smith, marched.',
               waive_rules={'ASOF_NARROW': 'Hunt gives only the morning of 1 July; the hour bounds 10:15 and 16:00 order the line before the evening line'})
        self.assertIn('WAIVER', final(o)[0])

    def test_a_waiver_with_a_real_finding_still_works(self):
        o = ev(quote='Colonel Smith commanded the Fifty-seventh Pennsylvania.', waive_rules={'ASOF_POINT': 'the report states the date in its heading, which is the one day the report covers'})
        self.assertEqual(final(o), ([], ['ASOF_POINT']))


def wcodes(o, before='', after='', entry=REG):
    return sorted({c for c, _m in RU.line_findings(o, entry, '', ctx={'before': before, 'after': after})})


class WidenTightened(unittest.TestCase):
    def wide(self, **kw):
        kw.setdefault('as_of', '1863-07-01/1863-07-03')
        kw.setdefault('quote', 'while 24 officers and 330 men of the Fifty-seventh Pennsylvania, Colonel Smith, answered to their names')
        return ev(**kw)

    def test_the_sentence_before_names_the_day(self):
        self.assertIn('ASOF_WIDE', wcodes(self.wide(), before='Just before the opening of the fight on the second day, the roll was called. '))

    def test_the_next_sentence_names_the_day(self):
        self.assertIn('ASOF_WIDE', wcodes(self.wide(), after=' With this affair the fighting on July 2 terminated.'))

    def test_two_days_named_do_not_pin(self):
        self.assertNotIn('ASOF_WIDE', wcodes(self.wide(), before='On July 1 the regiment marched and on July 3 it fought. '))

    def test_no_day_nearby_is_fine(self):
        self.assertNotIn('ASOF_WIDE', wcodes(self.wide(), before='The regiment lay in the wood. '))

    def test_a_single_day_value_date_the_text_does_not_state(self):
        o = self.wide(value={'name': 'John Smith', 'rank': 'Colonel', 'order': 1, 'change': {'event': 'assumed_command', 'date': '1863-07-02'}})
        self.assertIn('ASOF_WIDE', wcodes(o))

    def test_value_date_stated_in_a_single_day_as_of_is_fine(self):
        o = self.wide(as_of='1863-07-02', value={'name': 'John Smith', 'rank': 'Colonel', 'order': 1, 'change': {'event': 'assumed_command', 'date': '1863-07-02'}}, quote='On July 2 Colonel Smith took command of the Fifty-seventh Pennsylvania.')
        self.assertNotIn('ASOF_WIDE', wcodes(o))

    def test_table_basis_is_not_widened(self):
        self.assertNotIn('ASOF_WIDE', wcodes(self.wide(basis='organization_table'), before='On the second day the roll was called. '))

    def test_the_period_of_the_value_is_one_day(self):
        v = {'killed': {}, 'wounded': {}, 'missing': {}, 'total': 5, 'period': '1863-07-02', 'scope': 'brigade'}
        o = self.wide(field='casualties', basis='report_statement', value=v, quote='In this charge the loss of the Fifty-seventh Pennsylvania was 5 in killed, wounded, and missing')
        self.assertIn('ASOF_WIDE', wcodes(o))

    def test_waived_with_a_reason(self):
        o = self.wide(waive_rules={'ASOF_WIDE': 'the sentence before belongs to the account of the march, not to this statement'})
        errs, waived = RU.resolve(o, RU.line_findings(o, REG, '', ctx={'before': 'On the second day the roll was called. ', 'after': ''}))
        self.assertEqual(errs, [])
        self.assertEqual(waived, ['ASOF_WIDE'])


# ------------------------------------------------------------------------------------------------------------------------------
# QC 5 class (6 December 2026): one unit at two moments of one day is an order in time, not a source conflict
def gun_line(lid, count, moment=None, as_of='1863-07-01', **kw):
    v = {'pieces': [{'printed': '%d guns' % count, 'count': count, 'type_id': None, 'type_candidates': []}], 'total': count, 'state': 'present', 'scope': 'battery'}
    o = ev(id=lid, field='guns', basis='report_text', value=v, as_of=as_of, quote='x', **kw)
    if moment is not None:
        o['moment'] = moment
        o['distinct_basis'] = 'This line counts the guns of the battery on the morning of the day and the other line counts them in the evening: one battery at two moments of one day, so neither replaces the other.'
    return (lid, o)


class MomentOfTheDay(unittest.TestCase):
    def test_moment_is_an_allowed_key_with_a_shape(self):
        self.assertIn('moment', K.ALLOWED_KEYS['evidence'])
        ok = gun_line('t:0001', 6, 'morning')[1]
        self.assertEqual(RU.shape_errors(ok), [])
        for bad in ({'moment': 'the battery'},                                       # no time-of-day word
                    {'moment': 3},                                                    # not a string
                    {'as_of': '1863-07-01/1863-07-03'},                               # a range is not one day
                    {'distinct_basis': None}):                                        # no declaration
            o = copy.deepcopy(ok)
            o.update(bad)
            if bad.get('distinct_basis', 1) is None:
                o.pop('distinct_basis')
            self.assertIn('FIGURE_DISAGREE', [c for c, _m in RU.shape_errors(o)], bad)

    def test_moment_is_part_of_the_identity_of_a_quantity(self):
        a, b = gun_line('t:0001', 6), gun_line('t:0002', 4)
        self.assertEqual(C.identity(a[1]), C.identity(b[1]))
        a, b = gun_line('t:0001', 6, 'morning'), gun_line('t:0002', 4, 'evening')
        self.assertNotEqual(C.identity(a[1]), C.identity(b[1]))

    def test_different_moments_are_not_a_disagreement(self):
        def pair(m1, m2):
            a = ('t:0001', ev(id='t:0001', field='strength', basis='estimate_in_report', value={'low': 275, 'high': 275, 'men': 'officers_and_men', 'scope': 'regiment'}, as_of='1863-07-01', quote='x'))
            b = ('t:0002', ev(id='t:0002', field='strength', basis='estimate_in_report', value={'low': 40, 'high': 40, 'men': 'officers_and_men', 'scope': 'regiment'}, as_of='1863-07-01', quote='x'))
            for (lid, o), m in ((a, m1), (b, m2)):
                if m:
                    o['moment'] = m
                    o['distinct_basis'] = 'This line counts the regiment at one moment of the day and the other line at another moment of the same day, so neither replaces the other.'
            return [a, b]
        self.assertIn('t:0002', RU.disagreements(pair(None, None), set()))
        self.assertEqual(RU.disagreements(pair('morning', 'evening'), set()), {})
        self.assertIn('t:0002', RU.disagreements(pair('evening', 'evening'), set()))      # the same moment twice: rival figures

    def test_a_conflict_set_never_holds_different_moments(self):
        a, b = gun_line('t:0001', 6, 'morning'), gun_line('t:0002', 4, 'evening')
        a[1]['conflict'] = {'key': 'u|guns|x', 'alt': 'A'}
        b[1]['conflict'] = {'key': 'u|guns|x', 'alt': 'B'}
        out = RU.moment_in_conflict_set([a, b])
        self.assertEqual(sorted(out), ['t:0001', 't:0002'])
        b[1].pop('conflict')
        b[1]['conflict'] = {'key': 'u|guns|y', 'alt': 'A'}
        self.assertEqual(RU.moment_in_conflict_set([a, b]), {})


def cv(k, w, m=0, period='1863-07-02', scope='regiment'):
    return {'killed': {'total': k}, 'wounded': {'total': w}, 'missing': {'total': m} if m else {}, 'total': None, 'period': period, 'scope': scope}


class QC6Rules(unittest.TestCase):
    """QC 6: a single-day value inside a range as_of, a component or an agreeing sibling carrying a conflict alternative, an as_of before the unit's arrival."""

    def test_single_day_period_with_a_range_as_of(self):
        o = ev(field='casualties', as_of='1863-07-01/1863-07-03', value=cv(3, 17, period='1863-07-03'), quote='The Sixth Virginia lost three killed and seventeen wounded.')
        self.assertIn('ASOF_PERIOD', codes(o))
        self.assertIn('ASOF_PERIOD', final(o)[0])          # no waiver excuses it
        o['waive_rules'] = {'ASOF_PERIOD': 'the passage prints no day, so the span of the battle is kept'}
        self.assertTrue(final(o)[0])

    def test_single_day_period_with_a_single_day_as_of_is_fine(self):
        o = ev(field='casualties', as_of='1863-07-03', value=cv(3, 17, period='1863-07-03'), quote='On July 3 the Sixth Virginia lost three killed and seventeen wounded.')
        self.assertNotIn('ASOF_PERIOD', codes(o))

    def test_range_period_with_a_range_as_of_is_fine(self):
        o = ev(field='casualties', as_of='1863-07-01/1863-07-03', value=cv(4, 19, 5, period='1863-07-01/1863-07-03'), quote='Sixth Virginia 4 19 5')
        self.assertNotIn('ASOF_PERIOD', codes(o))

    def line(self, lid, alt, value, as_of, key='u|casualties|k', **kw):
        o = ev(id=lid, field='casualties', as_of=as_of, value=value, conflict={'key': key, 'alt': alt}, type='evidence')
        o.update(kw)
        return (lid, o)

    def test_one_day_component_of_a_total_is_not_an_alternative(self):
        ls = [self.line('t:0001', 'A', cv(4, 19, 5, period='1863-07-01/1863-07-03'), '1863-07-01/1863-07-03', basis='corrected_return'),
              self.line('t:0002', 'B', cv(3, 17, period='1863-07-03'), '1863-07-03')]
        self.assertEqual(set(RU.conflict_membership(ls)), {'t:0002'})

    def test_one_day_rival_of_the_same_day_is_an_alternative(self):
        ls = [self.line('t:0001', 'A', cv(4, 19, 5, period='1863-07-01/1863-07-03'), '1863-07-01/1863-07-03'),
              self.line('t:0002', 'B', cv(3, 17, period='1863-07-03'), '1863-07-03'),
              self.line('t:0003', 'C', cv(3, 18, period='1863-07-03'), '1863-07-03')]
        self.assertEqual(RU.conflict_membership(ls), {})

    def test_a_larger_one_day_figure_contradicts_the_total(self):
        ls = [self.line('t:0001', 'A', cv(4, 19, 5, period='1863-07-01/1863-07-03'), '1863-07-01/1863-07-03'),
              self.line('t:0002', 'B', cv(9, 17, period='1863-07-03'), '1863-07-03')]
        self.assertEqual(RU.conflict_membership(ls), {})

    def test_a_set_whose_members_all_agree_has_no_rival(self):
        ls = [self.line('t:0001', 'A', cv(2, 5, period='1863-07-01/1863-07-03'), '1863-07-01/1863-07-03'),
              self.line('t:0002', 'B', cv(2, 5, period='1863-07-01/1863-07-03'), '1863-07-01/1863-07-03')]
        self.assertEqual(set(RU.conflict_membership(ls)), {'t:0001', 't:0002'})

    def test_two_that_agree_beside_a_rival_stay_alternatives(self):
        ls = [self.line('t:0001', 'A', cv(2, 5, period='1863-07-01/1863-07-03'), '1863-07-01/1863-07-03'),
              self.line('t:0002', 'B', cv(2, 5, period='1863-07-01/1863-07-03'), '1863-07-01/1863-07-03'),
              self.line('t:0003', 'C', cv(3, 5, period='1863-07-01/1863-07-03'), '1863-07-01/1863-07-03')]
        self.assertEqual(RU.conflict_membership(ls), {})

    def arrival(self, lid, as_of, field='strength', basis='report_text', **kw):
        o = ev(id=lid, field=field, as_of=as_of, basis=basis, unit_id='u', type='evidence', value={'low': 100, 'high': 100})
        o.update(kw)
        return (lid, o)

    def test_as_of_before_the_arrival_the_file_gives(self):
        ls = [self.arrival('t:0001', '1863-07-02', field='commander', quote='The regiment arrived on the field about 8 A. M., July 2d.'),
              self.arrival('t:0002', '1863-07-01/1863-07-03')]
        self.assertEqual(set(RU.arrival_findings(ls)), {'t:0002'})

    def test_arrival_from_an_anchor(self):
        ls = [self.arrival('t:0001', '1863-07-02', field='commander', anchor=[{'text': 'The battery arrived on the ground on the morning of the 2d', 'offset': 5}]),
              self.arrival('t:0002', '1863-07-01/1863-07-03', field='guns')]
        self.assertEqual(set(RU.arrival_findings(ls)), {'t:0002'})

    def test_as_of_from_the_day_of_arrival_is_fine(self):
        ls = [self.arrival('t:0001', '1863-07-02', field='commander', quote='The regiment arrived on the field on July 2d.'),
              self.arrival('t:0002', '1863-07-02/1863-07-03')]
        self.assertEqual(RU.arrival_findings(ls), {})

    def test_the_rows_of_a_return_keep_the_printed_period(self):
        ls = [self.arrival('t:0001', '1863-07-02', field='commander', quote='The regiment arrived on the field on July 2d.'),
              self.arrival('t:0002', '1863-07-01/1863-07-04', field='casualties', basis='casualty_return')]
        self.assertEqual(RU.arrival_findings(ls), {})

    def test_a_person_arriving_is_not_the_unit_arriving(self):
        ls = [self.arrival('t:0001', '1863-07-02', field='commander', quote='Colonel Wallace arrived to join the brigade on 2 July.'),
              self.arrival('t:0002', '1863-07-01/1863-07-03')]
        self.assertEqual(RU.arrival_findings(ls), {})

    def test_waivers_of_the_group_rules_are_well_formed(self):
        o = ev(waive_rules={'CONFLICT_MEMBER': 'the figure is a rival total of the same battle, not a part of it'})
        self.assertEqual(RU.waivers(o)[1], [])
        self.assertNotIn('WAIVER', final(o)[0])


class QC7ReportDayProbe(unittest.TestCase):
    """QC 7: the day stood 1,100 to 4,000 characters before the quote (or in the report heading, or in the line's own scope), outside the 400/300 character window. ASOF_REPORT_DAY reads
    6,000 characters back inside the report, the opening of the report and the scope, and flags a range as_of when exactly one day of the range is named there."""

    def line(self, **kw):
        kw.setdefault('as_of', '1863-07-01/1863-07-03')
        kw.setdefault('quote', 'The Fifty-seventh Pennsylvania, Colonel Smith, expended 240 rounds in all.')
        return ev(**kw)

    def pcodes(self, o, **ctx):
        base = {'before': '', 'after': '', 'back': '', 'head': ''}
        base.update(ctx)
        return sorted({c for c, _m in RU.line_findings(o, REG, '', ctx=base)})

    def test_the_day_is_in_the_report_4000_characters_back(self):
        back = 'Report of the part taken in the battle of Gettysburg, July 2. ' + 'The battery stood in the wheat. ' * 125
        self.assertGreater(len(back), 3900)
        self.assertIn('ASOF_REPORT_DAY', self.pcodes(self.line(), back=back))

    def test_the_old_windows_alone_do_not_see_it(self):
        self.assertNotIn('ASOF_REPORT_DAY', self.pcodes(self.line(), before='The battery stood in the wheat. '))
        self.assertEqual(self.pcodes(self.line()), [])         # no back text given: nothing to probe

    def test_the_day_in_the_heading_of_the_report(self):
        self.assertIn('ASOF_REPORT_DAY', self.pcodes(self.line(), head='Report of Capt. J. Smith on the battle of Gettysburg, July 2, 1863. '))

    def test_the_day_in_the_scope_of_the_line(self):
        o = self.line(value={'name': 'John Smith', 'rank': 'Colonel', 'order': 1, 'scope': 'regiment, the fight of 3 July'})
        self.assertIn('ASOF_REPORT_DAY', self.pcodes(o))

    def test_two_days_named_do_not_pin(self):
        self.assertNotIn('ASOF_REPORT_DAY', self.pcodes(self.line(), back='On July 1 the corps marched; on July 2 it fought. '))

    def test_the_probe_reads_6000_characters(self):
        self.assertEqual(RU.PROBE_BACK, 6000)
        self.assertGreaterEqual(RU.PROBE_HEAD, 1000)

    def test_a_day_outside_the_range_is_not_a_day_of_it(self):
        self.assertNotIn('ASOF_REPORT_DAY', self.pcodes(self.line(), back='The report is dated July 16. '))

    def test_a_single_day_as_of_is_not_probed(self):
        self.assertNotIn('ASOF_REPORT_DAY', self.pcodes(self.line(as_of='1863-07-02', quote='On July 2 the Fifty-seventh Pennsylvania, Colonel Smith, fought.'), back='July 3. '))

    def test_a_month_long_range_is_not_asked_which_day(self):
        self.assertNotIn('ASOF_REPORT_DAY', self.pcodes(self.line(as_of='1863-06-01/1863-07-31'), back='On July 2 the badge was drawn. '))

    def test_the_near_window_names_the_day_widen_judges_it(self):
        codes_ = self.pcodes(self.line(), before='On July 2 the roll was called. ', back='On July 2 the roll was called. ')
        self.assertIn('ASOF_WIDE', codes_)
        self.assertNotIn('ASOF_REPORT_DAY', codes_)

    def test_table_basis_is_not_probed(self):
        self.assertNotIn('ASOF_REPORT_DAY', self.pcodes(self.line(basis='organization_table'), head='Battle of Gettysburg, July 2. '))

    def test_waived_with_a_reason_and_stale_when_not_needed(self):
        reason = 'the report names July 2 only in its heading; the quoted sentence sums the whole stay and says so'
        o = self.line(waive_rules={'ASOF_REPORT_DAY': reason})
        ctx = {'before': '', 'after': '', 'back': '', 'head': 'Battle of Gettysburg, July 2. '}
        self.assertEqual(RU.resolve(o, RU.line_findings(o, REG, '', ctx=ctx))[0], [])
        stale = RU.resolve(o, RU.line_findings(o, REG, '', ctx={'before': '', 'after': '', 'back': '', 'head': ''}))[0]
        self.assertIn('WAIVER', [c for c, _m in stale])

    def test_it_is_a_rule_code(self):
        self.assertIn('ASOF_REPORT_DAY', RU.RULE_CODES)

    def test_quote_context_carries_the_back_window_and_the_heading(self):
        raw = 'HEAD July 2. ' + 'x' * 9000 + 'QUOTE' + ' tail'

        class Src:
            def __init__(self):
                self.raw = raw

            def record_at(self, off):
                return 'R1', 0, len(raw)
        start = raw.index('QUOTE')
        ctx = C.quote_context(Src(), start, start + 5)
        self.assertEqual(len(ctx['back']), RU.PROBE_BACK)
        self.assertTrue(ctx['head'].startswith('HEAD July 2.'))
        self.assertEqual(len(ctx['before']), 400)


class Integration(unittest.TestCase):
    """Through check_group, on the worked examples."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(K.EV, 'examples.jsonl'), encoding='utf-8') as f:
            cls.ex = {o['id']: o for o in map(json.loads, (l for l in f if l.strip()))}

    def run_lines(self, lines, name='rules'):
        p = os.path.join(TMP, '%s.jsonl' % name)
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            for o in lines:
                f.write(json.dumps(o, ensure_ascii=False) + '\n')
        return C.check_group('examples', p, any_unit=True, strict=True)

    def test_hour_invented_on_a_real_line(self):
        o = copy.deepcopy(self.ex['examples:0002'])
        o['as_of'] = '1863-07-01T21:00'
        R = self.run_lines([o])
        self.assertIn('ASOF_HOUR', {e['code'] for e in R.errors})

    def test_unmodified_examples_pass_the_new_rules(self):
        R = self.run_lines(list(self.ex.values()), name='rules-base')
        new = {'ASOF_NARROW', 'ASOF_HOUR', 'ASOF_WIDE', 'ASOF_REPORT_DAY', 'ASOF_POINT', 'TIER_UNIT', 'VALUE_NAMES', 'FIGURE_DISAGREE', 'ENLISTED', 'HEDGE', 'WAIVER', 'ANCHOR'}
        self.assertEqual([e for e in R.errors if e['code'] in new], [])


class QC8WaiverReason(unittest.TestCase):
    """QC 8: the ASOF_REPORT_DAY reason template named the wrong month in 18 of 176 lines, and said 'no day' of lines whose own scope or note names the day. A waiver reason is checked against the line:
    every month and day it names must be a month and a day of the as_of range, and a reason that says the sentence gives no day is contradicted by a day in the line's scope or value note."""

    def line(self, reason, **kw):
        kw.setdefault('as_of', '1863-06-28/1863-06-30')
        o = ev(**kw)
        o['waive_rules'] = {'ASOF_REPORT_DAY': reason}
        return o

    def errs(self, o):
        return [m for c, m in RU.waiver_reason_errors(o)]

    def test_wrong_month_is_an_error(self):
        o = self.line('The quoted sentence gives no day, and the report names more than one day of the range (29, 30 of July), so the day the probe found does not date it; the span stays.')
        self.assertTrue(self.errs(o))

    def test_right_month_passes(self):
        o = self.line('The quoted passage covers the whole stay; the day the probe found (29 June, in the report) dates other matter; the span stays.')
        self.assertEqual(self.errs(o), [])

    def test_a_day_outside_the_range_is_an_error(self):
        o = self.line('The sentence dates no one day; the report names 2 June in its opening, so the span stays.')
        self.assertTrue(self.errs(o))

    def test_no_day_stated_is_contradicted_by_the_scope(self):
        o = self.line('The quoted sentence gives no day, and the day the probe found does not date it; the span stays.', value={'name': 'John Smith', 'rank': 'Colonel', 'order': 1, 'scope': 'regiment, the fight of 29 June'})
        self.assertTrue(self.errs(o))

    def test_no_day_stated_is_contradicted_by_the_value_note(self):
        o = self.line('The quoted sentence names no day, so the span stays.', value={'name': 'John Smith', 'rank': 'Colonel', 'order': 1, 'note': 'wounded on the 29th'})
        self.assertTrue(self.errs(o))

    def test_no_day_stated_without_a_day_in_the_line_passes(self):
        o = self.line('The quoted sentence gives no day and the span stays.')
        self.assertEqual(self.errs(o), [])

    def test_resolve_reports_it_as_a_waiver_error(self):
        o = self.line('The quoted sentence gives no day, and the report names more than one day of the range (29, 30 of July); the span stays.')
        errs, waived = RU.resolve(o, [('ASOF_REPORT_DAY', 'x')])
        self.assertIn('WAIVER', {c for c, _m in errs})

    def test_other_codes_are_not_read_for_days(self):
        o = self.line('x' * 30)
        o['waive_rules'] = {'HEDGE': 'The hedge is the source\'s own: the report says on 3 July, in its words.'}
        self.assertEqual(self.errs(o), [])


class QC10ScopeDay(unittest.TestCase):
    """QC 10: 16 strength lines named one day in value.scope ('Second Division on 1 July') while as_of was the span 1 to 3 July and the quote gave no day (13 of them are caught by this rule on the
    state before QC 10). A scope that names exactly one day of the as_of range as the day of the figure is ASOF_WIDE: as_of is that day, or the scope drops the day (a figure of the whole battle)."""

    def line(self, scope, **kw):
        kw.setdefault('as_of', '1863-07-01/1863-07-03')
        kw.setdefault('basis', 'taken_into_action')
        return ev(field='strength', quote='went into action two hundred and ninety-six strong',
                  value={'low': 296, 'high': 296, 'men': 'not_stated', 'scope': scope}, **kw)

    def test_scope_names_one_day_of_a_range(self):
        self.assertIn('ASOF_WIDE', wcodes(self.line('88th Pennsylvania on 1 July')))

    def test_scope_names_the_second_day(self):
        self.assertIn('ASOF_WIDE', wcodes(self.line('regiment, morning of 2 July')))

    def test_scope_without_a_day_is_fine(self):
        self.assertNotIn('ASOF_WIDE', wcodes(self.line('88th Pennsylvania in the battle')))

    def test_scope_with_two_days_is_fine(self):
        self.assertNotIn('ASOF_WIDE', wcodes(self.line('regiment, 2 and 3 July')))

    def test_scope_with_a_span_end_is_fine(self):
        self.assertNotIn('ASOF_WIDE', wcodes(self.line("regiment, in the battle (Birney's report of 28 June to 3 July)")))

    def test_single_day_as_of_is_fine(self):
        self.assertNotIn('ASOF_WIDE', wcodes(self.line('88th Pennsylvania on 1 July', as_of='1863-07-01')))

    def test_a_day_outside_the_range_is_not_read(self):
        self.assertNotIn('ASOF_WIDE', wcodes(self.line('regiment, the fight of 29 June')))

    def test_waived_with_a_reason(self):
        o = self.line('88th Pennsylvania on 1 July', waive_rules={'ASOF_WIDE': 'the scope names the day of the entry into the fight; the quoted sentence is the summary of the three days and the figure is carried to all three'})
        self.assertNotIn('ASOF_WIDE', final(o)[0])

    def test_a_table_line_is_not_read(self):
        self.assertNotIn('ASOF_WIDE', wcodes(self.line('88th Pennsylvania on 1 July', basis='organization_table')))


class DayRead(unittest.TestCase):
    """Day QC 4 (the day-resolution re-read of 26 groups): rules proposed by the five re-read lanes. A rule is an ERROR only when it fires on no line of the 26 groups (ASOF_REPORT_ARRIVAL);
    since day QC 5 every one of them is an ERROR (RULE_LEVEL is empty): the hits of the 26 groups were read against their sources, fixed or waived with a reason."""

    def rcodes(self, o, entry=REG, **ctx):
        base = {'before': '', 'after': '', 'back': '', 'head': '', 'rpt': '', 'tail': '', 'para_before': ''}
        base.update(ctx)
        return sorted({c for c, _m in RU.line_findings(o, entry, '', ctx=base)})

    # (a) a day cited in the note must be found in the source of the same report
    def test_a_day_cited_by_the_note_alone(self):
        o = ev(as_of='1863-07-03', tier='inferred', quote='Colonel Smith commanded the Fifty-seventh Pennsylvania.', note='The report is of 3 July.')
        self.assertIn('ASOF_SRC_DAY', self.rcodes(o, rpt='Report of the battle of July 2. The brigade lay in the wood.'))

    def test_a_day_cited_by_the_note_and_found_in_the_report(self):
        o = ev(as_of='1863-07-03', tier='inferred', quote='Colonel Smith commanded the Fifty-seventh Pennsylvania.', note='The report is of 3 July.')
        self.assertNotIn('ASOF_SRC_DAY', self.rcodes(o, rpt='On the 3d the brigade lay in the wood.'))

    def test_a_note_that_says_the_passage_gives_no_day(self):
        o = ev(as_of='1863-07-01/1863-07-03', tier='inferred', quote='Colonel Smith commanded the Fifty-seventh Pennsylvania.', note='The quote does not state the day; as_of is the span of the battle, 1 to 3 July 1863.')
        self.assertNotIn('ASOF_SRC_DAY', self.rcodes(o, rpt='The brigade lay in the wood.'))

    def test_a_diary_entry_head_is_a_day_of_the_source(self):
        o = ev(as_of='1863-06-23', tier='inferred', quote='Obtained 503 new arms from Winchester.', note='Kershaw entry for 23 June.')
        self.assertNotIn('ASOF_SRC_DAY', self.rcodes(o, rpt='22d. - Returned to camp.\n\n23d. - Obtained 503 new arms from Winchester.'))

    def test_a_table_line_is_not_read_for_note_days(self):
        o = ev(as_of='1863-07-03', basis='organization_table', quote='Colonel Smith commanded the Fifty-seventh Pennsylvania.', note='The table is of 3 July.')
        self.assertNotIn('ASOF_SRC_DAY', self.rcodes(o, rpt='The brigade lay in the wood.'))

    # (b) an end of the range that no day token supports
    def test_a_range_end_no_day_token_supports(self):
        o = ev(as_of='1863-06-04/1863-07-19', quote='The men of the Fifty-seventh Pennsylvania were barefooted, Colonel Smith.')
        self.assertIn('ASOF_ENDPOINT', self.rcodes(o, rpt='When the division reached Darkesville the men were barefooted.'))

    def test_the_range_ends_named_in_the_report(self):
        o = ev(as_of='1863-06-04/1863-07-19', quote='The men of the Fifty-seventh Pennsylvania were barefooted, Colonel Smith.')
        self.assertNotIn('ASOF_ENDPOINT', self.rcodes(o, rpt='We left camp on June 4 and reached Darkesville on the 19th of July.'))

    def test_a_month_range_named_by_its_month(self):
        o = ev(as_of='1863-06-01/1863-06-30', quote='The men of the Fifty-seventh Pennsylvania were barefooted, Colonel Smith.')
        self.assertNotIn('ASOF_ENDPOINT', self.rcodes(o, rpt='In June the army marched north.'))
        self.assertIn('ASOF_ENDPOINT', self.rcodes(o, rpt='The army marched north.'))

    def test_the_days_of_the_battle_are_not_read(self):
        o = ev(as_of='1863-07-01/1863-07-03', quote='The men of the Fifty-seventh Pennsylvania were barefooted, Colonel Smith.')
        self.assertNotIn('ASOF_ENDPOINT', self.rcodes(o, rpt='The army fought.'))

    # (c) lines quoting the same passage for different units share an as_of
    def sib(self, lid, unit, as_of, offset=100, **kw):
        o = ev(id=lid, unit_id=unit, as_of=as_of, offset=offset, source_id='S', **kw)
        return (lid, o)

    def test_the_same_passage_for_two_units_with_two_days(self):
        out = RU.sibling_findings([self.sib('t:1', 'a', '1863-07-02'), self.sib('t:2', 'b', '1863-07-02'), self.sib('t:3', 'c', '1863-07-01/1863-07-03')])
        self.assertEqual(sorted(out), ['t:3'])

    def test_the_same_passage_with_one_day_is_fine(self):
        self.assertEqual(RU.sibling_findings([self.sib('t:1', 'a', '1863-07-02'), self.sib('t:2', 'b', '1863-07-02')]), {})

    def test_two_units_with_the_same_two_days_are_fine(self):
        L = [self.sib('t:1', 'a', '1863-07-02'), self.sib('t:2', 'a', '1863-07-04'), self.sib('t:3', 'b', '1863-07-02'), self.sib('t:4', 'b', '1863-07-04')]
        self.assertEqual(RU.sibling_findings(L), {})

    def test_other_passages_and_table_rows_are_not_compared(self):
        self.assertEqual(RU.sibling_findings([self.sib('t:1', 'a', '1863-07-02'), self.sib('t:2', 'b', '1863-07-03', offset=500)]), {})
        self.assertEqual(RU.sibling_findings([self.sib('t:1', 'a', '1863-07-02', basis='casualty_return'), self.sib('t:2', 'b', '1863-07-03', basis='casualty_return')]), {})

    # (d) the signature of a report takes the date of the report
    def test_signature_with_the_day_of_the_battle(self):
        o = ev(basis='report_signature', as_of='1863-07-02', quote='W. W. WHITE, Colonel, Commanding Brigade.', value={'name': 'W. W. White', 'rank': 'Colonel', 'order': 1})
        c = self.rcodes(o, rpt='x', head='Headquarters Anderson\'s Brigade, August 8, 1863. Sir: I have the honor to report', tail='W. W. WHITE, Colonel.')
        self.assertIn('ASOF_SIGNATURE', c)

    def test_signature_with_the_date_of_the_report(self):
        o = ev(basis='report_signature', as_of='1863-08-08', quote='W. W. WHITE, Colonel, Commanding Brigade.', value={'name': 'W. W. White', 'rank': 'Colonel', 'order': 1})
        self.assertNotIn('ASOF_SIGNATURE', self.rcodes(o, rpt='x', head='Headquarters Anderson\'s Brigade, August 8, 1863. Sir:'))

    def test_a_report_with_no_legible_dateline_is_not_judged(self):
        o = ev(basis='report_signature', as_of='1863-07-02', quote='W. W. WHITE, Colonel, Commanding Brigade.', value={'name': 'W. W. White', 'rank': 'Colonel', 'order': 1})
        self.assertNotIn('ASOF_SIGNATURE', self.rcodes(o, rpt='x', head='Headquarters Anderson\'s Brigade, August 2;). ]Sf)3.'))
        self.assertNotIn('ASOF_SIGNATURE', self.rcodes(o, rpt='x', head='Headquarters, August 8, 1863.', tail='Camp, August 9, 1863.'))

    # (e) the report states the day the unit entered the field
    def test_the_report_gives_the_arrival_day(self):
        o = ev(field='casualties', basis='report_statement', as_of='1863-07-01/1863-07-03', quote='The battery lost 6 men slightly wounded.',
               value={'killed': {}, 'wounded': {'total': 6}, 'missing': {}, 'total': 6, 'scope': 'battery'})
        c = self.rcodes(o, rpt='The artillery entered the field between 4 and 5 p. m. on the 2d instant. The battery lost 6 men slightly wounded.')
        self.assertIn('ASOF_REPORT_ARRIVAL_OWN', c)
        self.assertNotIn('ASOF_REPORT_ARRIVAL', c)

    def test_the_report_names_the_unit_that_arrived(self):
        o = ev(field='casualties', basis='report_statement', as_of='1863-07-01/1863-07-03', quote='The regiment lost 6 men slightly wounded.',
               value={'killed': {}, 'wounded': {'total': 6}, 'missing': {}, 'total': 6, 'scope': 'regiment'})
        c = self.rcodes(o, rpt='The Fifty-seventh Pennsylvania reached the field at 4 p. m. on the 2d instant. The regiment lost 6 men slightly wounded.')
        self.assertIn('ASOF_REPORT_ARRIVAL', c)
        self.assertNotIn('ASOF_REPORT_ARRIVAL_OWN', c)

    def test_a_field_that_is_not_the_battle_field(self):
        o = ev(field='strength', basis='taken_into_action', as_of='1863-07-01', quote='though numbering only 346 men and 24 officers',
               value={'low': 370, 'high': 370, 'men': 'officers_and_men', 'scope': 'regiment'})
        c = self.rcodes(o, rpt='It was perhaps 4 o\'clock when our brigade reached the margin of the field; on the 2d the line was re-formed.')
        self.assertNotIn('ASOF_REPORT_ARRIVAL_OWN', c)
        self.assertNotIn('ASOF_REPORT_ARRIVAL', c)

    def test_the_range_begins_on_the_day_of_arrival(self):
        o = ev(field='casualties', basis='report_statement', as_of='1863-07-02/1863-07-03', quote='The battery lost 6 men slightly wounded.',
               value={'killed': {}, 'wounded': {'total': 6}, 'missing': {}, 'total': 6, 'scope': 'battery'})
        self.assertNotIn('ASOF_REPORT_ARRIVAL_OWN', self.rcodes(o, rpt='The artillery entered the field between 4 and 5 p. m. on the 2d instant.'))

    def test_two_arrival_days_in_a_report_are_not_judged(self):
        o = ev(field='casualties', basis='report_statement', as_of='1863-07-01/1863-07-03', quote='The battery lost 6 men slightly wounded.',
               value={'killed': {}, 'wounded': {'total': 6}, 'missing': {}, 'total': 6, 'scope': 'battery'})
        self.assertNotIn('ASOF_REPORT_ARRIVAL_OWN', self.rcodes(o, rpt='We arrived on the field on the 1st. The battery arrived on the field on the 2d.'))

    def test_another_units_arrival_is_not_this_units(self):
        o = ev(field='casualties', basis='report_statement', as_of='1863-07-01/1863-07-03', quote='The battery lost 6 men slightly wounded.',
               value={'killed': {}, 'wounded': {'total': 6}, 'missing': {}, 'total': 6, 'scope': 'battery'})
        self.assertNotIn('ASOF_REPORT_ARRIVAL', self.rcodes(o, rpt='General Sykes with the Fifth Corps arrived on the field on the 2d.'))

    def test_the_arrival_rule_is_an_error_for_the_named_unit_and_for_the_own_command(self):
        self.assertEqual(RU.level('ASOF_REPORT_ARRIVAL'), 'error')
        self.assertEqual(RU.level('ASOF_REPORT_ARRIVAL_OWN'), 'error')

    # (f) a waiver that says the day found dates other matter must be true
    def test_the_waiver_says_other_matter_but_the_day_is_in_the_paragraph(self):
        o = ev(as_of='1863-07-01/1863-07-03', quote='The Fifty-seventh Pennsylvania, Colonel Smith, expended 240 rounds in all.',
               waive_rules={'ASOF_REPORT_DAY': 'the sentence names no day and the day the probe found (2 July) dates other matter in the report; the span stays'})
        c = self.rcodes(o, back='The brigade marched at dawn on July 2 and formed in line. ', para_before='The brigade marched at dawn on July 2 and formed in line. ')
        self.assertIn('WAIVER_TRUTH', c)

    def test_the_waiver_says_other_matter_and_the_day_is_in_another_paragraph(self):
        o = ev(as_of='1863-07-01/1863-07-03', quote='The Fifty-seventh Pennsylvania, Colonel Smith, expended 240 rounds in all.',
               waive_rules={'ASOF_REPORT_DAY': 'the sentence names no day and the day the probe found (2 July) dates other matter in the report; the span stays'})
        c = self.rcodes(o, back='The brigade marched at dawn on July 2.\n\nThe ammunition was counted. ', para_before='The ammunition was counted. ')
        self.assertNotIn('WAIVER_TRUTH', c)

    # (g) one day inside the return period, carried by a FIGURE_DISAGREE waiver
    def test_component_of_the_return_carried_by_a_waiver(self):
        a = cas('t:0001', 30, as_of='1863-07-02', period='1863-07-02', waive_rules={'FIGURE_DISAGREE': 'the report counts the one day of the fight, the return the three days of the battle'})
        b = cas('t:0002', 60, as_of='1863-07-01/1863-07-03', period='1863-07-01/1863-07-03')
        self.assertEqual(sorted(RU.component_clash([a, b])), ['t:0001'])

    def test_a_pair_with_no_waiver_is_left_to_the_other_rules(self):
        a = cas('t:0001', 30, as_of='1863-07-02', period='1863-07-02')
        b = cas('t:0002', 60, as_of='1863-07-01/1863-07-03', period='1863-07-01/1863-07-03')
        self.assertEqual(RU.component_clash([a, b]), {})

    # (h) a span word that counts the days between two events is not a span of the as_of
    def test_two_days_before_an_event_is_not_a_span(self):
        o = ev(as_of='1863-07-02', quote='He rejoined the Fifty-seventh Pennsylvania, Colonel Smith, but two days before the battle and took command.', note='The day is 2 July.')
        self.assertNotIn('ASOF_NARROW', codes(o))

    def test_two_days_after_and_ago_are_not_spans(self):
        for ph in ('three days after the fight', 'two days ago', 'four days earlier'):
            o = ev(as_of='1863-07-02', quote='Colonel Smith took command of the Fifty-seventh Pennsylvania %s.' % ph, note='The day is 2 July.')
            self.assertNotIn('ASOF_NARROW', codes(o), ph)

    def test_a_real_span_still_flags(self):
        o = ev(as_of='1863-07-02', quote='For two days the Fifty-seventh Pennsylvania, Colonel Smith, held the hill.', note='The day is 2 July.')
        self.assertIn('ASOF_NARROW', codes(o))

    # (i) corps that were not on the field on 1 July
    def cd(self, uid, as_of, **kw):
        o = ev(unit_id=uid, field='strength', basis='taken_into_action', as_of=as_of, tier='inferred', value={'low': 100, 'high': 100, 'men': 'not_stated'}, **kw)
        return ('t:0001', o)

    def test_second_corps_unit_starting_on_1_july(self):
        L = [self.cd('us-2c-1d-cross-5nh', '1863-07-01/1863-07-03', quote='At Gettysburg it lost 80 out of 177 engaged.', note='The quote does not state the day; the span of the battle.')]
        self.assertEqual(sorted(RU.corps_day1_findings(L)), ['t:0001'])

    def test_a_stated_reason_clears_it(self):
        L = [self.cd('us-2c-1d-cross-5nh', '1863-07-01/1863-07-03', quote='At Gettysburg it lost 80 out of 177 engaged.', note='The brigade reached the field on the evening of 1 July (the address).')]
        self.assertEqual(RU.corps_day1_findings(L), {})
        L = [self.cd('us-2c-1d-cross-5nh', '1863-07-01', quote='On the 1st of July the regiment marched to Gettysburg.')]
        self.assertEqual(RU.corps_day1_findings(L), {})

    def test_other_corps_and_other_days_are_not_read(self):
        self.assertEqual(RU.corps_day1_findings([self.cd('us-1c-1d-cutler-56pa', '1863-07-01/1863-07-03', note='x')]), {})
        self.assertEqual(RU.corps_day1_findings([self.cd('us-2c-1d-cross-5nh', '1863-07-02/1863-07-03', note='x')]), {})

    def test_table_rows_are_not_read(self):
        o = self.cd('us-5c-1d-tilton-18ma', '1863-07-01/1863-07-04', note='x')[1]
        o['basis'] = 'organization_table'
        self.assertEqual(RU.corps_day1_findings([('t:0001', o)]), {})

    # (j) a muster or roll count and an estimate of the same day are not rivals: already so, kept so
    def test_muster_and_estimate_are_not_rivals(self):
        a = ev(id='t:0001', field='strength', basis='muster_or_roll', as_of='1863-07-02', value={'low': 833, 'high': 833, 'men': 'not_stated', 'scope': 'regiment'})
        b = ev(id='t:0002', field='strength', basis='estimate_in_report', as_of='1863-07-02', value={'low': 1000, 'high': 1000, 'men': 'not_stated', 'scope': 'regiment'})
        self.assertNotEqual(C.identity(a), C.identity(b))
        self.assertEqual(RU.disagreements([('t:0001', a), ('t:0002', b)], set()), {})

    # (k) guns: the piece count is the quantity; it stays out of the identity (two counts of one battery on one day are a conflict to carry)
    def test_two_gun_counts_of_one_battery_on_one_day_still_collide(self):
        a = gun_line('t:0001', 4)[1]
        b = gun_line('t:0002', 6)[1]
        self.assertEqual(C.identity(a), C.identity(b))

    # the levels and the checker
    def test_levels(self):
        self.assertEqual(RU.RULE_LEVEL, {})
        for c in ('ASOF_REPORT_ARRIVAL', 'ASOF_REPORT_ARRIVAL_OWN', 'ASOF_SRC_DAY', 'ASOF_ENDPOINT', 'ASOF_SIGNATURE', 'ASOF_SIBLING', 'ASOF_CORPS_DAY1', 'COMPONENT_CLASH', 'WAIVER_TRUTH'):
            self.assertEqual(RU.level(c), 'error', c)
        self.assertEqual(RU.level('ASOF_NARROW'), 'error')

    def test_quote_context_carries_the_report_the_tail_and_the_paragraph(self):
        raw = 'HEAD July 2.\n\n' + 'x' * 30 + '\n\nPARA before. QUOTE tail ' + 'y' * 50 + '\n\nSigned, August 8, 1863.'

        class Src:
            def __init__(self):
                self.raw = raw

            def record_at(self, off):
                return 'R1', 0, len(raw)
        start = raw.index('QUOTE')
        ctx = C.quote_context(Src(), start, start + 5)
        self.assertIn('Signed, August 8, 1863.', ctx['tail'])
        self.assertEqual(ctx['para_before'], 'PARA before. ')
        self.assertTrue(ctx['rpt'].startswith('HEAD') and 'QUOTE' in ctx['rpt'])

    def test_a_day_read_rule_rejects_the_line_and_a_waiver_keeps_it(self):
        with open(os.path.join(K.EV, 'examples.jsonl'), encoding='utf-8') as f:
            ex = {o['id']: o for o in map(json.loads, (l for l in f if l.strip()))}
        o = copy.deepcopy(ex['examples:0002'])
        o['as_of'] = '1863-06-28'
        o.pop('waive_rules', None)
        o['note'] = 'The day is 28 June 1863, a day the report does not name.'
        p = os.path.join(TMP, 'dayread.jsonl')
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(o, ensure_ascii=False) + '\n')
        R = C.check_group('examples', p, any_unit=True, strict=True)
        self.assertIn('ASOF_SRC_DAY', {e['code'] for e in R.errors})
        self.assertNotIn('ASOF_SRC_DAY', {w['code'] for w in R.warnings})
        self.assertIn(o['id'], R.rejected)
        o['waive_rules'] = {'ASOF_SRC_DAY': 'The day 28 June 1863 is computed from the sequence of the report, no token of it stands in the passage.'}
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(o, ensure_ascii=False) + '\n')
        R = C.check_group('examples', p, any_unit=True, strict=True)
        self.assertNotIn('ASOF_SRC_DAY', {e['code'] for e in R.errors})
        self.assertIn('RULE_WAIVED', {w['code'] for w in R.warnings})
        self.assertNotIn(o['id'], R.rejected)



class QC11(unittest.TestCase):
    """QC 11 pattern sweeps: SAME_PASSAGE_ASOF, NOTE_ASOF_STALE, COMPUTED_BOUND, ENGAGED_YES_UNSUPPORTED, GIVEN_NAME_UNPRINTED and the two comparisons of the conflict check."""

    # --- SAME_PASSAGE_ASOF: one text, one offset, one field, any group
    def _passage(self, unit, asof, lid, offset=588602, field='dress', kit='shoes', **kw):
        o = ev(id=lid, unit_id=unit, field=field, kit_field=kit, as_of=asof, offset=offset, source_id=kw.pop('source_id', 'S'), value={'items': []}, **kw)
        return (lid, o)

    def test_same_text_under_two_source_ids_with_two_windows(self):
        # the Early shoe sentence: cs-early called the text cs-early:0131, cs-johnson called it cs-johnson:0148; one file, one offset
        mine = [self._passage('a', '1863-06-01/1863-06-30', 'g:0001', source_id='g:0148')]
        others = [('h', 'h:0001', self._passage('b', '1863-06-04/1863-06-11', 'h:0001', source_id='h:0131')[1], 'tmp/early.txt')]
        got = RU.same_passage_findings(mine, {'g:0148': 'tmp/early.txt'}, others)
        self.assertEqual(list(got), ['g:0001'])

    def test_same_text_with_one_window_is_fine(self):
        mine = [self._passage('a', '1863-06-04/1863-06-11', 'g:0001', source_id='g:0148')]
        others = [('h', 'h:0001', self._passage('b', '1863-06-04/1863-06-11', 'h:0001', source_id='h:0131')[1], 'tmp/early.txt')]
        self.assertEqual(RU.same_passage_findings(mine, {'g:0148': 'tmp/early.txt'}, others), {})

    def test_other_offsets_other_fields_and_other_texts_are_not_compared(self):
        mine = [self._passage('a', '1863-06-01/1863-06-30', 'g:0001', source_id='g:0148')]
        others = [('h', 'h:0001', self._passage('b', '1863-06-04/1863-06-11', 'h:0001', offset=1, source_id='h:0131')[1], 'tmp/early.txt'),
                  ('h', 'h:0002', self._passage('b', '1863-06-04/1863-06-11', 'h:0002', field='arms', kit='weapon', source_id='h:0131')[1], 'tmp/early.txt'),
                  ('h', 'h:0003', self._passage('b', '1863-06-04/1863-06-11', 'h:0003', source_id='h:0131')[1], 'tmp/other.txt')]
        self.assertEqual(RU.same_passage_findings(mine, {'g:0148': 'tmp/early.txt'}, others), {})

    def test_table_rows_are_not_compared(self):
        mine = [self._passage('a', '1863-07-01/1863-07-03', 'g:0001', basis='organization_table')]
        others = [('h', 'h:0001', self._passage('b', '1863-07-02/1863-07-03', 'h:0001', basis='organization_table')[1], 'tmp/early.txt')]
        self.assertEqual(RU.same_passage_findings(mine, {'S': 'tmp/early.txt'}, others), {})

    # --- NOTE_ASOF_STALE
    def test_stale_as_of_sentence_in_the_note(self):
        o = ev(as_of='1863-07-02/1863-07-03', note='The quote does not state the day; as_of is the span of the battle, 1 to 3 July 1863. as_of is 2 to 3 July 1863 (was 1 to 3 July): arrival.')
        self.assertEqual(list(RU.note_stale_findings([('t:0001', o)])), ['t:0001'])

    def test_stale_as_of_sentence_in_a_waiver_and_a_single_day(self):
        o = ev(as_of='1863-07-01/1863-07-04', waive_rules={'ASOF_REPORT_DAY': 'the sentence names no day, so as_of stays the span 1 to 2 July, the days the text supports.'})
        self.assertEqual(list(RU.note_stale_findings([('t:0001', o)])), ['t:0001'])
        o = ev(as_of='1863-07-03', note='as_of is 2 July 1863 because the report says so.')
        self.assertEqual(list(RU.note_stale_findings([('t:0001', o)])), ['t:0001'])

    def test_history_in_parentheses_and_matching_statements_are_not_read(self):
        o = ev(as_of='1863-07-02/1863-07-03', note='as_of is 2 to 3 July 1863 (was 1 to 3 July): the corps reached the field on 2 July; as_of was 1863-07-01/1863-07-03 before.')
        self.assertEqual(RU.note_stale_findings([('t:0001', o)]), {})
        o = ev(as_of='1863-06-12/1863-07-22', note='as_of is 12 June to 22 July 1863.')
        self.assertEqual(RU.note_stale_findings([('t:0001', o)]), {})

    def test_stale_period_sentence_of_a_distinct_basis(self):
        o = ev(as_of='1863-07-02/1863-07-03', distinct_basis='as_of and period are 1 to 3 July 1863 here, so the figures differ.')
        self.assertEqual(list(RU.note_stale_findings([('t:0001', o)])), ['t:0001'])

    # --- COMPUTED_BOUND
    def test_documented_line_with_a_bound_from_another_source(self):
        for text in ("the days 27 to 30 June come from other sources, as the note says", "The end 30 June 1863 is the month edge", "the day is read from the next sentence", "is the last day it can have been in force",
                     "the start is the day Ewell's report gives, a different source"):
            o = ev(note=text)
            self.assertEqual(list(RU.computed_bound_findings([('t:0001', o)])), ['t:0001'], text)

    def test_inferred_line_table_row_and_internal_count_are_fine(self):
        self.assertEqual(RU.computed_bound_findings([('t:0001', ev(tier='inferred', note='The end 30 June is the month edge.'))]), {})
        self.assertEqual(RU.computed_bound_findings([('t:0001', ev(basis='organization_table', note='the month edge'))]), {})
        self.assertEqual(RU.computed_bound_findings([('t:0001', ev(note="the report says 'of yesterday', so the day is counted from its dateline"))]), {})

    # --- ENGAGED_YES_UNSUPPORTED
    def _roster(self, engaged, quote, **kw):
        return ev(field='roster', unit_id='u', value={'designation': '149th Pennsylvania', 'kind': 'regiment', 'engaged': engaged}, quote=quote, **kw)

    def test_yes_on_a_commander_row_is_unsupported(self):
        o = self._roster('yes', '149th Pennsylvania: Lieut. Col. Walton Dwight Capt. James Glenn.')
        self.assertEqual(list(RU.engaged_findings([('t:0001', o)])), ['t:0001'])

    def test_yes_with_a_statement_or_not_stated_is_fine(self):
        self.assertEqual(RU.engaged_findings([('t:0001', self._roster('yes', 'The 149th Pennsylvania was engaged on the 1st and lost 336 killed and wounded.'))]), {})
        self.assertEqual(RU.engaged_findings([('t:0001', self._roster('yes', '149th Pennsylvania: Lieut. Col. Walton Dwight.', anchor=[{'text': 'The regiment fought on Seminary Ridge', 'offset': 5}]))]), {})
        self.assertEqual(RU.engaged_findings([('t:0001', self._roster('not_stated', '149th Pennsylvania: Lieut. Col. Walton Dwight.'))]), {})

    # --- GIVEN_NAME_UNPRINTED
    def _name(self, name, quote):
        return ev(quote=quote, value={'name': name, 'rank': 'Brigadier General', 'order': 1})

    def test_a_given_name_the_text_does_not_print(self):
        nt = 'Law\'s Brigade. Brig. Gen. E. M. Law. Hood moved on General Law. Lieut. Col. Jones.'
        got = RU.given_name_findings(self._name('Evander M. Law', 'Brig. Gen. E. M. Law.'), '', {'ntext': nt})
        self.assertEqual([c for c, _m in got], ['GIVEN_NAME_UNPRINTED'])

    def test_a_given_name_the_quote_or_the_text_prints_is_fine(self):
        nt = 'Col. Walton Dwight. Capt. James Glenn. In the Index: John B. Gordon, Brig. Gen.'
        self.assertEqual(RU.given_name_findings(self._name('John B. Gordon', 'Brig. Gen. J. B. Gordon.'), '', {'ntext': nt}), [])
        self.assertEqual(RU.given_name_findings(self._name('Walton Dwight', 'Col. Walton Dwight.'), '', {'ntext': 'x'}), [])
        self.assertEqual(RU.given_name_findings(self._name('E. M. Law', 'Brig. Gen. E. M. Law.'), '', {'ntext': 'x'}), [])        # initials are the printed form
        self.assertEqual(RU.given_name_findings(self._name('William Colvill, jr.', 'Col. WiUiam ColviU, jr.'), '', {'ntext': 'x'}), [])       # OCR spelling counts

    # --- the conflict check: not_stated engagement and a breakdown are no rival values
    def _members(self, *vals, field='roster'):
        return [('t:%04d' % i, {'field': field, 'value': v}) for i, v in enumerate(vals, 1)]

    def test_roster_not_stated_is_no_rival_of_yes(self):
        a = {'designation': 'X', 'kind': 'company', 'place': 'P', 'engaged': 'not_stated', 'detail': 'one'}
        b = {'designation': 'X', 'kind': 'company', 'place': 'P', 'engaged': 'yes', 'detail': 'two'}
        self.assertFalse(C.values_differ(self._members(a, b)))
        c = dict(b, engaged='no')
        self.assertTrue(C.values_differ(self._members(b, c)))
        self.assertTrue(C.values_differ(self._members(a, dict(b, place='Q'))))

    def test_strength_breakdown_is_detail_not_a_second_figure(self):
        a = {'low': 104, 'high': 104, 'men': 'officers_and_men', 'scope': 'battery'}
        b = dict(a, officers=4)
        self.assertFalse(C.values_differ(self._members(a, b, field='strength')))
        self.assertTrue(C.values_differ(self._members(a, dict(b, high=105), field='strength')))

if __name__ == '__main__':
    unittest.main()
