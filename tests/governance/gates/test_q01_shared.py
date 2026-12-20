"""Q01.1, Q01.3 and Q01.4 for a printed entry that stands for ONE consolidated battery (Ricketts' Batteries F and G: one battery of 144 men, two roster units): the figure is the members' together.

    python3 -m unittest discover -s tests/governance/gates -p 'test_q01_shared.py' -v

The verified table credited the entry's figure to each of its units (it holds the figure once per roster unit); a gate that compares each unit with the whole figure either fails a layer that divides the
entry correctly or passes a layer that draws it twice. The table now marks the figure `shared_with` and names the entry (`entry.members`); the gate sums the layer over the members and adds the entry's
figure to a roll-up once. Every test injects one defect into a copy of a clean fixture (a wrong sum, a copy for each member, a marker that no member names back) and asks the runner to find it.
"""
import unittest

import gates_fixtures as F  # noqa: E402  (also puts tools/bt/gates and its lib on sys.path)
from test_q01 import result_of, run, items  # noqa: E402

KEY = 'taken_into_action|officers_and_men'
PAIR = ('us-f', 'us-g')


def world(entry=(144, 144), shares=(72, 72), carry=True, shared=True):
    """The clean fixture plus one printed entry of two batteries under the brigade: the table holds the entry's figure `entry` for both rows (shared_with each other), the layer draws `shares`."""
    t, layer = F.oob_table(), F.with_layer_commanders(F.layer_dump())
    for i, uid in enumerate(PAIR):
        other = PAIR[1 - i]
        t['units'][uid] = F.tunit('1st PA ' + uid[-1].upper(), 'US', 'battery', 'artillery', 'us-1c-1d-b1', strength_ranges={KEY: F.rng(*entry)}, commanders=[('R. Bruce Ricketts', 'Captain')], uid=uid)
        if shared:
            t['units'][uid]['entry'] = {'members': list(PAIR), 'printed': '1st Pennsylvania Light, Batteries F and G'}
            t['units'][uid]['presence']['designations'] = ['1st Pennsylvania Light, Batteries F and G (Battery %s)' % uid[-1].upper()]
            t['units'][uid]['strength']['ranges'][KEY]['shared_with'] = [other]
            for f in t['units'][uid]['strength']['figures']:
                f['shared_with'] = [other]
                f['evidence_ids'] = ['ev:%s:strength:%s' % (uid, KEY)]
        st = F.strength('documented', shares[i], lo=shares[i] if carry else None, hi=shares[i] if carry else None, basis_key=KEY, tier='plausible-procedural', sources=['OR27-1-R037'], basis='entry share', weak=False)
        layer['units'].append(F.unit(uid, 'battery', 'artillery', 'us-1c-1d-b1', commanders=['Capt. R. Bruce Ricketts'], strength_=st, name='1st PA ' + uid[-1].upper()))
        layer['arrivals']['default'][uid] = F.arrival()
        layer['approach'][uid] = layer['approach']['us-1c-1d-b1-r1']
        layer['onetoone']['scenarios']['default']['units'][uid] = {'expected_drawn': shares[i], 'drawn_flag': True, 'world_count': shares[i], 'crew_groups': 0, 'rendered_when_present': shares[i], 'present_intervals': [[1010, None]],
                                                                  'event_intervals': [[1010, None]], 'violations': []}
        for u in layer['units']:
            if u['id'] == 'us-1c-1d-b1':
                u['children'].append(uid)
    t['totals']['units'] = len(t['units'])
    layer['layer']['units'] = len(layer['units'])
    return layer, t


def ev(t):
    return F.evidence_lines(t)


def go(layer, t):
    return run(layer=layer, table=t, evidence=ev(t))


