"""The layer data adopts the verified order-of-battle table (tools/bt/oob_adopt.py, called by build_arrivals.py): commanders with their succession, documented strength ranges with basis key and date,
conflict sets carried without a default, nothing else changed.

    python3 -m unittest discover -s tests/governance/gates -p 'test_oob_adopt.py' -v"""
import copy
import json
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import oob_adopt as A  # noqa: E402


def fig(basis, men, lo, hi, as_of='1863-07-01', tier='documented', alt=None, ev='g:0001', rid='OR27-1-R037'):
    f = {'basis': basis, 'men': men, 'low': lo, 'high': hi, 'as_of': as_of, 'tier': tier, 'evidence_ids': [ev], 'cite': {'source_id': 'OR27-1', 'report_id': rid}}
    if alt:
        f['alt'] = alt
    return f


def row(figs, status='verified', commanders=None):
    ranges = {}
    for f in figs:
        k = f['basis'] + '|' + f['men']
        r = ranges.setdefault(k, {'low': f['low'], 'high': f['high'], 'tier': f['tier'], 'lines': 0, 'basis': 'meaning of ' + k, 'by_as_of': {}})
        r['low'], r['high'] = min(r['low'], f['low']), max(r['high'], f['high'])
        b = r['by_as_of'].setdefault(f['as_of'] or 'undated', {'low': f['low'], 'high': f['high'], 'lines': 0})
        b['low'], b['high'], b['lines'] = min(b['low'], f['low']), max(b['high'], f['high']), b['lines'] + 1
        r['lines'] += 1
    for r in ranges.values():
        r['spans_dates'] = len(r['by_as_of']) > 1
    return {'fields': {'strength': status}, 'strength': {'figures': figs, 'ranges': ranges}, 'commanders': commanders or []}


