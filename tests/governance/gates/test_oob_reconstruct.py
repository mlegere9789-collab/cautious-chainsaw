"""DEC-RECON-STRENGTHS-1: the marked reconstruction of the strength of a leaf unit that the table gives no figure for (tools/bt/oob_reconstruct.py, called by oob_adopt.apply).

    python3 -m unittest discover -s tests/governance/gates -p 'test_oob_reconstruct.py' -v

Negative controls: a documented or inferred figure of the unit is never replaced; a conflict set is never touched; a unit that is not on the field gets no figure; a set of fewer than three peers gives no
figure; no reconstruction is above the total of its formation; a roll is never a proxy and caps; the result is deterministic and never tier documented."""
import copy
import json
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import oob_adopt as A  # noqa: E402
import oob_reconstruct as R  # noqa: E402


def U(uid, parent=None, children=(), level='regiment', status='on_field', army='US', arm='infantry', sv=None, strength=None):
    u = {'id': uid, 'parent': parent, 'children': list(children), 'level': level, 'status': status, 'army': army, 'arm': arm, 'strength': strength}
    if sv:
        u['strength_verified'] = sv
    return u


def ad(lo, hi=None, tier='documented'):
    return {'status': 'adopted', 'min': lo, 'max': lo if hi is None else hi, 'tier': tier, 'sources': ['OR27-1']}


def fig(basis, men, lo, hi, as_of='1863-07-01', tier='documented', ev='g:1'):
    return {'basis': basis, 'men': men, 'low': lo, 'high': hi, 'as_of': as_of, 'tier': tier, 'evidence_ids': [ev], 'cite': {'source_id': 'OR27-1', 'report_id': 'OR27-1-R037'}}


def trow(figs=(), parent=None, level='regiment', fields=None):
    ranges = {}
    for f in figs:
        k = f['basis'] + '|' + f['men']
        r = ranges.setdefault(k, {'low': f['low'], 'high': f['high'], 'tier': f['tier'], 'lines': 0, 'basis': k, 'by_as_of': {}})
        r['low'], r['high'] = min(r['low'], f['low']), max(r['high'], f['high'])
        r['by_as_of'].setdefault(f['as_of'], {'low': f['low'], 'high': f['high'], 'lines': 1})
        r['lines'] += 1
        r['spans_dates'] = len(r['by_as_of']) > 1
    return {'fields': fields or {'strength': 'gap'}, 'strength': {'figures': list(figs), 'ranges': ranges}, 'parent': parent, 'level': level}


def world(peer_values=(300, 320, 340, 360, 380), gap_ids=('gap1',), corps_total=None, extra=()):
    """a brigade b with the peers p0.. (adopted) and the gap units; corps c above it."""
    units = [U('c', children=['b'], level='corps', strength={'strength': corps_total} if corps_total else None), U('b', parent='c', children=[f'p{i}' for i in range(len(peer_values))] + list(gap_ids), level='brigade')]
    for i, v in enumerate(peer_values):
        units.append(U(f'p{i}', parent='b', sv=ad(v)))
    for g in gap_ids:
        units.append(U(g, parent='b'))
    units.extend(extra)
    return units, {'units': {}}


class Quartiles(unittest.TestCase):
    def test_percentile_is_nearest_rank(self):
        self.assertEqual((R.pct([300, 320, 340, 360, 380], 25), R.pct([300, 320, 340, 360, 380], 75)), (320, 360))
        self.assertEqual((R.pct([5], 25), R.pct([5], 75)), (5, 5))

    def test_a_gap_unit_gets_the_interquartile_range_of_its_peers_marked_plausible_procedural(self):
        units, table = world()
        out, s = R.reconstruct(units, table, {})
        r = out['gap1']
        self.assertEqual((r['status'], r['method'], r['min'], r['max'], r['tier']), ('reconstructed', 'peer_quartiles', 320, 360, 'plausible-procedural'))
        self.assertTrue(r['basis'].startswith('RECONSTRUCTED, not documented'))
        self.assertEqual(r['inputs']['peer_ids'], ['p0', 'p1', 'p2', 'p3', 'p4'])
        self.assertEqual(r['inputs']['peer_set'], 'brigade')
        self.assertEqual(r['register'], R.REGISTER)
        self.assertNotEqual(r['tier'], 'documented')
        self.assertEqual(s['reconstructed'], 1)

    def test_deterministic(self):
        units, table = world(gap_ids=('gap1', 'gap2', 'gap3'))
        a = R.reconstruct(copy.deepcopy(units), table, {})
        b = R.reconstruct(list(reversed(copy.deepcopy(units))), table, {})
        self.assertEqual(json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True))

    def test_fewer_than_three_peers_leaves_the_unit_open_and_says_why(self):
        units, table = world(peer_values=(300, 320))
        out, s = R.reconstruct(units, table, {})
        self.assertNotIn('gap1', out)
        self.assertEqual(s['open_units']['gap1']['why'], 'no_peer_set')

    def test_a_wider_set_is_used_only_when_the_nearer_has_fewer_than_three(self):
        units, table = world(peer_values=(300, 320))
        units.append(U('b2', parent='c', children=['q0', 'q1', 'q2'], level='brigade'))
        units.extend(U(f'q{i}', parent='b2', sv=ad(v)) for i, v in enumerate((100, 200, 300)))
        out, _ = R.reconstruct(units, table, {})
        self.assertEqual(out['gap1']['inputs']['peer_set'], 'corps')
        self.assertEqual(out['gap1']['inputs']['n_peers'], 5)

    def test_the_other_army_is_used_last_and_flagged(self):
        units = [U('c', children=['b'], level='corps'), U('b', parent='c', children=['gap1'], level='brigade'), U('gap1', parent='b')]
        for i, v in enumerate((100, 200, 300)):
            units.append(U(f'x{i}', parent=None, army='CS', sv=ad(v)))
        out, _ = R.reconstruct(units, {'units': {}}, {})
        self.assertTrue(out['gap1']['inputs']['cross_army'])
        self.assertIn('cross-army', out['gap1']['basis'])