class Strength(unittest.TestCase):                         # Q01.3
    def test_members_that_draw_the_entrys_figure_between_them_pass(self):
        out = go(*world())
        for u in PAIR:
            self.assertEqual(result_of(out, 'Q01.3', u), 'PASS', [i['reason'] for i in items(out, 'Q01.3', u)])

    def test_an_uneven_split_that_adds_up_to_the_entry_passes(self):
        out = go(*world(shares=(100, 44)))
        for u in PAIR:
            self.assertEqual(result_of(out, 'Q01.3', u), 'PASS')

    def test_a_copy_of_the_entry_for_each_member_fails_both(self):
        layer, t = world(shares=(144, 144))
        out = go(layer, t)
        for u in PAIR:
            self.assertEqual(result_of(out, 'Q01.3', u), 'FAIL', u)
            self.assertIn('sum over the members', ' '.join(i['reason'] for i in items(out, 'Q01.3', u)))

    def test_a_sum_below_the_entry_fails(self):
        out = go(*world(shares=(72, 60)))
        for u in PAIR:
            self.assertEqual(result_of(out, 'Q01.3', u), 'FAIL')

    def test_the_sum_must_be_exact_one_over_and_one_under_both_fail(self):
        for shares, want in (((72, 72), 'PASS'), ((73, 72), 'FAIL'), ((72, 71), 'FAIL'), ((73, 71), 'PASS')):
            out = go(*world(shares=shares))
            for u in PAIR:
                self.assertEqual(result_of(out, 'Q01.3', u), want, (shares, u))

    def test_a_member_that_draws_the_whole_entry_while_the_other_draws_nothing_passes_for_the_entry(self):
        layer, t = world(shares=(144, 0))
        for u in layer['units']:
            if u['id'] == 'us-g':
                u['drawn'] = False
                u['render'] = 'not_drawn'
        out = go(layer, t)
        self.assertEqual(result_of(out, 'Q01.3', 'us-f'), 'PASS', 'the entry has its figure once')

    def test_a_member_that_the_layer_lacks_adds_nothing_to_the_sum(self):
        layer, t = world(shares=(72, 72))
        layer['units'] = [u for u in layer['units'] if u['id'] != 'us-g']
        for u in layer['units']:
            u['children'] = [c for c in u['children'] if c != 'us-g']
        out = go(layer, t)
        self.assertEqual(result_of(out, 'Q01.3', 'us-f'), 'FAIL', '72 of an entry of 144')

    def test_a_range_the_layer_collapses_is_still_found_for_an_entry(self):
        layer, t = world(entry=(140, 150), shares=(70, 75))
        for u in layer['units']:
            if u['id'] in PAIR:
                u['strength'].update({'min': None, 'max': None, 'kind': 'procedural'})
        out = go(layer, t)
        for u in PAIR:
            self.assertEqual(result_of(out, 'Q01.3', u), 'FAIL', 'a point inside a range the table holds, carried as no range')

    def test_the_ranges_of_the_members_add_up_to_the_entrys_range(self):
        layer, t = world(entry=(140, 150))
        for u in layer['units']:
            if u['id'] == 'us-f':
                u['strength'].update({'min': 70, 'max': 75, 'drawn': 75})
            if u['id'] == 'us-g':
                u['strength'].update({'min': 70, 'max': 75, 'drawn': 75})
        out = go(layer, t)
        for u in PAIR:
            self.assertEqual(result_of(out, 'Q01.3', u), 'PASS', [i['reason'] for i in items(out, 'Q01.3', u)])

    def test_a_figure_of_a_unit_alone_is_still_compared_unit_by_unit(self):
        layer, t = world(shared=False)
        out = go(layer, t)
        for u in PAIR:
            self.assertEqual(result_of(out, 'Q01.3', u), 'FAIL', '72 is not inside a figure of 144 that is the unit\'s own')

    def test_the_evidence_names_the_members_and_the_sum(self):
        out = go(*world(shares=(144, 144)))
        e = [i for i in items(out, 'Q01.3', 'us-f')][0]['evidence']['entry'][KEY]
        self.assertEqual((e['members'], e['layer_sum'][2]), (list(PAIR), 288))