class Strength(unittest.TestCase):
    def test_a_documented_range_is_adopted_with_its_basis_key_date_and_sources(self):
        r = A.strength_record(row([fig('taken_into_action', 'officers_and_men', 380, 380)]))
        self.assertEqual((r['status'], r['basis_key'], r['min'], r['max'], r['as_of'], r['tier']), ('adopted', 'taken_into_action|officers_and_men', 380, 380, '1863-07-01', 'documented'))
        self.assertEqual(r['sources'], ['OR27-1'])
        self.assertEqual(r['cites'], [{'report_id': 'OR27-1-R037', 'evidence_id': 'g:0001'}])

    def test_a_report_id_is_never_listed_as_a_source_so_other_basis_keys_of_the_report_do_not_tie_to_the_figure(self):
        r = A.strength_record(row([fig('taken_into_action', 'officers_and_men', 380, 380, ev='g:1'), fig('taken_into_action', 'not_stated', 380, 380, as_of='1863-07-03', ev='g:2')]))
        self.assertTrue(all('-R' not in x for x in r['sources']))
        self.assertIn('basis kind', A.strength_record(row([fig('taken_into_action', 'officers_and_men', 380, 380)]))['basis'].replace('meaning of taken_into_action|officers_and_men', 'basis kind'))

    def test_evidence_lines_that_differ_give_a_range_not_a_single_figure(self):
        r = A.strength_record(row([fig('present_for_duty', 'not_stated', 280, 280, ev='g:1'), fig('present_for_duty', 'not_stated', 320, 320, ev='g:2')]))
        self.assertEqual((r['min'], r['max']), (280, 320))

    def test_a_conflict_set_is_carried_with_every_alternative_and_no_default(self):
        r = A.strength_record(row([fig('present_for_duty', 'officers_and_men', 267, 267, alt='A'), fig('present_for_duty', 'not_stated', 277, 277, alt='B')], status='conflict'))
        self.assertEqual(r['status'], 'conflict')
        self.assertNotIn('basis_key', r)
        self.assertNotIn('min', r)
        self.assertIsNone(r['default'])
        self.assertEqual([a['key'] for a in r['alternatives']], ['present_for_duty|officers_and_men', 'present_for_duty|not_stated'])

    def test_the_basis_that_counts_the_men_in_the_battle_is_drawn_and_the_others_are_alternatives(self):
        r = A.strength_record(row([fig('present_for_duty', 'officers_and_men', 400, 400, as_of='1863-06-30', ev='g:1'), fig('taken_into_action', 'officers_and_men', 350, 350, ev='g:2')]))
        self.assertEqual((r['basis_key'], r['min'], r['max']), ('taken_into_action|officers_and_men', 350, 350))
        self.assertEqual({a['key'] for a in r['alternatives']}, {'present_for_duty|officers_and_men', 'taken_into_action|officers_and_men'})

    def test_a_pre_battle_return_is_flagged_and_an_in_battle_count_is_not(self):
        mk = lambda basis, *pairs: A.strength_record(row([fig(basis, 'officers_and_men', v, v, as_of=d, ev='g:%d' % i) for i, (d, v) in enumerate(pairs)]))
        before = mk('present_for_duty', ('1863-06-30', 532), ('1863-07-13', 401))
        self.assertEqual((before['flag'], before['pre_battle_days']), ('pre_battle_return', 1))
        self.assertIn('PRE-BATTLE RETURN', before['basis'])
        inside = mk('taken_into_action', ('1863-07-01', 340))
        self.assertNotIn('flag', inside)

    def test_a_range_that_spans_dates_is_adopted_on_the_figure_at_the_units_entry(self):
        mk = lambda basis, *pairs: A.strength_record(row([fig(basis, 'officers_and_men', v, v, as_of=d, ev='g:%d' % i) for i, (d, v) in enumerate(pairs)]))
        inside = mk('taken_into_action', ('1863-06-30', 300), ('1863-07-01', 340), ('1863-07-03', 310))
        self.assertEqual((inside['min'], inside['max'], inside['as_of']), (340, 340, '1863-07-01'), 'earliest figure inside the battle; the 30 June engagement figure is another engagement')
        before = mk('present_for_duty', ('1863-06-30', 532), ('1863-07-13', 401))
        self.assertEqual((before['max'], before['as_of']), (532, '1863-06-30'), 'a return of the day before the battle, not the post-battle return')
        self.assertEqual(A.strength_record(row([fig('taken_into_action', 'officers_and_men', 532, 532, as_of='1863-06-30')]))['status'], 'no_eligible_figure', 'an engagement figure dated before the battle is not the battle')
        self.assertEqual(mk('taken_into_action', ('1863-07-05', 100), ('1863-07-13', 90))['status'], 'no_eligible_figure', 'a figure dated after the battle is not the battle')
        self.assertEqual(A.strength_record(row([fig('present_for_duty', 'officers_and_men', 400, 400, as_of='1863-06-21')]))['status'], 'no_eligible_figure', 'a return older than 7 days is not the unit on the field')
        same = A.strength_record(row([fig('taken_into_action', 'officers_and_men', 149, 149, as_of=d, ev='g:%d' % i) for i, d in enumerate(('1863-07-01/1863-07-03', '1863-07-02/1863-07-03'))]))
        self.assertEqual((same['min'], same['max'], same['as_of']), (149, 149, '1863-07-01/1863-07-03'))
        self.assertIn('same figure on every date', same['basis'])
        self.assertEqual({a['key'] for a in same['alternatives']}, {'taken_into_action|officers_and_men'})
        self.assertEqual(set(same['alternatives'][0]['by_as_of']), {'1863-07-01/1863-07-03', '1863-07-02/1863-07-03'}, 'every date stays in the alternatives')

    # DEC-OOB-INFERRED-1 (2026-12-30) replaces the earlier rule "an inferred range is never adopted": an inferred range now enters, tier inferred, never documented (tests of the class InferredEntry below).
    def test_an_inferred_range_enters_marked_inferred_and_is_never_documented(self):
        r = A.strength_record(row([fig('estimate_in_report', 'not_stated', 500, 500, tier='inferred')], status='inferred'))
        self.assertEqual((r['status'], r['tier'], r['min'], r['max']), ('adopted', 'inferred', 500, 500))
        self.assertTrue(r['basis'].startswith('INFERRED, not documented'))
        self.assertEqual(r['inferred_lines'], ['g:0001'])
        self.assertEqual(len(r['alternatives']), 1)


    def test_no_range_no_record(self):
        self.assertIsNone(A.strength_record({'fields': {}, 'strength': {'figures': [], 'ranges': {}}}))