class NegativeControls(unittest.TestCase):
    def test_an_adopted_figure_is_never_replaced(self):
        units, table = world()
        out, _ = R.reconstruct(units, table, {})
        self.assertFalse(any(k.startswith('p') for k in out))

    def test_a_conflict_set_and_a_bound_are_never_touched(self):
        units, table = world(extra=[U('cf', parent='b', sv={'status': 'conflict', 'alternatives': []}), U('bd', parent='b', sv={'status': 'bound_only', 'bound': {}})])
        out, s = R.reconstruct(units, table, {})
        self.assertNotIn('cf', out)
        self.assertNotIn('bd', out)

    def test_a_unit_that_is_not_on_the_field_gets_no_figure(self):
        units, table = world(extra=[U('off', parent='b', status='never_on_field')])
        out, _ = R.reconstruct(units, table, {})
        self.assertNotIn('off', out)

    def test_a_formation_gets_no_figure(self):
        units, table = world()
        out, _ = R.reconstruct(units, table, {})
        self.assertNotIn('b', out)
        self.assertNotIn('c', out)

    def test_a_shared_entry_member_is_left_to_the_entry_rules(self):
        units, table = world(extra=[dict(U('sh', parent='b'), entry={'members': ['sh', 'sh2'], 'printed': 'x'})])
        out, _ = R.reconstruct(units, table, {})
        self.assertNotIn('sh', out)

    def test_nothing_is_above_the_total_of_the_formation(self):
        # a documented brigade total of 1,500; the five peers are adopted at 300-380 (sum of minima 1,600 > 1,500): nothing is left for the gap unit
        units, table = world()
        table['units']['b'] = trow([fig('present_for_duty', 'officers_and_men', 1500, 1500)], level='brigade', fields={'strength': 'verified'})
        out, s = R.reconstruct(units, table, {})
        self.assertNotIn('gap1', out)
        self.assertEqual(s['open_units']['gap1']['why'], 'blocked_parent_total')

    def test_a_total_that_leaves_room_caps_the_range(self):
        units, table = world(gap_ids=('gap1', 'gap2'))
        table['units']['b'] = trow([fig('present_for_duty', 'officers_and_men', 2100, 2100)], level='brigade', fields={'strength': 'verified'})
        out, _ = R.reconstruct(units, table, {})
        # remaining 2100 - 1700 (sum of the peers' minima) = 400; two gap units share it: 200 each
        for k in ('gap1', 'gap2'):
            self.assertLessEqual(out[k]['max'], 200)
            self.assertTrue(any(c['cap'] == 'parent_total' for c in out[k]['caps']))
        self.assertLessEqual(sum(out[k]['max'] for k in ('gap1', 'gap2')) + 1700, 2100)

    def test_a_total_that_cuts_below_half_the_lower_quartile_builds_no_range(self):
        # 2000 - 1700 = 300 for two units = 150 each, below half of the lower quartile (320 // 2 = 160): the total does not fit the peers, nothing is built
        units, table = world(gap_ids=('gap1', 'gap2'))
        table['units']['b'] = trow([fig('present_for_duty', 'officers_and_men', 2000, 2000)], level='brigade', fields={'strength': 'verified'})
        out, s = R.reconstruct(units, table, {})
        self.assertEqual(out, {})
        self.assertEqual({v['why'] for v in s['open_units'].values()}, {'blocked_parent_total'})

    def test_the_pdf_printed_total_caps_when_the_table_holds_none(self):
        units, table = world(gap_ids=('gap1', 'gap2'), corps_total=2100)
        out, _ = R.reconstruct(units, table, {})
        self.assertLessEqual(out['gap1']['max'], (2100 - 1700) // 2)
        cap = [c for c in out['gap1']['caps'] if c['cap'] == 'parent_total'][0]
        self.assertIn('Stone Sentinels', cap['total_source'])

    def test_an_own_roll_caps_but_is_never_a_proxy(self):
        units, table = world()
        table['units']['gap1'] = trow([fig('muster_or_roll', 'officers_and_men', 330, 330, as_of='1863-06-30')])
        out, _ = R.reconstruct(units, table, {})
        self.assertEqual(out['gap1']['method'], 'peer_quartiles')
        self.assertEqual(out['gap1']['max'], 330)
        self.assertEqual(out['gap1']['caps'][0]['cap'], 'own_roll_or_aggregate')

    def test_an_aggregate_present_in_the_battle_is_the_proxy_marked_inferred(self):
        units, table = world()
        table['units']['gap1'] = trow([fig('aggregate_present', 'officers_and_men', 258, 258, as_of='1863-07-01')])
        out, _ = R.reconstruct(units, table, {})
        r = out['gap1']
        self.assertEqual((r['status'], r['flag'], r['tier'], r['min'], r['max']), ('adopted', 'aggregate_proxy', 'inferred', 258, 258))
        self.assertIn('INFERRED', r['basis'])
        self.assertIn('upper estimate', r['basis'])

    def test_an_aggregate_dated_after_the_battle_is_no_proxy(self):
        units, table = world()
        table['units']['gap1'] = trow([fig('aggregate_present', 'officers_and_men', 258, 258, as_of='1863-07-20')])
        out, _ = R.reconstruct(units, table, {})
        self.assertEqual(out['gap1']['method'], 'peer_quartiles')

    def test_a_person_is_one_man(self):
        units, table = world(extra=[U('who', parent='c', level='person', arm=None)])
        out, _ = R.reconstruct(units, table, {})
        self.assertEqual((out['who']['min'], out['who']['max'], out['who']['tier']), (1, 1, 'plausible-procedural'))

    def test_a_battalion_of_batteries_is_k_times_the_battery_range(self):
        units = [U('c', children=['art'], level='corps'), U('art', parent='c', level='artillery_battalion', arm='artillery')]
        units += [U(f'bt{i}', parent='c', level='battery', arm='artillery', sv=ad(v)) for i, v in enumerate((80, 100, 120))]
        table = {'units': {f'K{i}': {'parent': 'art', 'level': 'battery'} for i in range(3)}}
        out, _ = R.reconstruct(units, table, {})
        self.assertEqual((out['art']['method'], out['art']['min'], out['art']['max'], out['art']['inputs']['batteries']), ('battery_count', 3 * 80, 3 * 120, 3))
        # no battery listed under it: the count of batteries is not in the record, nothing is drawn from a guess
        out2, s2 = R.reconstruct(units, {'units': {}}, {})
        self.assertNotIn('art', out2)
        self.assertEqual(s2['open_units']['art']['why'], 'no_battery_count')


class OnTheRealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(A.UNITS, encoding='utf-8') as f:
            cls.doc = json.load(f)
        cls.by = {u['id']: u for u in cls.doc['units']}

    def test_units_json_holds_exactly_what_the_pass_gives(self):
        self.assertEqual(A.check(), [])

    def test_every_reconstructed_record_is_marked_inside_its_peers_and_never_documented(self):
        recs = [(u['id'], u['strength_verified']) for u in self.doc['units'] if (u.get('strength_verified') or {}).get('status') == 'reconstructed']
        self.assertGreater(len(recs), 250)
        for uid, r in recs:
            self.assertEqual(r['tier'], 'plausible-procedural', uid)
            self.assertTrue(r['basis'].startswith('RECONSTRUCTED, not documented'), uid)
            self.assertLessEqual(r['min'], r['max'], uid)
            self.assertGreaterEqual(r['min'], 1, uid)
            self.assertEqual(r['sources'], [R.SOURCE_KEY], uid)
            # DEC-RECON-ROSTER-3: a headquarters/command/group drawn as its named persons carries EG-RECON-ROSTER-8; every other method carries EG-RECON-STR-1
            self.assertEqual(r['register'], R.REGISTER_STAFF if r['method'] == 'named_persons' else R.REGISTER, uid)
            self.assertFalse(self.by[uid]['children'], uid)
            self.assertIn(self.by[uid]['status'], ('on_field', 'partly_on_field'), uid)

    def test_no_documented_or_inferred_adopted_figure_was_replaced(self):
        # a unit that has an adopted/bound/conflict record from the three earlier passes keeps it: the reconstruction only fills what they left
        table = A.load_table()
        fresh = copy.deepcopy(self.doc['units'])
        for u in fresh:
            u.pop('strength_verified', None)
        with open(A.SOURCES, encoding='utf-8') as f:
            srcs = json.load(f)['sources']
        s = {u['id']: A.strength_record(table['units'][u['id']], srcs, A.load_evidence()) for u in fresh if u['id'] in table['units'] and not u.get('children')}
        for u in self.doc['units']:
            r = s.get(u['id'])
            if r and r['status'] in ('adopted', 'bound_only', 'conflict'):
                self.assertEqual(u['strength_verified'], r, u['id'])

    def test_the_sum_under_a_documented_total_never_exceeds_it(self):
        table = A.load_table()
        for u in self.doc['units']:
            r = u.get('strength_verified') or {}
            if r.get('status') != 'reconstructed':
                continue
            for c in r['caps']:
                if c['cap'] == 'parent_total':
                    self.assertLessEqual(r['max'], c['value'], u['id'])

    def test_a_unit_left_open_says_why_and_is_not_given_a_figure(self):
        left = [u for u in self.doc['units'] if u.get('strength_reconstruction_open')]
        self.assertGreater(len(left), 0)
        for u in left:
            self.assertIn(u['strength_reconstruction_open']['why'], ('no_peer_set', 'no_battery_count', 'blocked_parent_total'), u['id'])
            self.assertTrue(u['strength_reconstruction_open']['detail'], u['id'])
            self.assertNotEqual((u.get('strength_verified') or {}).get('status'), 'reconstructed', u['id'])

    def test_conflict_sets_stay_conflict_sets_every_alternative_selectable_with_its_tier_and_no_default(self):
        table = A.load_table()
        n = 0
        for u in self.doc['units']:
            r = u.get('strength_verified') or u.get('strength_conflict') or {}
            if r.get('status') != 'conflict':
                continue
            n += 1
            self.assertIsNone(r['default'], u['id'])
            letters = sorted({f['alt'] for f in table['units'][u['id']]['strength']['figures'] if f.get('alt')})
            # one choice per alternative letter of the table, never merged, each with its own tier and the evidence lines it rests on
            self.assertEqual([c['id'] for c in r['selectable']], letters, u['id'])
            for c in r['selectable']:
                self.assertIn(c['tier'], ('documented', 'inferred'), u['id'])
                self.assertTrue(c['figures'] and all(f['evidence_ids'] for f in c['figures']), u['id'])
                self.assertIn('if_chosen', c)
        self.assertEqual(n, 36 + 12)

    def test_the_layer_data_carries_the_conflict_of_a_formation_too(self):
        forms = [u for u in self.doc['units'] if u.get('strength_conflict')]
        self.assertEqual(len(forms), 12)
        for u in forms:
            self.assertTrue(u['children'], u['id'])
            self.assertNotIn('strength_verified', u)


class ConflictChoices(unittest.TestCase):
    def test_two_lines_of_one_basis_and_date_are_two_choices_not_one_merged_range(self):
        # the 151st Pennsylvania: 467 (A) and 487 (B), same basis, same day: the layer must carry both, not 467 to 487
        f1, f2 = fig('taken_into_action', 'officers_and_men', 467, 467, tier='inferred', ev='g:1'), fig('taken_into_action', 'officers_and_men', 487, 487, tier='inferred', ev='g:2')
        f1['alt'], f2['alt'] = 'A', 'B'
        ch = A.conflict_choices(trow([f1, f2], fields={'strength': 'conflict'}), {})
        self.assertEqual([(c['id'], c['if_chosen']['min'], c['if_chosen']['max'], c['tier']) for c in ch], [('A', 467, 467, 'inferred'), ('B', 487, 487, 'inferred')])

    def test_an_alternative_with_no_fighting_figure_says_why_and_is_still_listed(self):
        f1, f2 = fig('muster_or_roll', 'officers_and_men', 500, 500, ev='g:1'), fig('taken_into_action', 'officers_and_men', 487, 487, ev='g:2')
        f1['alt'], f2['alt'] = 'A', 'B'
        ch = A.conflict_choices(trow([f1, f2], fields={'strength': 'conflict'}), {})
        self.assertEqual(len(ch), 2)
        self.assertFalse(ch[0]['if_chosen']['eligible'])
        self.assertEqual(ch[1]['if_chosen']['max'], 487)


if __name__ == '__main__':
    unittest.main()