class Rollup(unittest.TestCase):                           # Q01.4
    def test_the_entry_is_added_once_to_the_sum_of_the_table(self):
        out = go(*world())
        self.assertEqual(result_of(out, 'Q01.4', 'us-1c-1d-b1'), 'PASS', [i['reason'] for i in items(out, 'Q01.4', 'us-1c-1d-b1')])
        e = items(out, 'Q01.4', 'us-1c-1d-b1')[0]['evidence']['table_leaf_sums'][KEY]
        self.assertEqual(e, [280 + 240 + 144, 320 + 260 + 144])

    def test_a_layer_that_draws_the_entry_twice_fails_the_roll_up(self):
        layer, t = world(shares=(144, 144))
        out = go(layer, t)
        self.assertEqual(result_of(out, 'Q01.4', 'us-1c-1d-b1'), 'FAIL', '300 + 250 + 288 = 838 is above 320 + 260 + 144 = 724')

    def test_without_the_marker_the_table_sums_the_figure_per_unit_and_that_is_the_double_count_this_class_removes(self):
        layer, t = world(shares=(72, 72), shared=False)
        out = go(layer, t)
        e = items(out, 'Q01.4', 'us-1c-1d-b1')[0]['evidence']['table_leaf_sums'][KEY]
        self.assertEqual(e, [280 + 240 + 288, 320 + 260 + 288], 'a figure that is the entry\'s but is not marked is counted for each unit: 288, not 144')

    def test_members_that_read_different_dates_of_the_entry_are_not_summed_silently(self):
        layer, t = world(entry=(100, 144))
        for uid, day in zip(PAIR, ('1863-07-01', '1863-07-02')):
            r = t['units'][uid]['strength']['ranges'][KEY]
            r['by_as_of'] = {'1863-07-01': {'low': 144, 'high': 144, 'lines': 1}, '1863-07-02': {'low': 100, 'high': 100, 'lines': 1}}
            r['spans_dates'] = True
            for u in layer['units']:
                if u['id'] == uid:
                    u['strength']['as_of'] = day
        out = go(layer, t)
        r = items(out, 'Q01.4', 'us-1c-1d-b1')[0]
        self.assertNotEqual(r['result'], 'PASS')
        self.assertIn('do not read the same figure', str(r['evidence']['sums_not_usable_for_want_of_a_date']))

    def test_an_entry_split_across_formations_is_not_summed_on_half(self):
        layer, t = world()
        t['units']['us-g']['parent'] = 'us-aop'
        t['units']['us-g']['entry']['members'] = list(PAIR)
        out = go(layer, t)
        r = items(out, 'Q01.4', 'us-1c-1d-b1')[0]
        self.assertNotEqual(r['result'], 'PASS')