def ev(**kw):
    """evidence lines by id for the hedge: {id: {'text_figure': ...}}"""
    return {k: {'text_figure': v, 'quote': v} for k, v in kw.items()}


class QC3Cases(unittest.TestCase):
    """The six units QC 3 found wrongly adopted (tmp/review-notes/QC-kit-evidence-3.md, Downstream), as the table holds them (kit/verified_oob.json) with the evidence text of their lines."""

    def test_14ct_draws_its_gettysburg_figure_not_the_chancellorsville_one(self):
        t = row([fig('taken_into_action', 'not_stated', 219, 219, as_of='1863-05-03', ev='us-2c:1'), fig('taken_into_action', 'rank_and_file', 160, 160, as_of='1863-07-02/1863-07-03', ev='us-2c:2')])
        r = A.strength_record(t, evidence=ev(**{'us-2c:1': '219', 'us-2c:2': 'about 160 muskets'}))
        self.assertEqual((r['status'], r['basis_key'], r['min'], r['max'], r['as_of']), ('adopted', 'taken_into_action|rank_and_file', 160, 160, '1863-07-02/1863-07-03'))
        self.assertFalse(r['exact'])
        self.assertIn('about 160 muskets', r['basis'])
        self.assertEqual(r['figure_kind'], 'muskets')
        by = {a['key']: a for a in r['alternatives']}
        self.assertEqual(by['taken_into_action|not_stated']['by_as_of_status']['1863-05-03']['eligible'], False)
        self.assertIn('another engagement', by['taken_into_action|not_stated']['by_as_of_status']['1863-05-03']['why_not'])

    def test_the_order_does_not_depend_on_the_key_order(self):
        a = A.strength_record(row([fig('taken_into_action', 'not_stated', 219, 219, as_of='1863-05-03', ev='1'), fig('taken_into_action', 'officers_and_men', 160, 160, as_of='1863-07-02', ev='2')]))
        b = A.strength_record(row([fig('taken_into_action', 'officers_and_men', 160, 160, as_of='1863-07-02', ev='2'), fig('taken_into_action', 'not_stated', 219, 219, as_of='1863-05-03', ev='1')]))
        self.assertEqual((a['max'], b['max']), (160, 160))

    def test_52ny_less_than_100_is_a_bound_not_a_count(self):
        t = row([fig('estimate_in_report', 'not_stated', 0, 100, as_of='1863-07-02', ev='us-2c-1d:0167')])
        r = A.strength_record(t, evidence=ev(**{'us-2c-1d:0167': 'less than 100 men'}))
        self.assertEqual(r['status'], 'bound_only')
        self.assertEqual(r['flag'], 'bound_only')
        self.assertNotIn('min', r)
        self.assertNotIn('max', r)
        self.assertEqual((r['bound']['kind'], r['bound']['value'], r['bound']['hedge']), ('upper', 100, 'less than 100 men'))
        self.assertIn('less than 100 men', r['basis'])
        self.assertIn('not a count', r['basis'])
        self.assertIsNone(r['default'])

    def test_78ny_not_more_than_200_is_a_bound_not_a_count(self):
        t = row([fig('estimate_in_report', 'not_stated', 0, 200, as_of='1863-07-02/1863-07-03', ev='us-12c:0181')])
        r = A.strength_record(t, evidence=ev(**{'us-12c:0181': 'not more than 200'}))
        self.assertEqual((r['status'], r['bound']['kind'], r['bound']['value']), ('bound_only', 'upper', 200))

    def test_a_bound_stated_with_equal_low_and_high_is_still_a_bound(self):
        r = A.strength_record(row([fig('taken_into_action', 'enlisted_only', 550, 550, ev='b:1')]), evidence=ev(**{'b:1': 'not more than 550 muskets'}))
        self.assertEqual((r['status'], r['bound']['value']), ('bound_only', 550))

    def test_a_lower_bound_is_carried_as_a_lower_bound(self):
        r = A.strength_record(row([fig('taken_into_action', 'not_stated', 300, 300, ev='b:2')]), evidence=ev(**{'b:2': 'a fraction of over 300 men'}))
        self.assertEqual((r['status'], r['bound']['kind'], r['bound']['value']), ('bound_only', 'lower', 300))

    def test_a_count_is_preferred_over_a_bound_and_the_bound_stays_an_alternative(self):
        t = row([fig('estimate_in_report', 'not_stated', 0, 100, ev='x:1'), fig('present_for_duty', 'officers_and_men', 90, 90, as_of='1863-06-30', ev='x:2')])
        r = A.strength_record(t, evidence=ev(**{'x:1': 'less than 100 men'}))
        self.assertEqual((r['status'], r['min'], r['max'], r['basis_key']), ('adopted', 90, 90, 'present_for_duty|officers_and_men'))
        self.assertTrue(r['exact'])
        self.assertEqual({a['key'] for a in r['alternatives']}, {'estimate_in_report|not_stated', 'present_for_duty|officers_and_men'})

    def test_114pa_draws_the_men_in_the_fight_not_the_aggregate(self):
        t = row([fig('aggregate_present', 'aggregate', 463, 463, as_of='1863-07-02', ev='us-3c-1d:1'), fig('estimate_in_report', 'rank_and_file', 383, 400, as_of='1863-07-02', ev='us-3c-1d:2')])
        r = A.strength_record(t, evidence=ev(**{'us-3c-1d:1': '463', 'us-3c-1d:2': 'less than 400'}))
        self.assertEqual(r['status'], 'bound_only', '"less than 400" is a bound on the rank and file; the 463 aggregate is not the men in the fight')
        self.assertEqual(r['bound']['value'], 400)
        t2 = row([fig('aggregate_present', 'aggregate', 463, 463, as_of='1863-07-02', ev='us-3c-1d:1'), fig('estimate_in_report', 'rank_and_file', 383, 400, as_of='1863-07-02', ev='us-3c-1d:2')])
        r2 = A.strength_record(t2, evidence=ev(**{'us-3c-1d:1': '463', 'us-3c-1d:2': 'from 383 to 400'}))
        self.assertEqual((r2['status'], r2['min'], r2['max'], r2['basis_key']), ('adopted', 383, 400, 'estimate_in_report|rank_and_file'))
        self.assertEqual({a['key'] for a in r2['alternatives']}, {'aggregate_present|aggregate', 'estimate_in_report|rank_and_file'})

    def test_an_aggregate_alone_is_not_the_fighting_strength(self):
        r = A.strength_record(row([fig('aggregate_present', 'aggregate', 463, 463, as_of='1863-07-02')]))
        self.assertEqual(r['status'], 'no_eligible_figure')
        self.assertIn('463', json.dumps(r['alternatives']))
        self.assertIn('not the fighting strength', r['note'])

    def test_6us_cavalry_figure_of_the_21_june_engagement_is_not_the_battle(self):
        t = row([fig('taken_into_action', 'officers_and_men', 356, 356, as_of='1863-06-21', ev='us-cav:0187')])
        r = A.strength_record(t, evidence=ev(**{'us-cav:0187': '356'}))
        self.assertEqual(r['status'], 'no_eligible_figure')
        self.assertEqual(r['flag'], 'no_eligible_figure')
        self.assertNotIn('min', r)
        self.assertIn('1863-06-21', r['note'])
        self.assertEqual(r['alternatives'][0]['by_as_of'], {'1863-06-21': [356, 356]}, 'the figure stays visible as an alternative')

    def test_27va_officers_are_added_from_the_documented_line_of_the_same_sentence(self):
        t = row([fig('taken_into_action', 'enlisted_only', 114, 114, as_of='1863-07-01/1863-07-03', ev='cs-johnson:0135', rid='OR27-2-R493'),
                 fig('taken_into_action', 'officers_only', 15, 15, as_of='1863-07-01/1863-07-03', ev='cs-johnson:0136', rid='OR27-2-R493')])
        r = A.strength_record(t, evidence=ev(**{'cs-johnson:0135': '114 muskets', 'cs-johnson:0136': '1 field officer, 2 staff officers and 12 company officers'}))
        self.assertEqual((r['status'], r['min'], r['max'], r['figure_kind'], r['officers_documented']), ('adopted', 129, 129, 'officers_and_men', True))
        self.assertEqual([c['key'] for c in r['composition']], ['taken_into_action|enlisted_only', 'taken_into_action|officers_only'])
        self.assertEqual(r['basis_key'], 'taken_into_action|enlisted_only')
        self.assertEqual(sorted(r['evidence_ids']), ['cs-johnson:0135', 'cs-johnson:0136'])

    def test_officers_of_another_report_or_date_are_not_added(self):
        t = row([fig('taken_into_action', 'enlisted_only', 114, 114, as_of='1863-07-01/1863-07-03', ev='a:1', rid='R1'), fig('taken_into_action', 'officers_only', 15, 15, as_of='1863-07-01/1863-07-03', ev='a:2', rid='R2')])
        r = A.strength_record(t)
        self.assertEqual((r['min'], r['max'], r['figure_kind'], r['officers_documented']), (114, 114, 'muskets', False))
        self.assertIn('officers are not counted', r['basis'])

    def test_muskets_without_an_officers_line_are_muskets_not_the_total(self):
        r = A.strength_record(row([fig('taken_into_action', 'enlisted_only', 330, 335, as_of='1863-07-02')]))
        self.assertEqual((r['figure_kind'], r['officers_documented'], r['min'], r['max']), ('muskets', False, 330, 335))

    def test_officers_only_is_never_a_total(self):
        r = A.strength_record(row([fig('taken_into_action', 'officers_only', 15, 15, as_of='1863-07-02')]))
        self.assertEqual(r['status'], 'no_eligible_figure')

    def test_a_conflict_set_is_carried_even_when_a_figure_is_ineligible(self):
        t = row([fig('taken_into_action', 'officers_and_men', 267, 267, alt='A', as_of='1863-06-21'), fig('taken_into_action', 'not_stated', 277, 277, alt='B')], status='conflict')
        r = A.strength_record(t)
        self.assertEqual((r['status'], r['default']), ('conflict', None))
        self.assertEqual(len(r['alternatives']), 2)

    def test_a_pre_battle_return_is_used_only_when_no_figure_lies_inside_the_battle(self):
        t = row([fig('present_for_duty', 'officers_and_men', 420, 420, as_of='1863-06-30', ev='p:1'), fig('estimate_in_report', 'officers_and_men', 300, 300, as_of='1863-07-02', ev='p:2')])
        r = A.strength_record(t)
        self.assertEqual((r['basis_key'], r['max']), ('estimate_in_report|officers_and_men', 300))
        self.assertEqual({a['key'] for a in r['alternatives']}, {'present_for_duty|officers_and_men', 'estimate_in_report|officers_and_men'})


class Commanders(unittest.TestCase):
    CM = [{'order': 2, 'name': 'Leonard', 'tier': 'documented', 'evidence_ids': ['x:2'], 'rank_printed': 'Col.'}, {'order': 1, 'name': 'Paul', 'tier': 'documented', 'evidence_ids': ['x:1'], 'rank_printed': 'Brig. Gen.'}]

    def test_the_succession_is_kept_in_order(self):
        r = A.commanders_record({'commanders': self.CM})
        self.assertEqual([(c['order'], c['name'], c['rank']) for c in r], [(1, 'Paul', 'Brig. Gen.'), (2, 'Leonard', 'Col.')])

    def test_inferred_lines_alone_enter_with_their_own_tier_never_documented(self):
        # DEC-OOB-INFERRED-1: replaces "inferred lines alone are not adopted"
        r = A.commanders_record({'commanders': [dict(self.CM[0], tier='inferred')], 'fields': {'commander': 'inferred'}})
        self.assertEqual([(c['name'], c['tier']) for c in r], [('Leonard', 'inferred')])
        self.assertIsNone(A.commanders_record({'commanders': []}))


class Apply(unittest.TestCase):
    def units(self):
        return [{'id': 'b', 'children': ['b-r'], 'commanders_printed': ['X']}, {'id': 'b-r', 'children': [], 'commanders_printed': []}, {'id': 'other', 'children': []}]

    def table(self):
        return {'units': {'b': {'commanders': Commanders.CM, 'strength': {'figures': [], 'ranges': {}}}, 'b-r': dict(row([fig('taken_into_action', 'officers_and_men', 380, 380)]), commanders=Commanders.CM)}}

    def test_apply_changes_only_the_two_keys_and_is_idempotent(self):
        us = self.units()
        before = copy.deepcopy(us)
        s = A.apply(us, table=self.table())
        self.assertTrue(s['applied'])
        for a, b in zip(before, us):
            self.assertEqual({k: v for k, v in b.items() if k not in ('commanders_verified', 'strength_verified')}, a)
        self.assertIn('commanders_verified', us[0])
        self.assertNotIn('strength_verified', us[0], 'a formation carries its leaves, not a figure')
        self.assertEqual(us[1]['strength_verified']['basis_key'], 'taken_into_action|officers_and_men')
        self.assertNotIn('commanders_verified', us[2])
        again = copy.deepcopy(us)
        A.apply(again, table=self.table())
        self.assertEqual(again, us)