class Table(unittest.TestCase):                            # Q01.1
    def cond(self, out):
        r = items(out, 'Q01.1', 'table')[0]
        return r, [c for c in r['evidence']['conditions'] if c['name'].startswith('a figure shared by the members')][0]

    def test_a_clean_table_holds_the_condition(self):
        r, c = self.cond(go(*world()))
        self.assertTrue(c['ok'], c)

    def test_a_marker_that_names_a_unit_the_table_lacks_fails(self):
        layer, t = world()
        t['units']['us-f']['entry']['members'] = ['us-f', 'us-g', 'us-nobody']
        t['units']['us-f']['strength']['figures'][0]['shared_with'] = ['us-g', 'us-nobody']
        r, c = self.cond(go(layer, t))
        self.assertFalse(c['ok'])
        self.assertIn('us-nobody', c['detail'])
        self.assertEqual(r['result'], 'FAIL')

    def test_a_figure_that_is_marked_shared_in_a_unit_that_names_no_entry_fails(self):
        layer, t = world()
        del t['units']['us-f']['entry']
        r, c = self.cond(go(layer, t))
        self.assertFalse(c['ok'])

    def test_a_member_that_does_not_name_the_entry_back_fails(self):
        layer, t = world()
        del t['units']['us-g']['strength']['figures'][0]['shared_with']
        r, c = self.cond(go(layer, t))
        self.assertFalse(c['ok'])

    def test_a_member_that_holds_another_figure_fails(self):
        layer, t = world()
        t['units']['us-g']['strength']['figures'][0]['low'] = 100
        r, c = self.cond(go(layer, t))
        self.assertFalse(c['ok'])

    def test_a_marker_whose_unit_is_not_a_member_of_the_entry_fails(self):
        layer, t = world()
        t['units']['us-f']['entry']['members'] = ['us-f', 'us-x']
        r, c = self.cond(go(layer, t))
        self.assertFalse(c['ok'])

    def test_an_entry_whose_members_print_different_designations_is_not_one_entry(self):
        layer, t = world()
        t['units']['us-g']['presence']['designations'] = ['2nd Pennsylvania Light, Batteries F and G (Battery G)']
        r, c = self.cond(go(layer, t))
        self.assertFalse(c['ok'])
        self.assertIn('roster lines of the members print', c['detail'])

    def test_an_entry_whose_members_cite_different_pages_is_not_one_entry(self):
        layer, t = world()
        t['units']['us-g']['presence']['cite'] = [dict(t['units']['us-g']['presence']['cite'][0], printed_page=999)]
        r, c = self.cond(go(layer, t))
        self.assertFalse(c['ok'])
        self.assertIn('not one printed entry', c['detail'])

    def test_a_member_that_names_other_members_fails(self):
        layer, t = world()
        t['units']['us-g']['entry']['members'] = ['us-g', 'us-f', 'us-x']
        r, c = self.cond(go(layer, t))
        self.assertFalse(c['ok'])

    def test_an_entry_of_one_unit_is_no_entry(self):
        layer, t = world()
        for u in PAIR:
            t['units'][u]['entry']['members'] = [u]
            del t['units'][u]['strength']['ranges'][KEY]['shared_with']
            del t['units'][u]['strength']['figures'][0]['shared_with']
        r, c = self.cond(go(layer, t))
        self.assertFalse(c['ok'])
        self.assertIn('two or more members', c['detail'])

    def test_a_range_that_a_member_holds_with_other_ends_fails(self):
        layer, t = world()
        t['units']['us-g']['strength']['ranges'][KEY]['high'] = 150
        r, c = self.cond(go(layer, t))
        self.assertFalse(c['ok'])


class Real(unittest.TestCase):
    """The checked-in table and the history layer's data."""

    def test_the_three_printed_entries_are_in_the_table_once_with_their_members(self):
        import json
        import os
        with open(os.path.join(F.ROOT, 'docs', 'battle-theatre', 'kit', 'verified_oob.json'), encoding='utf-8') as f:
            t = json.load(f)
        self.assertEqual(sorted(tuple(e['units']) for e in t['entries']), [('us-art-reserve-huntington-1paf', 'us-art-reserve-huntington-1pag'), ('us-art-reserve-mcgilvery-pac', 'us-art-reserve-mcgilvery-paf'), ('us-art-reserve-ransom-3usf', 'us-art-reserve-ransom-3usk')])
        for e in t['entries']:
            for u in e['units']:
                self.assertEqual(t['units'][u]['entry']['members'], e['units'])
        import q01_oob as Q
        self.assertEqual(Q.shared_defects(t['units']), [])
        for u in ('us-art-reserve-huntington-1paf', 'us-art-reserve-mcgilvery-pac'):
            for k, r in t['units'][u]['strength']['ranges'].items():
                self.assertTrue(r.get('shared_with'), (u, k))

    def test_the_units_file_names_the_entry_of_each_member(self):
        import json
        import os
        with open(os.path.join(F.ROOT, 'docs', 'battle-theatre', 'history', 'units.json'), encoding='utf-8') as f:
            d = json.load(f)
        have = {u['id']: u.get('entry') for u in d['units'] if u.get('entry')}
        self.assertEqual(len(have), 6)
        for u, e in have.items():
            self.assertIn(u, e['members'])


if __name__ == '__main__':
    unittest.main(verbosity=1)