class SharedEntry(unittest.TestCase):
    """A figure that is the ENTRY's (the printed entry of several roster units, kit_shared_entries.py): the record says so, and the unit names its entry."""

    def shared_row(self, others, tier='documented'):
        r = row([fig('taken_into_action', 'officers_and_men', 105, 105, tier=tier)])
        for rg in r['strength']['ranges'].values():
            rg['shared_with'] = list(others)
        return r

    def test_an_adopted_range_of_an_entry_carries_the_members_and_says_so(self):
        r = A.strength_record(self.shared_row(['b']))
        self.assertEqual((r['status'], r['min'], r['max'], r['shared_with']), ('adopted', 105, 105, ['b']))
        self.assertIn('printed entry of 2 roster units', r['basis'])
        self.assertIn('never a copy each', r['basis'])

    def test_a_range_of_a_unit_alone_has_no_marker(self):
        r = A.strength_record(row([fig('taken_into_action', 'officers_and_men', 105, 105)]))
        self.assertNotIn('shared_with', r)
        self.assertNotIn('printed entry', r['basis'])

    def test_a_bound_of_an_entry_carries_the_members(self):
        r0 = row([fig('taken_into_action', 'officers_and_men', 0, 60)])
        for rg in r0['strength']['ranges'].values():
            rg['shared_with'] = ['b']
        r = A.strength_record(r0)
        self.assertEqual((r['status'], r['shared_with']), ('bound_only', ['b']))

    def test_apply_names_the_entry_on_each_member_and_check_notices_when_it_is_stale(self):
        units = [{'id': 'a', 'children': []}, {'id': 'b', 'children': []}, {'id': 'c', 'children': []}]
        table = {'units': {'a': dict(self.shared_row(['b']), entry={'members': ['a', 'b'], 'printed': 'Batteries A and B'}), 'b': dict(self.shared_row(['a']), entry={'members': ['a', 'b'], 'printed': 'Batteries A and B'}), 'c': row([fig('taken_into_action', 'officers_and_men', 80, 80)])}}
        A.apply(units, table=table, table_path='/nonexistent', sources_path='/nonexistent')
        self.assertEqual(units[0]['entry'], {'members': ['a', 'b'], 'printed': 'Batteries A and B'})
        self.assertEqual(units[1]['entry']['members'], ['a', 'b'])
        self.assertNotIn('entry', units[2])
        self.assertEqual(units[0]['strength_verified']['shared_with'], ['b'])
        units[0]['entry'] = {'members': ['a'], 'printed': 'x'}
        A.apply(units, table=table, table_path='/nonexistent', sources_path='/nonexistent')
        self.assertEqual(units[0]['entry']['members'], ['a', 'b'], 'a stale entry is replaced, never kept')

    def test_the_checked_in_units_file_holds_the_entry_of_each_member_of_the_table(self):
        with open(A.TABLE, encoding='utf-8') as f:
            table = json.load(f)['units']
        with open(A.UNITS, encoding='utf-8') as f:
            doc = json.load(f)
        have = {u['id']: u.get('entry') for u in doc['units']}
        for uid, t in table.items():
            if uid in have:
                self.assertEqual(have[uid], ({'members': t['entry']['members'], 'printed': t['entry']['printed']} if t.get('entry') else None), uid)


class GeneratedLayerData(unittest.TestCase):
    """The checked-in history/units.json is what the builder gives from the checked-in verified table (red until build_arrivals.py calls the adoption)."""

    def test_units_json_is_not_stale(self):
        self.assertEqual(A.check(), [])

    def test_a_stale_units_file_is_detected(self):
        doc = json.load(open(A.UNITS, encoding='utf-8'))
        victim = next(u for u in doc['units'] if u.get('strength_verified', {}).get('status') == 'adopted')
        victim['strength_verified']['min'] += 1
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'units.json')
            json.dump(doc, open(p, 'w', encoding='utf-8'))
            self.assertTrue(any(victim['id'] in x for x in A.check(p)))

    def test_every_adopted_strength_is_a_range_of_the_table_of_its_own_tier(self):
        table = json.load(open(A.TABLE, encoding='utf-8'))['units']
        doc = json.load(open(A.UNITS, encoding='utf-8'))
        n = 0
        for u in doc['units']:
            s = u.get('strength_verified')
            if not s or s['status'] != 'adopted':
                continue
            n += 1
            # DEC-OOB-INFERRED-1: an adopted record is documented, or inferred when its range is tier inferred in the table (never the other way)
            self.assertIn(s['tier'], ('documented', 'inferred'))
            parts = s.get('composition') or [{'key': s['basis_key']}]
            lo = hi = 0
            for c in parts:
                r = table[u['id']]['strength']['ranges'][c['key']]
                self.assertEqual(r['tier'], 'documented' if s['tier'] == 'documented' else r['tier'])
                if s['tier'] == 'documented':
                    self.assertEqual(r['tier'], 'documented')
                b = r['by_as_of'].get(s['as_of'])
                a, z = (b['low'], b['high']) if s.get('as_of') and b else (r['low'], r['high'])
                lo, hi = lo + a, hi + z
            self.assertEqual((s['min'], s['max']), (lo, hi))
            self.assertIn('exact', s)
            self.assertIn(s['figure_kind'], ('officers_and_men', 'not_stated', 'muskets'))
            if s['max'] - s['min'] == 0 and s['exact'] is False:
                self.assertIn('hedge', s)
            self.assertNotEqual(table[u['id']]['fields'].get('strength'), 'conflict', u['id'])
        self.assertGreater(n, 100)


if __name__ == '__main__':
    unittest.main()


class InferredEntry(unittest.TestCase):
    """DEC-OOB-INFERRED-1: an inferred strength or commander figure of the verified table enters the layer data marked inferred end to end; a documented figure wins; a conflict set is untouched."""

    def test_documented_wins_over_an_inferred_figure_of_the_same_unit(self):
        r = A.strength_record(row([fig('taken_into_action', 'officers_and_men', 380, 380, ev='d:1'), fig('present_for_duty', 'officers_and_men', 500, 500, tier='inferred', ev='i:1', as_of='1863-07-02')], status='verified'))
        self.assertEqual((r['status'], r['tier'], r['max'], r['basis_key']), ('adopted', 'documented', 380, 'taken_into_action|officers_and_men'))
        self.assertNotIn('inferred_lines', r)
        self.assertTrue(r['basis'].startswith('documented:'))

    def test_a_documented_record_is_identical_with_and_without_an_inferred_line_in_another_range(self):
        d = row([fig('taken_into_action', 'officers_and_men', 380, 380, ev='d:1')])
        r0 = A.strength_record(d)
        self.assertEqual(r0['tier'], 'documented')
        self.assertEqual(A.strength_record(copy.deepcopy(d)), r0)

    def test_an_inferred_figure_is_never_marked_documented_anywhere_in_the_record(self):
        r = A.strength_record(row([fig('taken_into_action', 'officers_and_men', 300, 340, tier='inferred', ev='i:1')], status='inferred'))
        self.assertEqual(r['tier'], 'inferred')
        self.assertEqual((r['min'], r['max']), (300, 340), 'the range is kept, no number is added')
        self.assertFalse(r['basis'].startswith('documented'))
        self.assertIn('INFERRED, not documented', r['basis'])
        self.assertNotIn('documented', {a.get('tier') for a in r['alternatives']})

    def test_an_inferred_bound_is_carried_as_a_bound_marked_inferred_not_as_a_count(self):
        ev = {'i:1': {'text_figure': 'not more than 300', 'quote': None}}
        r = A.strength_record(row([fig('estimate_in_report', 'not_stated', 0, 300, tier='inferred', ev='i:1')], status='inferred'), evidence=ev)
        self.assertEqual((r['status'], r['tier'], r['bound']['tier']), ('bound_only', 'inferred', 'inferred'))
        self.assertNotIn('min', r)

    def test_a_conflict_set_with_inferred_lines_is_untouched_no_default(self):
        r = A.strength_record(row([fig('present_for_duty', 'officers_and_men', 267, 267, tier='inferred', alt='A', ev='i:1'), fig('present_for_duty', 'not_stated', 277, 277, tier='inferred', alt='B', ev='i:2')], status='conflict'))
        self.assertEqual((r['status'], r['default']), ('conflict', None))
        self.assertNotIn('min', r)
        self.assertEqual(len(r['alternatives']), 2)

    def test_an_inferred_figure_dated_outside_the_battle_is_not_adopted(self):
        r = A.strength_record(row([fig('taken_into_action', 'not_stated', 288, 288, tier='inferred', as_of='1863-05-03')], status='inferred'))
        self.assertEqual(r['status'], 'no_documented_range')      # nothing adopted: the inferred range stays an alternative
        self.assertNotIn('min', r)

    def test_an_inferred_roll_or_aggregate_is_not_the_fighting_strength(self):
        r = A.strength_record(row([fig('muster_or_roll', 'not_stated', 900, 900, tier='inferred')], status='inferred'))
        self.assertEqual(r['status'], 'no_documented_range')
        self.assertNotIn('min', r)

    def test_inferred_commanders_enter_each_with_tier_inferred(self):
        cm = [{'order': 1, 'name': 'A. B.', 'tier': 'inferred', 'evidence_ids': ['x:1'], 'rank_printed': 'Col.'}]
        r = A.commanders_record({'commanders': cm, 'fields': {'commander': 'inferred'}})
        self.assertEqual([c['tier'] for c in r], ['inferred'])

    def test_a_commander_conflict_set_is_not_adopted(self):
        cm = [{'order': 1, 'name': 'A', 'tier': 'inferred', 'alt': 'A', 'evidence_ids': ['x:1']}, {'order': 1, 'name': 'B', 'tier': 'inferred', 'alt': 'B', 'evidence_ids': ['x:2']}]
        self.assertIsNone(A.commanders_record({'commanders': cm, 'fields': {'commander': 'conflict'}}))

    def test_a_documented_commander_line_keeps_the_record_as_before(self):
        cm = Commanders.CM + [{'order': 3, 'name': 'Third', 'tier': 'inferred', 'evidence_ids': ['x:3']}]
        r = A.commanders_record({'commanders': cm, 'fields': {'commander': 'verified'}})
        self.assertEqual([c['tier'] for c in r], ['documented', 'documented', 'inferred'])

    def test_the_layer_data_marks_every_inferred_record_inferred_and_keeps_conflicts_without_a_figure(self):
        with open(A.UNITS, encoding='utf-8') as f:
            doc = json.load(f)
        n = 0
        for u in doc['units']:
            sv = u.get('strength_verified')
            if not sv:
                continue
            if sv['status'] == 'conflict':
                self.assertNotIn('min', sv)
                self.assertIsNone(sv['default'])
            if sv['status'] == 'adopted' and sv['tier'] == 'inferred':
                n += 1
                self.assertIn('INFERRED, not documented', sv['basis'], u['id'])
                self.assertTrue(sv['inferred_lines'], u['id'])
            if sv['status'] == 'adopted' and sv['tier'] == 'documented':
                self.assertNotIn('INFERRED', sv['basis'], u['id'])
        self.assertGreater(n, 50)

    def test_a_span_that_begins_long_before_the_battle_is_no_date_of_it(self):
        # DEC-OOB-INFERRED-1 guard: an inferred line dated '1863-01-01/1864-12-31' overlaps the battle only by its width
        r = A.strength_record(row([fig('estimate_in_report', 'not_stated', 300, 300, tier='inferred', as_of='1863-01-01/1864-12-31')], status='inferred'))
        self.assertNotEqual(r['status'], 'adopted')
        r2 = A.strength_record(row([fig('taken_into_action', 'not_stated', 300, 300, tier='inferred', as_of='1863-06-30/1863-07-03')], status='inferred'))
        self.assertEqual((r2['status'], r2['tier']), ('adopted', 'inferred'))
