"""Tests of the Q14 runner (ordnance: ranges, elevations, rates of fire, per-battery gun counts): every check has an injected defect it must catch (GATE-SPEC U-25).

    python3 -m unittest discover -s tests/governance/gates -p 'test_q14.py' -v

The unit tests give the runner a synthetic layer dump and synthetic kit inputs (gates_fixtures.py); the end-to-end tests run the real node child on the real product and write into a scratch folder.
"""
import json
import os
import sys
import tempfile
import unittest

import gates_fixtures as F  # noqa: E402  (also puts tools/bt/gates and its lib on sys.path)
from pq_common import Env  # noqa: E402
import q14_ordnance as Q  # noqa: E402


def run(D=None, K=None, ocr='default', vb=None, root=None, gap_entries=None, mutate_k=None):
    env = Env(root=root, out=tempfile.mkdtemp(prefix='q14-test-'))
    D = D if D is not None else F.q14_dump()
    K = K if K is not None else F.q14_inputs()
    if vb is not None:
        K['vb'] = vb
    if mutate_k:
        mutate_k(K)
    ocr = F.FakeOcr() if ocr == 'default' else ocr
    rec, out = Q.run(env, dump=D, inputs=K, ocr=ocr, write=False, gap_entries=gap_entries)
    return out


def items(out, check=None, sub=None):
    return [i for i in out['items'] if (check is None or i['check'] == check) and (sub is None or sub in i['id'])]


def one(out, check, sub):
    xs = items(out, check, sub)
    assert len(xs) == 1, (check, sub, [i['id'] for i in xs])
    return xs[0]


class CleanFixture(unittest.TestCase):
    def test_every_check_passes_on_the_clean_fixture_including_the_twelve_drill_states(self):
        out = run(vb=F.q14_vb())
        bad = [(i['id'], i['result'], i['reason'][:140]) for i in out['items'] if i['result'] not in ('PASS',)]
        self.assertEqual(bad, [], bad)
        self.assertEqual(out['verdict'], 'PASS')
        for chk in ('Q14.1', 'Q14.2', 'Q14.3', 'Q14.4', 'Q14.5', 'Q14.6', 'Q14.7'):
            self.assertTrue(items(out, chk), chk)
        self.assertEqual(len(items(out, 'Q14.7', 'drill-state/')), 12)

    def test_pass_is_true_only_for_the_result_pass_and_every_item_has_a_reason(self):
        out = run(vb=F.q14_vb())
        for i in out['items']:
            self.assertEqual(i['pass'], i['result'] == 'PASS', i['id'])
            self.assertTrue(i['reason'] and 'evidence' in i)

    def test_two_runs_give_identical_items(self):
        a, b = run(vb=F.q14_vb()), run(vb=F.q14_vb())
        self.assertEqual(json.dumps(a['items'], sort_keys=True), json.dumps(b['items'], sort_keys=True))


class WeaponsTable(unittest.TestCase):                 # Q14.1
    def test_a_weapon_the_product_fires_with_no_table_row_fails(self):
        K = F.q14_inputs()
        K['fx']['weapons']['mystery_gun'] = {}
        self.assertEqual(one(run(K=K), 'Q14.1', '/mystery_gun/')['result'], 'FAIL')

    def test_a_documented_tier_that_no_manual_item_confirms_fails(self):
        K = F.q14_inputs()
        K['weapons']['weapons']['rifle_ok'].update({'tier': 'documented', 'weak_source': False, 'tier_basis': 'claim_support_verified false'})
        r = one(run(K=K), 'Q14.1', '/rifle_ok/')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('re-match', r['reason'])

    def test_a_conflict_that_is_not_carried_as_a_range_fails(self):
        K = F.q14_inputs()
        K['weapons']['weapons']['rifle_ok']['conflicts'] = [{'id': 'C-X', 'positions': [{'value_yd': 1}]}]
        self.assertEqual(one(run(K=K), 'Q14.1', '/rifle_ok/')['result'], 'FAIL')

    def test_a_gap_row_is_not_a_table_row_for_a_weapon_the_product_fires(self):
        K = F.q14_inputs()
        K['weapons']['weapons']['rifle_ok'].update({'tier': 'gap', 'gap_ids': ['G17']})
        self.assertEqual(one(run(K=K), 'Q14.1', '/rifle_ok/')['result'], 'FAIL')


class Ranges(unittest.TestCase):                       # Q14.2
    def test_a_printed_range_that_no_cited_manual_item_prints_fails(self):
        D = F.q14_dump()
        D['ballistics']['rows'][2]['range_yd'] = 1900
        r = one(run(D=D), 'Q14.2', '@5')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('no cited manual item', r['reason'])

    def test_a_figure_that_is_not_in_the_ocr_text_of_the_manual_fails(self):
        r = one(run(ocr=F.FakeOcr(window='not_found')), 'Q14.2', '@5')
        self.assertEqual(r['result'], 'FAIL')

    def test_a_manual_text_that_is_not_on_the_machine_is_not_run_and_never_a_pass(self):
        r = one(run(ocr=F.FakeOcr(phrase='no_text')), 'Q14.2', '@5')
        self.assertEqual(r['result'], 'NOT-RUN')
        self.assertFalse(r['pass'])

    def test_an_extract_of_fifteen_words_or_more_is_not_a_documented_support(self):          # T-Q02-1, plan p. 134, E.6
        r = one(run(ocr=F.FakeOcr(phrase='long_quote')), 'Q14.2', '@5')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('longer than', r['reason'])

    def test_the_ocr_store_refuses_a_phrase_over_the_threshold_before_looking_for_it(self):
        store = Q.OcrStore(Env(out=tempfile.mkdtemp(prefix='q14-ocr-')), {}, max_words=14)
        self.assertEqual(store.phrase('X', ' '.join(['word'] * 15)), 'long_quote')
        self.assertEqual(store.phrase('X', ' '.join(['word'] * 14)), 'no_text')                    # a short phrase goes on to the text, which is not there

    def test_an_inverse_that_does_not_return_the_documented_elevation_fails(self):
        D = F.q14_dump()
        D['ballistics']['inverse'][1]['ok'] = False
        D['ballistics']['inverse'][1]['elev_back'] = 3.4
        self.assertEqual(one(run(D=D), 'Q14.2', '@inverse')['result'], 'FAIL')

    def test_an_impact_invented_beyond_the_table_fails(self):
        D = F.q14_dump()
        D['ballistics']['beyond'][0].update({'elevation_beyond': 5.4, 'impact_beyond': 'object'})
        self.assertEqual(one(run(D=D), 'Q14.2', '@inverse')['result'], 'FAIL')

    @staticmethod
    def _rifle_row(K):
        K['weapons']['artillery']['pieces']['3inch_ordnance_rifle'] = {'id': '3inch_ordnance_rifle', 'tier': 'inferred', 'weak_source': True, 'table_source_keys': ['Wiki-FieldArtACW'], 'conflicts': [], 'gap_ids': []}

    def _drawn_rifle(self):
        D = F.q14_dump()
        D['batteries'][0]['guns']['types'] = [{'type_id': '3inch_ordnance_rifle', 'count': 6, 'printed_type': 'six 3-inch'}]
        return D

    def test_a_drawn_piece_without_a_documented_table_fails_when_no_register_entry_covers_it(self):
        r = one(run(D=self._drawn_rifle(), mutate_k=self._rifle_row, gap_entries=dict(Q.GAP_ENTRIES, **{'per-elevation': []})), 'Q14.2', '/3inch_ordnance_rifle/gap')       # an injected register: the real one now has EG-0975
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('no register entry names this gap', r['reason'])

    def test_the_same_gap_is_covered_by_an_open_complete_register_entry_with_a_search_log_and_keeps_the_verdict_incomplete(self):
        root = tempfile.mkdtemp(prefix='q14-reg-')
        gov = os.path.join(root, 'docs', 'battle-theatre', 'GOVERNANCE')
        os.makedirs(os.path.join(gov, 'register', 'search_logs'))
        entry = {k: 'x' for k in ('title', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'marking', 'owner_q')}
        entry.update({'id': 'EG-TEST-1', 'rids': ['R04'], 'status': 'open'})
        F.dump_json(os.path.join(gov, 'register_index.json'), [entry])
        with open(os.path.join(gov, 'register', 'EG-TEST-1.md'), 'w') as f:
            f.write('x')
        F.dump_json(os.path.join(gov, 'register', 'search_logs', 'EG-TEST-1.json'), [{'source_id': 'FIELDART-1863', 'locator': 'p. 43', 'date_searched': '2026-11-15', 'result': 'negative', 'note': 'no table for rifles'}])
        out = run(D=self._drawn_rifle(), root=root, gap_entries={'per-elevation': ['EG-TEST-1'], 'rate': ['EG-TEST-1']}, mutate_k=self._rifle_row)
        r = one(out, 'Q14.2', '/3inch_ordnance_rifle/gap')
        self.assertEqual(r['result'], 'COVERED')
        self.assertFalse(r['pass'])
        self.assertIn(out['verdict'], ('INCOMPLETE',))            # K3: COVERED does not count toward a Q14 verdict
        self.assertFalse(r['evidence']['product_marking_checked'])

    def test_an_entry_without_a_search_log_does_not_cover_the_gap(self):
        root = tempfile.mkdtemp(prefix='q14-reg-')
        gov = os.path.join(root, 'docs', 'battle-theatre', 'GOVERNANCE')
        os.makedirs(os.path.join(gov, 'register'))
        entry = {k: 'x' for k in ('title', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'marking', 'owner_q')}
        entry.update({'id': 'EG-TEST-2', 'rids': ['R04'], 'status': 'open'})
        F.dump_json(os.path.join(gov, 'register_index.json'), [entry])
        r = one(run(D=self._drawn_rifle(), root=root, gap_entries={'per-elevation': ['EG-TEST-2'], 'rate': []}, mutate_k=self._rifle_row), 'Q14.2', '/3inch_ordnance_rifle/gap')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('search log', r['reason'])

    def test_a_projectile_event_beyond_the_documented_range_fails_and_one_inside_passes(self):
        D = F.q14_dump()
        D['events'] = [{'scenario': 'default', 'unit': 'us-b1', 'piece': 'napoleon_12pdr_m1857', 'round': 'shot', 'range_m': 1800.0, 'range_yd': 1968.5, 'elevation_deg': None, 'in_table': False, 'flight_s': None}]
        self.assertEqual(one(run(D=D), 'Q14.2', '/event/')['result'], 'FAIL')
        D['events'][0].update({'range_m': 900.0, 'range_yd': 984.3, 'elevation_deg': 2.4, 'in_table': True})
        self.assertEqual(one(run(D=D), 'Q14.2', '/event/')['result'], 'PASS')

    def test_with_no_projectile_event_the_domain_is_empty_and_the_item_is_blocked(self):
        D = F.q14_dump()
        D['events'] = []
        r = one(run(D=D), 'Q14.2', 'projectile-events')
        self.assertEqual(r['result'], 'BLOCKED-INPUT')
        self.assertTrue(r['reason'].startswith('input missing:'))


class Bands(unittest.TestCase):                        # Q14.3
    def test_a_round_that_contradicts_the_band_fails(self):
        D = F.q14_dump()
        D['events'] = [{'scenario': 'default', 'unit': 'us-b1', 'piece': 'napoleon_12pdr_m1857', 'round': 'canister', 'range_m': 900.0, 'range_yd': 984.3, 'elevation_deg': 2.4, 'in_table': True, 'flight_s': 2.0}]
        self.assertEqual(one(run(D=D), 'Q14.3', '/event/')['result'], 'FAIL')
        D['events'][0]['round'] = 'shot'
        self.assertEqual(one(run(D=D), 'Q14.3', '/event/')['result'], 'PASS')

    def test_a_double_canister_band_that_is_neither_in_the_manual_nor_carried_as_a_conflict_fails(self):
        K = F.q14_inputs()
        K['weapons']['artillery']['ammunition_choice']['range_bands_yd']['double_canister_inside'] = 100
        K['weapons']['artillery']['conflicts'] = []
        r = one(run(K=K), 'Q14.3', 'band-rule')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('double-canister', r['reason'])

    def test_a_canister_band_that_starts_elsewhere_than_the_manual_says_fails(self):
        K = F.q14_inputs()
        K['weapons']['artillery']['ammunition_choice']['range_bands_yd']['canister_inside'] = [500, 600]
        self.assertEqual(one(run(K=K), 'Q14.3', 'band-rule')['result'], 'FAIL')


class Rates(unittest.TestCase):                        # Q14.4
    def test_a_gun_that_fires_more_often_than_the_documented_maximum_fails(self):
        D = F.q14_dump()
        D['plans']['default'][0]['max_in_60s']['count'] = 4
        r = one(run(D=D), 'Q14.4', 'serve_guns')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('documented maximum', r['reason'])

    def test_a_gun_within_the_maximum_passes_only_when_the_manual_phrases_are_found_again(self):
        self.assertEqual(one(run(), 'Q14.4', 'serve_guns')['result'], 'PASS')
        self.assertEqual(one(run(ocr=F.FakeOcr(phrase='no_text')), 'Q14.4', 'serve_guns')['result'], 'NOT-RUN')

    def _musket(self, count):
        D = F.q14_dump()
        p = dict(D['plans']['default'][0], animator='us-inf', unit='us-inf', crew=False, activity='fire', mode='at_will', weapon='long_arm', n=300, cycle_min=20, cycle_max=30, max_in_60s={'count': count, 'figure': 1, 't_s': 5.0})
        D['plans']['default'] = [p]
        return D

    def test_a_musket_plan_above_the_plans_typical_figure_fails(self):
        r = one(run(D=self._musket(4)), 'Q14.4', ':fire/')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn("plan's typical figure", r['reason'])

    def test_a_musket_plan_inside_the_typical_figure_is_not_a_pass_because_no_maximum_is_documented(self):
        r = one(run(D=self._musket(3), gap_entries=dict(Q.GAP_ENTRIES, rate=[])), 'Q14.4', ':fire/')       # an injected register: the real one now has a search log for EG-ANIM-01
        self.assertFalse(r['pass'])
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('no documented maximum', r['reason'])
        r = one(run(D=self._musket(3)), 'Q14.4', ':fire/')              # with the real register: covered by the entry at L3, never a pass
        self.assertFalse(r['pass'])
        self.assertIn(r['result'], ('FAIL', 'COVERED'))

    def test_a_scan_item_reports_a_plan_that_exceeds_in_another_scenario(self):
        D = F.q14_dump()
        D['scenarios'] = ['default', 'sample-1']
        D['plans']['sample-1'] = [dict(D['plans']['default'][0], max_in_60s={'count': 4, 'figure': 0, 't_s': 1.0})]
        r = one(run(D=D), 'Q14.4', 'plans-scan/sample-1')
        self.assertEqual(r['result'], 'FAIL')

    def _musket_scan(self):
        D = F.q14_dump()
        D['scenarios'] = ['default', 'sample-1']
        m = dict(D['plans']['default'][0], weapon='long_arm', mode='file', activity='fire', animator='us-b1#m0', max_in_60s={'count': 3, 'figure': 0, 't_s': 1.0})
        D['plans']['sample-1'] = [m]
        return D

    def _register_root(self, eid, with_log=True):
        root = tempfile.mkdtemp(prefix='q14-reg-')
        gov = os.path.join(root, 'docs', 'battle-theatre', 'GOVERNANCE')
        os.makedirs(os.path.join(gov, 'register', 'search_logs'))
        entry = {k: 'x' for k in ('title', 'cat', 'desc', 'why', 'searched', 'subst', 'recon', 'tier', 'marking', 'owner_q')}
        entry.update({'id': eid, 'rids': ['R04'], 'status': 'open'})
        F.dump_json(os.path.join(gov, 'register_index.json'), [entry])
        with open(os.path.join(gov, 'register', eid + '.md'), 'w') as f:
            f.write('x')
        if with_log:
            F.dump_json(os.path.join(gov, 'register', 'search_logs', eid + '.json'), [{'source_id': 'HARDEE-1861a', 'locator': 'p. 1', 'date_searched': '2026-12-04', 'result': 'negative', 'note': '0 hits'}])
        return root

    def test_a_scan_item_of_another_scenario_that_rests_on_the_plans_typical_figure_is_covered_by_the_gap_entry_like_the_default_item_and_never_a_pass(self):
        # spec Q14.4 / X-46: an item that rests on a typical or lead-sourced figure is COVERED at best (it keeps the verdict INCOMPLETE)
        out = run(D=self._musket_scan(), root=self._register_root('EG-TEST-R'), gap_entries=dict(Q.GAP_ENTRIES, rate=['EG-TEST-R']))
        r = one(out, 'Q14.4', 'plans-scan/sample-1')
        self.assertEqual(r['result'], 'COVERED', r['reason'])
        self.assertFalse(r['pass'])
        self.assertNotEqual(out['verdict'], 'PASS')

    def test_a_scan_item_with_no_covering_entry_stays_blocked(self):
        r = one(run(D=self._musket_scan(), root=self._register_root('EG-TEST-S', with_log=False), gap_entries=dict(Q.GAP_ENTRIES, rate=['EG-TEST-S'])), 'Q14.4', 'plans-scan/sample-1')
        self.assertEqual(r['result'], 'BLOCKED-INPUT')
        r = one(run(D=self._musket_scan(), gap_entries=dict(Q.GAP_ENTRIES, rate=[])), 'Q14.4', 'plans-scan/sample-1')
        self.assertEqual(r['result'], 'BLOCKED-INPUT')

    def test_a_scan_item_with_a_plan_over_the_ceiling_still_fails_whatever_the_register_says(self):
        D = self._musket_scan()
        D['plans']['sample-1'][0]['max_in_60s']['count'] = 4
        r = one(run(D=D, root=self._register_root('EG-TEST-R'), gap_entries=dict(Q.GAP_ENTRIES, rate=['EG-TEST-R'])), 'Q14.4', 'plans-scan/sample-1')
        self.assertEqual(r['result'], 'FAIL')

    # review of f573c7bc: a scan item says "every plan stays inside the ceiling": with no ceiling at all (no manual item read, no printed typical figure) nothing was compared, so it is neither a PASS nor COVERED
    def test_a_scan_item_with_no_ceiling_for_a_gun_plan_is_blocked_never_a_pass(self):
        D = F.q14_dump()
        D['scenarios'] = ['default', 'sample-1']
        D['plans']['sample-1'] = [dict(D['plans']['default'][0], max_in_60s={'count': 40, 'figure': 0, 't_s': 1.0})]
        K = F.q14_inputs()
        for it in ('ART-FA-100', 'ART-GB-21'):
            K['items'].pop(it, None)
        r = one(run(D=D, K=K), 'Q14.4', 'plans-scan/sample-1')
        self.assertEqual(r['result'], 'BLOCKED-INPUT', r['reason'])
        self.assertFalse(r['pass'])

    def test_a_scan_item_with_no_typical_figure_for_a_musket_plan_is_blocked_not_covered(self):
        K = F.q14_inputs()
        K['weapons'].setdefault('ammunition', {})['rates_and_ranges'] = []
        r = one(run(D=self._musket_scan(), K=K, root=self._register_root('EG-TEST-R'), gap_entries=dict(Q.GAP_ENTRIES, rate=['EG-TEST-R'])), 'Q14.4', 'plans-scan/sample-1')
        self.assertEqual(r['result'], 'BLOCKED-INPUT', r['reason'])


D2, D3 = 31 * 1440, 32 * 1440                    # 1863-07-02 and 1863-07-03 as minutes since 1863-06-01


class Counts(unittest.TestCase):                       # Q14.5
    def test_no_verified_battery_table_blocks_the_count_but_keeps_layer_only_failures(self):
        out = run()
        r = one(out, 'Q14.5', '/us-b1/')
        self.assertEqual(r['result'], 'BLOCKED-INPUT')
        self.assertTrue(r['reason'].startswith('input missing:') and 'verified_batteries.json' in r['reason'])
        self.assertEqual(r['evidence']['layer_only_result'], 'PASS')

    def test_guns_in_the_world_that_differ_from_the_layer_count_fail(self):
        D = F.q14_dump()
        D['batteries'][0]['world']['guns'] = 5
        self.assertEqual(one(run(D=D), 'Q14.5', '/us-b1/')['result'], 'FAIL')

    def test_pieces_fired_for_a_battery_whose_guns_are_not_drawn_fail(self):
        D = F.q14_dump()
        D['batteries'][0]['guns'].update({'status': 'not_drawn', 'count': None, 'types': []})
        D['batteries'][0]['world']['guns'] = 0
        D['plans']['default'][0].update({'crew': False, 'animator': 'us-b1', 'n': 33})
        r = one(run(D=D), 'Q14.5', '/us-b1/')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('33', r['reason'])

    # DEC-Q20Q14-1: a documented fire window that names its pieces (gun-fire-record.json play_pieces) is the number the crowd driver serves
    def _windowed(self, fired, named):
        D = F.q14_dump()
        D['batteries'][0]['window_pieces'] = named
        D['plans']['default'][0].update({'crew': True, 'animator': 'us-b1', 'n': fired, 'activity': 'serve_guns', 'unit': 'us-b1'})
        return one(run(D=D), 'Q14.5', '/us-b1/')

    def test_pieces_fired_equal_to_the_pieces_a_window_names_pass_that_condition(self):
        c = self._windowed(4, [4])['evidence']['conditions']
        self.assertTrue([x for x in c if x['name'].startswith('the pieces whose fire')][0]['ok'])

    def test_pieces_fired_above_the_pieces_a_window_names_fail(self):          # negative control: an invented number is still refused
        r = self._windowed(5, [4])
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('names [4]', r['reason'])

    def test_fewer_pieces_fired_with_no_window_naming_them_fail(self):
        self.assertEqual(self._windowed(4, [])['result'], 'FAIL')

    def test_a_count_outside_the_verified_total_fails_and_inside_passes(self):
        self.assertEqual(one(run(vb=F.q14_vb(count=6)), 'Q14.5', '/us-b1/')['result'], 'PASS')
        self.assertEqual(one(run(vb=F.q14_vb(count=4)), 'Q14.5', '/us-b1/')['result'], 'FAIL')

    def test_a_battery_that_is_not_yet_on_the_field_on_a_date_of_the_table_fails(self):
        D = F.q14_dump()
        D['batteries'][0]['enter_min'] = 99999999
        self.assertEqual(one(run(D=D, vb=F.q14_vb()), 'Q14.5', '/us-b1/')['result'], 'FAIL')

    def test_a_type_the_verified_figures_do_not_allow_fails(self):
        D = F.q14_dump()
        D['batteries'][0]['guns']['types'] = [{'type_id': '3inch_ordnance_rifle', 'count': 6, 'printed_type': 'six 3-inch'}]
        self.assertEqual(one(run(D=D, vb=F.q14_vb()), 'Q14.5', '/us-b1/')['result'], 'FAIL')

    # ---- the table's `formations` block, date-less rows and explicit piece types (triage of Q14.5: 17 "no row" items, one refused type)
    def _formation_vb(self, count=6, date='1863-07-02'):
        vb = F.q14_vb(count=count, date=date)
        vb['formations'] = {'us-b1': vb['batteries'].pop('us-b1')}
        vb['formations']['us-b1']['level'] = 'artillery_battalion'
        return vb

    def test_a_battalion_leaf_whose_row_is_in_the_formations_block_is_compared_not_blocked(self):
        self.assertEqual(one(run(vb=self._formation_vb(count=6)), 'Q14.5', '/us-b1/')['result'], 'PASS')
        r = one(run(vb=self._formation_vb(count=4)), 'Q14.5', '/us-b1/')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('count equals a verified total', r['reason'])

    def test_a_battery_row_wins_over_a_formation_row_of_the_same_id(self):
        vb = self._formation_vb(count=4)
        vb['batteries']['us-b1'] = F.q14_vb(count=6)['batteries']['us-b1']
        self.assertEqual(one(run(vb=vb), 'Q14.5', '/us-b1/')['result'], 'PASS')

    def test_a_date_less_row_is_the_stated_figure_for_any_time_the_unit_is_on_the_field(self):
        self.assertEqual(one(run(vb=F.q14_vb(count=6, date='undated')), 'Q14.5', '/us-b1/')['result'], 'PASS')
        self.assertEqual(one(run(vb=F.q14_vb(count=4, date='undated')), 'Q14.5', '/us-b1/')['result'], 'FAIL')
        D = F.q14_dump()
        D['batteries'][0]['guns'].update({'status': 'not_drawn', 'count': None, 'types': []})
        D['batteries'][0]['world']['guns'] = 0
        D['plans']['default'] = []
        self.assertEqual(one(run(D=D, vb=F.q14_vb(count=6, date='undated')), 'Q14.5', '/us-b1/')['result'], 'FAIL')

    def test_a_date_less_row_does_not_hold_for_a_unit_that_never_enters_the_field(self):
        # the date-less figure holds only "at any time the unit is on the field": a unit with no entry minute is not on it, so even a row whose count matches the layer fails
        D = F.q14_dump()
        D['batteries'][0]['enter_min'] = None
        r = one(run(D=D, vb=F.q14_vb(count=6, date='undated')), 'Q14.5', '/us-b1/')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('count equals a verified total', r['reason'])

    def test_a_type_the_table_names_explicitly_is_allowed_and_one_it_does_not_name_still_fails(self):
        vb = F.q14_vb()
        vb['batteries']['us-b1']['guns'][0]['pieces'] = [{'printed': 'four James rifles', 'count': 4, 'type_id': '14pdr_james_rifle', 'type_candidates': []},
                                                         {'printed': 'two howitzers', 'count': 2, 'type_id': None, 'type_candidates': ['12pdr_howitzer']}]
        D = F.q14_dump()
        D['batteries'][0]['guns']['types'] = [{'type_id': '14pdr_james_rifle', 'count': 4, 'printed_type': 'four James rifles'}, {'type_id': '12pdr_howitzer', 'count': 2, 'printed_type': 'two howitzers'}]
        self.assertEqual(one(run(D=D, vb=vb), 'Q14.5', '/us-b1/')['result'], 'PASS')
        D['batteries'][0]['guns']['types'][0]['type_id'] = '3inch_ordnance_rifle'
        self.assertEqual(one(run(D=D, vb=vb), 'Q14.5', '/us-b1/')['result'], 'FAIL')

    # ---- guns by date (DEC-DELEG-K K7): a battery with a dated schedule is compared on each table date with the count of THAT date
    def _two_dates(self, c2=6, c3=4):
        vb = F.q14_vb(count=c2, date='1863-07-02')
        row = vb['batteries']['us-b1']
        row['range_by_date']['1863-07-03'] = {'present': {'low': c3, 'high': c3, 'lines': 1}}
        row['guns'].append({'as_of': '1863-07-03', 'state': 'present', 'pieces': row['guns'][0]['pieces'], 'total': c3, 'tier': 'documented'})
        return vb

    def _scheduled(self, steps, count=6):
        D = F.q14_dump()
        D['batteries'][0]['guns']['count'] = count
        D['batteries'][0]['world']['guns'] = count
        D['plans']['default'][0]['n'] = count
        D['batteries'][0]['guns']['schedule'] = {'steps': [{'from_min': m, 'count': c} for m, c in steps], 'transitions': [], 'tier': 'inferred'}
        return D

    def test_a_scheduled_battery_whose_count_on_each_date_equals_that_dates_figure_passes(self):
        D = self._scheduled([(D2, 6), (D3, 4)])
        self.assertEqual(one(run(D=D, vb=self._two_dates()), 'Q14.5', '/us-b1/')['result'], 'PASS')

    def test_a_scheduled_count_outside_the_range_of_one_date_fails(self):
        D = self._scheduled([(D2, 6), (D3, 5)])         # 5 on 3 July, the table says 4
        r = one(run(D=D, vb=self._two_dates()), 'Q14.5', '/us-b1/')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('count equals a verified total', r['reason'])

    def test_a_count_correct_on_one_date_used_on_another_fails(self):
        D = self._scheduled([(D2, 4), (D3, 6)])         # the figures of the two dates swapped
        self.assertEqual(one(run(D=D, vb=self._two_dates()), 'Q14.5', '/us-b1/')['result'], 'FAIL')
        D = self._scheduled([(D2, 6)])                  # 6 held on 3 July too
        self.assertEqual(one(run(D=D, vb=self._two_dates()), 'Q14.5', '/us-b1/')['result'], 'FAIL')

    def test_a_battery_without_a_schedule_keeps_one_count_for_every_date(self):
        r = one(run(vb=self._two_dates()), 'Q14.5', '/us-b1/')   # one count of 6 against 6 and 4
        self.assertEqual(r['result'], 'FAIL')

    def test_every_day_of_a_multi_day_key_is_checked(self):
        vb = F.q14_vb(count=6, date='1863-07-02/1863-07-03')
        vb['batteries']['us-b1']['range_by_date']['1863-07-02/1863-07-03'] = {'present': {'low': 4, 'high': 6, 'lines': 1}}
        self.assertEqual(one(run(D=self._scheduled([(D2, 6), (D3, 4)]), vb=vb), 'Q14.5', '/us-b1/')['result'], 'PASS')
        self.assertEqual(one(run(D=self._scheduled([(D2, 6), (D3, 3)]), vb=vb), 'Q14.5', '/us-b1/')['result'], 'FAIL')

    def test_a_step_that_begins_inside_a_table_day_is_checked_on_that_day(self):
        D = self._scheduled([(D2, 4), (D3 + 600, 6)], count=6)   # 4, then 6 from 10:00 on 3 July: the 6 is on the field on a day whose figure is 4
        self.assertEqual(one(run(D=D, vb=self._two_dates(c2=4, c3=4)), 'Q14.5', '/us-b1/')['result'], 'FAIL')

    # ---- Triage Q14C: the guns ENGAGED are a part of the guns PRESENT: a battalion with 13 present and 3 engaged has 13 on the field
    def _present_engaged(self, present=13, engaged=3):
        vb = F.q14_vb(count=present, date='1863-07-02/1863-07-03')
        row = vb['batteries']['us-b1']
        row['range_by_date']['1863-07-01/1863-07-03'] = {'engaged': {'low': engaged, 'high': engaged, 'lines': 1}}
        row['guns'].append({'as_of': '1863-07-01/1863-07-03', 'state': 'engaged', 'pieces': row['guns'][0]['pieces'], 'total': engaged, 'tier': 'inferred'})
        return vb

    def _drawn(self, n):
        D = F.q14_dump()
        D['batteries'][0]['guns']['count'] = n
        D['batteries'][0]['world']['guns'] = n
        D['plans']['default'][0]['n'] = n
        return D

    def test_a_battery_with_present_figures_is_compared_with_them_the_guns_engaged_are_a_floor_not_a_rival_count(self):
        r = one(run(D=self._drawn(13), vb=self._present_engaged(13, 3)), 'Q14.5', '/us-b1/')
        self.assertEqual(r['result'], 'PASS', r['reason'])

    def test_drawing_the_engaged_number_when_more_guns_are_present_fails(self):
        r = one(run(D=self._drawn(3), vb=self._present_engaged(13, 3)), 'Q14.5', '/us-b1/')
        self.assertEqual(r['result'], 'FAIL')

    def test_fewer_guns_drawn_than_the_guns_engaged_fails_even_where_the_present_range_allows_it(self):
        vb = self._present_engaged(13, 3)
        vb['batteries']['us-b1']['range_by_date']['1863-07-02/1863-07-03']['present'].update({'low': 2, 'high': 13})     # present: 2 to 13, engaged: 3
        self.assertEqual(one(run(D=self._drawn(3), vb=vb), 'Q14.5', '/us-b1/')['result'], 'PASS')
        r = one(run(D=self._drawn(2), vb=vb), 'Q14.5', '/us-b1/')
        self.assertEqual(r['result'], 'FAIL')

    def test_a_key_that_states_only_a_loss_is_no_count_of_the_guns_present_and_stays_unsatisfiable_as_before(self):
        vb = self._present_engaged(13, 3)
        vb['batteries']['us-b1']['range_by_date']['1863-07-03'] = {'lost': {'low': 2, 'high': 2, 'lines': 1}}
        self.assertEqual(one(run(D=self._drawn(13), vb=vb), 'Q14.5', '/us-b1/')['result'], 'FAIL')

    def test_a_battery_with_engaged_figures_only_is_still_compared_with_them_as_counts(self):
        vb = F.q14_vb(count=6, date='1863-07-02', state='engaged')
        self.assertEqual(one(run(vb=vb), 'Q14.5', '/us-b1/')['result'], 'PASS')
        self.assertEqual(one(run(D=self._drawn(5), vb=vb), 'Q14.5', '/us-b1/')['result'], 'FAIL')

    # ---- Review of f573c7bc: an UNDATED present figure (Pendleton, "after Gettysburg": what a battalion has after the campaign) is no count of the battle days; a dated battalion figure that says another count is a source conflict
    def _disagreeing(self, undated=11, dated=15, section=6, as_of='1863-07-02/1863-07-03'):
        vb = F.q14_vb(count=undated, date='undated')
        row = vb['batteries']['us-b1']
        ln = lambda a, n, sc, tier: {'as_of': a, 'state': 'present', 'scope': sc, 'pieces': [{'printed': '%d guns' % n, 'count': n, 'type_candidates': ['napoleon_12pdr_m1857']}], 'total': n, 'tier': tier, 'evidence_ids': ['e%s%d' % (a or 'u', n)]}  # noqa: E731
        row['guns'] = [ln(None, undated, 'battalion', 'documented'), ln(as_of, dated, 'battalion', 'inferred')] + ([ln(as_of, section, 'section', 'inferred')] if section else [])
        row['range_by_date'] = {'undated': {'present': {'low': undated, 'high': undated, 'lines': 1}}, as_of: {'present': {'low': min(dated, section or dated), 'high': dated, 'lines': 2 if section else 1}}}
        return vb

    def test_an_undated_present_figure_that_disagrees_with_a_dated_battalion_figure_of_the_battle_fails_whatever_the_layer_draws(self):
        for n in (11, 15, 0):       # the lower figure, the higher figure (both inside the merged range 6 to 15), nothing
            r = one(run(D=self._drawn(n), vb=self._disagreeing()), 'Q14.5', '/us-b1/')
            self.assertEqual(r['result'], 'FAIL', (n, r['reason']))
        r = one(run(D=self._drawn(11), vb=self._disagreeing()), 'Q14.5', '/us-b1/')
        self.assertIn('disagree', r['reason'])

    def test_a_disagreement_that_the_layer_carries_as_selectable_alternatives_with_no_guns_drawn_is_not_a_silent_choice(self):
        D = self._drawn(0)
        D['batteries'][0]['guns'].update({'status': 'not_drawn', 'count': None})
        D['batteries'][0]['world']['guns'] = 0
        D['batteries'][0]['guns']['alternatives'] = {'default': None, 'selectable': True, 'agree_on_count': False, 'ids': ['a', 'b'], 'total_by_id': {'a': 11, 'b': 15}}
        r = one(run(D=D, vb=self._disagreeing()), 'Q14.5', '/us-b1/')
        self.assertEqual(r['result'], 'FAIL')           # the default view is the owner's: the item stays failing, honestly
        self.assertIn('alternatives', r['reason'])

    def test_equal_counts_a_section_and_a_date_outside_the_battle_are_no_disagreement(self):
        self.assertEqual(one(run(D=self._drawn(13), vb=self._disagreeing(13, 13)), 'Q14.5', '/us-b1/')['result'], 'PASS')
        self.assertEqual(one(run(D=self._drawn(11), vb=self._disagreeing(11, 11, section=6)), 'Q14.5', '/us-b1/')['result'], 'PASS')
        vb = self._disagreeing(16, 13, section=0, as_of='1863-06-05')                 # a figure of 5 June is not a count of the battle days
        self.assertEqual(Q.present_disagreement(vb['batteries']['us-b1']), None)

    def test_an_unverified_row_is_blocked_not_failed(self):
        vb = F.q14_vb()
        vb['batteries']['us-b1'].update({'unverified': True, 'range_by_date': {}})
        self.assertEqual(one(run(vb=vb), 'Q14.5', '/us-b1/')['result'], 'BLOCKED-INPUT')

    def test_an_army_total_outside_the_plans_printed_range_fails(self):
        D = F.q14_dump()
        D['drawn_guns'] = {'union': 124, 'confederate': 0}
        out = run(D=D)
        self.assertEqual(one(out, 'Q14.5', 'army-total/US')['result'], 'FAIL')
        self.assertEqual(one(out, 'Q14.5', 'army-total/CS')['result'], 'FAIL')
        self.assertEqual(out['verdict'], 'FAIL')

    def test_the_plans_printed_range_is_read_from_its_text_and_an_unreadable_text_blocks(self):
        K = F.q14_inputs()
        K['plan'] = 'nothing here'
        self.assertEqual(one(run(K=K), 'Q14.5', 'army-total/US')['result'], 'BLOCKED-INPUT')

    def test_an_emplacement_with_no_machine_record_is_blocked(self):
        K = F.q14_inputs()
        K['structures'] = {'structures': [{'id': 'G-03', 'description': 'Lunettes of the Cemetery Hill batteries', 'time_printed': 'Jul 1 evening', 'emplacement_class': 'prepared'}]}
        r = one(run(K=K), 'Q14.5', '/G-03/')
        self.assertEqual(r['result'], 'BLOCKED-INPUT')


# ---------------------------------------------------------------------------------------------------------------------------------------------- Q14.5 per emplacement
sys.path.insert(0, os.path.join(F.ROOT, 'tools', 'bt'))
import kit_emplacements as KE  # noqa: E402
import q14_emplacements as EM  # noqa: E402


def unit(uid, name, commander=None, level='battery', parent='us-art', tier='documented'):
    return {'id': uid, 'name': name, 'level': level, 'arm': 'artillery', 'parent': parent, 'commanders_printed': [], 'commanders_verified': ([{'name': commander, 'tier': tier, 'evidence_ids': ['ev-' + uid]}] if commander else [])}


def bat(uid, name, count=6, types=('napoleon_12pdr_m1857',), enter=31 * 1440 + 100, army='US', parent='us-art'):
    g = {'status': 'drawn' if count is not None else 'not_drawn', 'count': count, 'types': [{'type_id': t, 'count': count, 'printed_type': t} for t in types], 'printed': None, 'kit_battery': None, 'tier': 'documented', 'weak_source': False, 'sources': [], 'reason': None, 'schedule': None}
    return {'id': uid, 'name': name, 'army': army, 'level': 'battery', 'parent': parent, 'status': 'on_field', 'drawn': True, 'render': 'moving', 'strength_drawn': 100, 'enter_min': enter, 'guns': g, 'world': {'guns': count or 0, 'crew_groups': 0, 'crew_total': 0}}


def erow(rid, refs, total=None, n_batteries=None, pool='refs', side='US', days=(31,)):
    return {'id': rid, 'refs': refs, 'total': total, 'n_batteries': n_batteries, 'pool': pool, 'side': side, 'days': [{'day': d, 'date': 'x', 'printed': 'x'} for d in days], 'not_compared': [], 'printed': {}}


def emp_world():
    """A roster of one brigade, three batteries (two with the commander Smith: a collision) and a battalion, the layer's unit for each, and the plan's own kit table."""
    roster = [unit('us-art', 'Artillery Hazard', 'John G. Hazard', 'artillery_brigade', 'us-corps'), unit('us-b1', '4th NY', 'James E. Smith'), unit('us-b2', '9th MA', 'John Bigelow'), unit('us-b4', '15th NY', 'Patrick Smith'),
              unit('us-bn', "Latimer's", 'J. W. Latimer', 'artillery_battalion', 'us-corps')]
    bats = [bat('us-b1', '4th NY', 6, ('10pdr_parrott',)), bat('us-b2', '9th MA', 6), bat('us-b4', '15th NY', 4), bat('us-bn', "Latimer's", 16, (), parent='us-corps')]
    kit = [{'id': 'US.ART.Calef', 'name': '2nd US A', 'commanders_printed': 'Calef'}]
    return roster, bats, kit


def emp_vb(bats, date='1863-07-02', cites=None, drop=()):
    """A verified battery table with a row for every drawn battery (its own count on `date`, the types it draws as candidates, a cite of its own unless `cites` maps the id to a shared one): no per-battery item is BLOCKED for want of a row."""
    rows = {}
    for b in bats:
        g = b['guns']
        if g.get('count') is None or b['id'] in drop:
            continue
        cite = (cites or {}).get(b['id']) or {'id': 'ev-' + b['id'], 'source_id': 'OR27-1', 'report_id': 'R-' + b['id'], 'printed_page': 1, 'offset': 1000 + len(rows)}
        rows[b['id']] = {'name': b['name'], 'status': 'verified', 'unverified': False, 'range_by_date': {date: {'present': {'low': g['count'], 'high': g['count'], 'lines': 1}}},
                         'guns': [{'as_of': date, 'state': 'present', 'scope': 'battery', 'pieces': [{'printed': 'x', 'count': g['count'], 'type_candidates': [t['type_id'] for t in g['types']]}], 'total': g['count'], 'tier': 'documented', 'cite': cite}]}
    return {'schema': 'kit-verified-batteries-1', 'batteries': rows, 'formations': {}}


def run_emp(rows, roster=None, bats=None, kit=None, vb=None, drop=(), type_classes=None):
    r0, b0, k0 = emp_world()
    roster, bats, kit = roster if roster is not None else r0, bats if bats is not None else b0, kit if kit is not None else k0
    if vb is None:
        vb = emp_vb(bats)

    def mk(K):
        K['structures'] = {'structures': [{'id': r['id'], 'description': 'd', 'time_printed': 't', 'emplacement_class': 'improvised'} for r in rows]}
        K['roster'], K['kitbat'] = {'units': roster}, {'batteries': {k['id']: k for k in kit}}
        K['emp'] = {'type_classes': type_classes or {'rifled': ['10pdr_parrott']}, 'emplacements': [r for r in rows if r['id'] not in drop]}
    D = F.q14_dump()
    D['batteries'] = bats
    return run(D=D, mutate_k=mk, vb=vb)


def ref(rid='G-90.1', printed='Smith 4th NY', regiment='4th NY', battery=None, commanders=('Smith',), guns=None, **kw):
    return KE.B(rid, printed, regiment, battery, list(commanders), guns, **kw)


class Emplacements(unittest.TestCase):                   # Q14.5 per emplacement G-01 .. G-18 (q14_emplacements.py)
    def one(self, rows, **kw):
        return one(run_emp(rows, **kw), 'Q14.5', '/%s/' % rows[0]['id'])

    def test_a_named_battery_with_both_anchors_the_printed_count_and_type_passes_and_says_the_mapping_is_inferred(self):
        r = self.one([erow('G-90', [ref(guns=KE.GUNS('six 10-pdr Parrotts', 6, ['10pdr_parrott']))])])
        self.assertEqual(r['result'], 'PASS', r['reason'])
        self.assertIn('inferred', r['reason'])
        self.assertEqual(r['evidence']['mapping_tier'], 'inferred')
        self.assertEqual(r['evidence']['refs'][0]['units'], ['us-b1'])
        self.assertTrue(r['evidence']['refs'][0]['anchors']['us-b1']['commander']['evidence_ids'])

    def test_a_wrong_mapping_cannot_pass_designation_of_one_unit_commander_of_another(self):
        for kit in ([], [{'id': 'US.ART.X', 'name': '4th NY', 'commanders_printed': 'Bigelow'}]):
            r = self.one([erow('G-90', [ref(commanders=('Bigelow',))])], kit=kit)              # the row prints 4th NY and Bigelow: no roster unit is both
            self.assertNotEqual(r['result'], 'PASS')
            self.assertEqual(r['evidence']['refs'][0]['units'], [])

    def test_a_commander_alone_that_two_units_share_is_ambiguous_and_blocks_it_never_chooses(self):
        r = self.one([erow('G-90', [ref(regiment=None, commanders=('Smith',), printed='Smith')])])
        self.assertEqual(r['result'], 'BLOCKED-INPUT')
        self.assertEqual(sorted(r['evidence']['refs'][0]['candidates']), ['us-b1', 'us-b4'])
        self.assertEqual(r['evidence']['refs'][0]['units'], [])

    def test_a_reference_that_expects_two_units_and_finds_one_blocks(self):
        r = self.one([erow('G-90', [ref(regiment=None, commanders=('Bigelow',), printed='Bigelow', expect_units=2)])])
        self.assertEqual(r['result'], 'BLOCKED-INPUT')
        self.assertEqual(r['evidence']['refs'][0]['status'], 'ambiguous')                                     # one of two expected is neither resolved nor absent
        self.assertEqual(r['evidence']['refs'][0]['units'], [])

    def test_a_printed_count_the_product_does_not_draw_fails(self):
        r = self.one([erow('G-90', [ref(guns=KE.GUNS('four 10-pdr Parrotts', 4, ['10pdr_parrott']))])])
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('draws 6 guns', r['reason'])

    def test_a_printed_type_the_product_does_not_draw_fails(self):
        r = self.one([erow('G-90', [ref(guns=KE.GUNS('six Napoleons', 6, ['napoleon_12pdr_m1857']))])])
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('not among the printed type', r['reason'])

    # ---- Triage Q14C: a printed count BY CLASS ("ten rifled guns") is compared with the guns of that class of the battalion, not with all its guns
    def _class_world(self, comp):
        roster, bats, kit = emp_world()
        bats = [dict(b, guns=dict(b['guns'])) for b in bats]
        bats[0]['guns']['composition'] = comp
        return roster, bats, kit

    def _class_row(self, n):
        return erow('G-90', [ref(guns=KE.GUNS('%d rifled guns' % n, n, None, 'rifled'))])

    def test_a_count_by_class_is_the_count_of_that_class_in_the_composition_not_the_total(self):
        comp = [{'count': 4, 'type_id': '10pdr_parrott', 'type_candidates': [], 'printed': 'p'}, {'count': 2, 'type_id': 'napoleon_12pdr_m1857', 'type_candidates': [], 'printed': 'n'}]
        roster, bats, kit = self._class_world(comp)
        r = self.one([self._class_row(4)], roster=roster, bats=bats, kit=kit)            # 4 rifled of 6 drawn: the row's four
        self.assertEqual(r['result'], 'PASS', r['reason'])
        r = self.one([self._class_row(6)], roster=roster, bats=bats, kit=kit)            # the total is 6 but the class count is 4
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('4 rifled guns', r['reason'])

    def test_a_count_by_class_with_no_composition_or_a_type_partly_in_the_class_blocks_never_fails_on_the_total(self):
        roster, bats, kit = self._class_world(None)
        self.assertEqual(self.one([self._class_row(4)], roster=roster, bats=bats, kit=kit)['result'], 'BLOCKED-INPUT')
        roster, bats, kit = self._class_world([{'count': 6, 'type_id': None, 'type_candidates': ['10pdr_parrott', 'napoleon_12pdr_m1857'], 'printed': 'x'}])
        r = self.one([self._class_row(6)], roster=roster, bats=bats, kit=kit)
        self.assertEqual(r['result'], 'BLOCKED-INPUT')
        self.assertIn('partly inside', r['reason'])

    # review of f573c7bc, G-15 "ten rifled guns" of Carter's battalion (4 Parrotts + 6 three-inch rifles of two candidate types + 6 Napoleons = 16): the layer must draw exactly ten of the class
    RIFLED = {'rifled': ['10pdr_parrott', '14pdr_james_rifle', '20pdr_parrott', '3inch_navy_rifle', '3inch_ordnance_rifle', '12pdr_whitworth', 'blakely_12pdr', 'ames_rifled_bronze_napoleon']}    # the plan's kit table (kit/emplacement_guns.json)

    def _battalion(self, comp):
        roster, bats, kit = emp_world()
        n = sum(x['count'] for x in comp)
        bats = list(bats)
        bats[3] = dict(bats[3], guns=dict(bats[3]['guns'], count=n, types=[], composition=comp), world={'guns': n, 'crew_groups': 0, 'crew_total': 0})
        return roster, bats, kit

    def _ten(self, comp):
        roster, bats, kit = self._battalion(comp)
        row = erow('G-90', [ref(regiment=None, commanders=('Latimer',), printed="Latimer's", level='battalion', guns=KE.GUNS('Ten rifled guns', 10, None, 'rifled'))])
        return self.one([row], roster=roster, bats=bats, kit=kit, type_classes=self.RIFLED)

    def _carter(self, parrotts=4, three_inch=6, napoleons=6):
        n = [('10pdr_parrott', None, parrotts), (None, ['3inch_ordnance_rifle', '3inch_navy_rifle'], three_inch), ('napoleon_12pdr_m1857', None, napoleons)]
        return [{'count': c, 'type_id': t, 'type_candidates': cand or [], 'printed': 'p'} for t, cand, c in n if c]

    def test_ten_rifled_guns_pass_at_ten_and_fail_at_nine_and_at_eleven(self):
        for args, want in (((4, 6, 6), 'PASS'), ((4, 5, 7), 'FAIL'), ((5, 6, 5), 'FAIL'), ((3, 6, 7), 'FAIL'), ((4, 7, 5), 'FAIL'), ((10, 0, 6), 'PASS'), ((0, 10, 6), 'PASS')):
            r = self._ten(self._carter(*args))
            self.assertEqual(r['result'], want, (args, r['reason']))

    def test_a_smoothbore_napoleon_is_not_a_rifled_gun_and_a_piece_of_no_known_type_blocks_never_counts_as_outside(self):
        self.assertEqual(self._ten(self._carter(0, 0, 10))['result'], 'FAIL')                     # ten Napoleons, no rifled gun
        r = self._ten([{'count': 10, 'type_id': '10pdr_parrott', 'type_candidates': [], 'printed': 'p'}, {'count': 2, 'type_id': None, 'type_candidates': [], 'printed': 'unknown'}])
        self.assertEqual(r['result'], 'BLOCKED-INPUT', r['reason'])                              # the two guns of no known type could be rifled: ten is not shown

    def test_a_printed_type_the_layer_leaves_open_blocks(self):
        r = self.one([erow('G-90', [ref(regiment=None, commanders=('Latimer',), printed="Latimer's", level='battalion', guns=KE.GUNS('sixteen rifles', 16, ['10pdr_parrott']))])])
        self.assertEqual(r['result'], 'BLOCKED-INPUT')
        self.assertIn('leaves the type open', r['reason'])

    def test_a_named_battery_the_product_draws_no_guns_for_fails(self):
        bats = [bat('us-b1', '4th NY', None, ()), emp_world()[1][1]]
        r = self.one([erow('G-90', [ref()])], bats=bats)
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('draws no guns', r['reason'])

    def test_a_battery_not_on_the_field_by_the_printed_day_fails(self):
        bats = [bat('us-b1', '4th NY', 6, ('10pdr_parrott',), enter=32 * 1440 + 5), emp_world()[1][1]]
        r = self.one([erow('G-90', [ref()], days=(31,))], bats=bats)
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('not on the field', r['reason'])

    def test_a_battery_the_kit_table_lists_and_the_roster_lacks_fails_while_an_unknown_name_blocks(self):
        calef = KE.B('G-90.1', 'Calef, Battery A, 2nd US', '2nd US', 'A', ['Calef'])
        self.assertEqual(self.one([erow('G-90', [calef])])['result'], 'FAIL')
        self.assertEqual(self.one([erow('G-90', [calef])], kit=[])['result'], 'BLOCKED-INPUT')

    def test_a_unit_that_is_not_under_the_container_the_row_names_is_not_used(self):
        cont = KE.B('G-90.0', 'Latimer', commanders=['Latimer'], level='battalion')
        r = self.one([erow('G-90', [cont, ref(container='G-90.0')])])                  # us-b1 is a child of us-art, not of Latimer's battalion
        self.assertEqual(r['result'], 'BLOCKED-INPUT')
        self.assertIn('not under the container', r['reason'])

    def test_a_failing_per_battery_comparison_fails_the_emplacement(self):
        out = run_emp([erow('G-90', [ref(guns=KE.GUNS('six 10-pdr Parrotts', 6, ['10pdr_parrott']))])], vb=F.q14_vb(count=4))
        self.assertEqual(one(out, 'Q14.5', '/us-b1/')['result'], 'FAIL')
        r = one(out, 'Q14.5', '/G-90/')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('verified battery table FAILs', r['reason'])

    def test_a_formation_pool_with_the_printed_number_of_batteries_and_a_total_inside_passes(self):
        row = erow('G-90', [KE.B('G-90.1', 'Hazard', commanders=['Hazard'], level='brigade')], total=dict(printed='10-12 guns', lo=10, hi=12, approx=False), n_batteries=dict(printed='two batteries', n=2), pool='children')
        bats = [bat('us-b1', '4th NY', 6), bat('us-b2', '9th MA', 6)]
        self.assertEqual(self.one([row], bats=bats)['result'], 'PASS')
        self.assertEqual(self.one([dict(row, total=dict(printed='6-8 guns', lo=6, hi=8, approx=False))], bats=bats)['result'], 'FAIL')                       # the two batteries draw 12
        self.assertEqual(self.one([row], bats=bats[:1])['result'], 'FAIL')                                                                                    # one battery on the field where two are printed
        wide = dict(row, total=dict(printed='6-12 guns', lo=6, hi=12, approx=False))
        r1 = self.one([wide], bats=bats[:1])                                                                                                                      # the one battery's guns sit inside the total; the number of batteries alone fails it
        self.assertEqual(r1['result'], 'FAIL')
        self.assertIn('two batteries', r1['reason'])
        self.assertEqual(self.one([row], bats=bats + [bat('us-b4', '15th NY', 4)])['result'], 'BLOCKED-INPUT')                                                 # three on the field, the row names two: membership unknown

    def test_a_line_pool_fails_only_when_the_whole_side_draws_fewer_guns_than_the_lowest_printed_figure(self):
        row = erow('G-91', [], total=dict(printed='80 to 120 guns', lo=80, hi=120, approx=False), pool='side', side='US', days=(32,))
        self.assertEqual(self.one([row])['result'], 'FAIL')
        many = [bat('us-m%d' % i, 'x%d' % i, 6) for i in range(20)]
        self.assertEqual(self.one([row], bats=many)['result'], 'BLOCKED-INPUT')                                  # 120 drawn: no unit is named, so nothing is decided
        cs = [dict(b, army='CS') for b in many]
        self.assertEqual(self.one([row], bats=cs)['result'], 'FAIL')                                              # the other side's guns are not this side's

    def test_a_total_of_the_named_units_outside_the_printed_figure_fails_and_inside_it_passes(self):
        lat = KE.B('G-90.1', "Latimer's battalion", commanders=['Latimer'], level='battalion')
        self.assertEqual(self.one([erow('G-90', [lat], total=dict(printed='about 16 guns', lo=16, hi=16, approx=True))])['result'], 'PASS')
        r = self.one([erow('G-90', [lat], total=dict(printed='about 20 guns', lo=20, hi=20, approx=True))])
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('about 20 guns', r['reason'])

    def test_a_printed_number_of_batteries_that_the_roster_does_not_resolve_to_fails(self):
        cont = KE.B('G-90.0', "Hazard's brigade", commanders=['Hazard'], level='brigade')
        members = [KE.B('G-90.%d' % (i + 1), n, n, None, [c], container='G-90.0') for i, (n, c) in enumerate((('4th NY', 'Smith'), ('9th MA', 'Bigelow')))]
        row = erow('G-90', [cont] + members, n_batteries=dict(printed='two batteries', n=2))
        self.assertEqual(self.one([row])['result'], 'PASS')
        self.assertEqual(self.one([dict(row, n_batteries=dict(printed='three batteries', n=3))])['result'], 'FAIL')

    def test_a_row_that_prints_nothing_comparable_blocks(self):
        self.assertEqual(self.one([erow('G-92', [])])['result'], 'BLOCKED-INPUT')

    def test_without_the_machine_record_the_item_is_blocked_with_the_old_reason(self):
        r = self.one([erow('G-90', [ref()])], drop=('G-90',))
        self.assertEqual(r['result'], 'BLOCKED-INPUT')
        self.assertIn('no machine record', r['reason'])

    def test_the_resolver_matches_a_designation_by_the_plans_own_abbreviations_and_a_surname_by_its_last_word(self):
        self.assertEqual(EM.norm_name('9th Mass.'), EM.norm_name('9th MA'))
        self.assertEqual(EM.norm_name('1st Pennsylvania F&G'), EM.norm_name('1st PA F&G'))
        self.assertNotEqual(EM.norm_name('4th NY'), EM.norm_name('4th US'))
        self.assertEqual(EM.surname('P. Woolfolk, jr.'), 'woolfolk')
        self.assertEqual(EM.surname('John G. Hazard'), 'hazard')

    # ---- review of 9bbbe9bc (independent adversarial review): holes found and closed
    def test_a_per_battery_item_that_is_blocked_blocks_the_emplacement_it_never_passes_on_a_missing_table_row(self):
        rows = [erow('G-90', [ref(guns=KE.GUNS('six 10-pdr Parrotts', 6, ['10pdr_parrott']))])]
        self.assertEqual(self.one(rows)['result'], 'PASS')
        bats = emp_world()[1]
        r = self.one(rows, vb=emp_vb(bats, drop=('us-b1',)))                                    # the verified table has no row for the battery: its per-battery item is BLOCKED-INPUT
        self.assertEqual(one(run_emp(rows, vb=emp_vb(bats, drop=('us-b1',))), 'Q14.5', '/us-b1/')['result'], 'BLOCKED-INPUT')
        self.assertEqual(r['result'], 'BLOCKED-INPUT')
        self.assertIn('verified battery table', r['reason'])
        self.assertEqual(self.one(rows, vb={'schema': 'kit-verified-batteries-1', 'batteries': {}, 'formations': {}})['result'], 'BLOCKED-INPUT')

    def test_a_printed_entry_of_the_verified_table_that_belongs_to_two_units_is_one_figure_for_them_together(self):
        # the Official Records print ONE entry for a pair of batteries (Ricketts' F and G, "six 3-inch"); the table attributes it to both units: the product may not draw it twice
        shared = {'id': 'ev-x', 'source_id': 'OR27-1', 'report_id': 'R-1', 'printed_page': 234, 'offset': 772359}
        row = erow('G-90', [ref(regiment=None, printed='Smith', commanders=('Smith',), expect_units=2)])
        bats = [bat('us-b1', '4th NY', 6, ('10pdr_parrott',)), bat('us-b4', '15th NY', 6, ('10pdr_parrott',)), emp_world()[1][1]]
        vb = emp_vb(bats, cites={'us-b1': shared, 'us-b4': shared})
        for b in vb['batteries'].values():
            b['guns'][0]['pieces'][0]['printed'] = 'six 3-inch'
        r = self.one([row], bats=bats, vb=vb)                                                    # 6 + 6 drawn against one printed entry of six
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('one printed entry', r['reason'])
        solo = emp_vb(bats)                                                                       # the same two units with entries of their own: 6 + 6 is two entries of six
        self.assertEqual(self.one([row], bats=bats, vb=solo)['result'], 'PASS')

    def test_every_day_the_row_prints_is_compared_not_only_the_first(self):
        g = lambda steps: dict(bat('us-b1', '4th NY', 6, ('10pdr_parrott',))['guns'], schedule={'steps': steps})  # noqa: E731
        rows = [erow('G-90', [ref(guns=KE.GUNS('six 10-pdr Parrotts', 6, ['10pdr_parrott']))], days=(31, 32))]
        b1 = bat('us-b1', '4th NY', 6, ('10pdr_parrott',))
        b1['guns'] = g([{'from_min': 0, 'count': 6}, {'from_min': 32 * 1440, 'count': 4}])
        bats = [b1, emp_world()[1][1]]
        r = self.one(rows, bats=bats)
        self.assertEqual(r['result'], 'FAIL', r['reason'])
        self.assertIn('1863-07-03', r['reason'])
        b1['guns'] = g([{'from_min': 0, 'count': 6}])
        self.assertEqual(self.one(rows, bats=bats)['result'], 'PASS')

    def test_a_commander_that_only_the_plans_own_printed_list_gives_is_not_an_independent_anchor(self):
        roster = emp_world()[0]
        for u in roster:
            if u['id'] == 'us-b1':
                u['commanders_verified'], u['commanders_printed'] = [], ['Smith']
        r = self.one([erow('G-90', [ref()])], roster=roster)
        self.assertNotEqual(r['result'], 'PASS')
        self.assertEqual(r['evidence']['refs'][0]['units'], [])

    def test_a_designation_the_row_prints_for_several_units_is_matched_unit_by_unit_not_dropped(self):
        # "Ricketts (Pa. F&G)": two roster units named for the two batteries; a third unit with the same commander is not part of the reference
        roster = emp_world()[0] + [unit('us-pf', '1st PA F', 'R. Bruce Ricketts'), unit('us-pg', '1st PA G', 'R. Bruce Ricketts'), unit('us-px', '2nd PA X', 'R. Bruce Ricketts')]
        bats = emp_world()[1] + [bat('us-pf', '1st PA F', 3), bat('us-pg', '1st PA G', 3), bat('us-px', '2nd PA X', 6)]
        names = KE.B('G-90.1', 'Ricketts (Pa. F&G)', commanders=['Ricketts'], expect_units=2, designation_printed='Pa. F&G')
        names['designation'] = {'names': ['1st PA F', '1st PA G'], 'printed': 'Pa. F&G'}
        r = self.one([erow('G-90', [names])], roster=roster, bats=bats)
        self.assertEqual(r['evidence']['refs'][0]['units'], ['us-pf', 'us-pg'])
        self.assertEqual(r['evidence']['refs'][0]['status'], 'resolved')
        nodes = KE.B('G-90.1', 'Ricketts (Pa. F&G)', commanders=['Ricketts'], expect_units=2, designation_printed='Pa. F&G')
        self.assertEqual(self.one([erow('G-90', [nodes])], roster=roster, bats=bats)['evidence']['refs'][0]['status'], 'ambiguous')   # no designation anchor: three units share the commander

    def test_a_pass_says_which_anchors_it_used_per_reference_and_never_claims_one_it_did_not_use(self):
        cmd_only = ref(regiment=None, printed='Bigelow', commanders=('Bigelow',))
        des_only = ref(regiment='9th MA', printed='9th MA', commanders=())
        r = self.one([erow('G-90', [cmd_only])])
        self.assertEqual(r['result'], 'PASS', r['reason'])
        self.assertNotIn('designation', r['reason'])
        self.assertEqual(r['evidence']['refs'][0]['anchors_used'], ['commander'])
        r2 = self.one([erow('G-90', [des_only])])
        self.assertEqual(r2['evidence']['refs'][0]['anchors_used'], ['designation'])
        both = self.one([erow('G-90', [ref()])])
        self.assertEqual(both['evidence']['refs'][0]['anchors_used'], ['commander', 'designation'])
        self.assertIn('single anchor', r['reason'])

    def test_a_unit_that_draws_a_type_the_row_does_not_print_next_to_one_it_does_fails_not_passes_on_the_overlap(self):
        b1 = bat('us-b1', '4th NY', 6, ('10pdr_parrott', 'napoleon_12pdr_m1857'))
        r = self.one([erow('G-90', [ref(guns=KE.GUNS('six 10-pdr Parrotts', 6, ['10pdr_parrott']))])], bats=[b1, emp_world()[1][1]])
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('not among the printed', r['reason'])

    def test_a_printed_range_of_guns_holds_only_when_every_drawn_count_lies_inside_it(self):
        mk = lambda lo, hi: self.one([erow('G-90', [ref(regiment='15th NY', printed='Smith 15th NY', guns=KE.GUNS('a printed range', None, ['napoleon_12pdr_m1857'], count_range=[lo, hi]))])])  # noqa: E731  (the 15th NY draws 4 guns)
        self.assertEqual(mk(2, 6)['result'], 'PASS')
        self.assertEqual(mk(5, 6)['result'], 'FAIL')
        self.assertEqual(mk(1, 3)['result'], 'FAIL')

    def test_a_count_that_changes_inside_a_printed_day_must_lie_inside_the_printed_range_at_both_ends(self):
        b4 = bat('us-b4', '15th NY', 4)
        b4['guns'] = dict(b4['guns'], schedule={'steps': [{'from_min': 0, 'count': 6}, {'from_min': 31 * 1440 + 720, 'count': 4}]})   # 6 guns until noon of Jul 2, then 4
        bats = [emp_world()[1][0], emp_world()[1][1], b4]
        vb = emp_vb(bats)
        vb['batteries']['us-b4']['range_by_date']['1863-07-02']['present'] = {'low': 4, 'high': 6, 'lines': 1}
        mk = lambda lo, hi: self.one([erow('G-90', [ref(regiment='15th NY', printed='Smith 15th NY', guns=KE.GUNS('a printed range', None, ['napoleon_12pdr_m1857'], count_range=[lo, hi]))])], bats=bats, vb=vb)  # noqa: E731
        self.assertEqual(mk(4, 6)['result'], 'PASS')
        self.assertEqual(mk(5, 6)['result'], 'FAIL')                 # 4 guns from noon lie outside 5 to 6

    def test_two_runs_give_identical_emplacement_items(self):
        rows = [erow('G-90', [ref(guns=KE.GUNS('six 10-pdr Parrotts', 6, ['10pdr_parrott']))])]
        a, b = run_emp(rows), run_emp(rows)
        self.assertEqual(json.dumps(items(a, 'Q14.5', '/G-90/'), sort_keys=True), json.dumps(items(b, 'Q14.5', '/G-90/'), sort_keys=True))


class EmplacementRecord(unittest.TestCase):              # kit/emplacement_guns.json and its builder
    def test_the_checked_in_record_equals_a_fresh_build(self):
        self.assertEqual(KE.main(['--check']), 0)

    def test_the_record_has_the_eighteen_rows_and_every_printed_string_is_in_the_structures_row(self):
        doc = KE.build()
        self.assertEqual([e['id'] for e in doc['emplacements']], ['G-%02d' % i for i in range(1, 19)])
        with open(os.path.join(KE.BT, 'structures', 'structures.json'), encoding='utf-8') as f:
            S = {x['id']: x for x in json.load(f)['structures']}
        for e in doc['emplacements']:
            text = KE.norm(' | '.join(str(S[e['id']].get(k)) for k in ('name', 'location', 'time_printed', 'evidence_printed')))
            for r in e['refs']:
                self.assertIn(KE.norm(r['printed']), text, (e['id'], r['printed']))

    def test_a_printed_string_that_is_not_in_the_row_stops_the_build(self):
        saved = KE.ROWS[0]['refs'][0]['printed']
        KE.ROWS[0]['refs'][0]['printed'] = 'Calef, Battery B, 2nd US'
        try:
            with self.assertRaises(SystemExit) as c:
                KE.build()
            self.assertIn('not in the printed row', str(c.exception))
        finally:
            KE.ROWS[0]['refs'][0]['printed'] = saved

    def test_a_count_that_is_not_in_the_printed_figure_stops_the_build(self):
        g = KE.ROWS[0]['refs'][0]['guns']
        saved = g['count']
        g['count'] = 4
        try:
            with self.assertRaises(SystemExit):
                KE.build()
        finally:
            g['count'] = saved

    def test_a_day_that_the_time_column_does_not_name_stops_the_build(self):
        saved = KE.ROWS[1]['days']
        KE.ROWS[1]['days'] = [('Jul 1 afternoon', 'Jul', 2)]
        try:
            with self.assertRaises(SystemExit):
                KE.build()
        finally:
            KE.ROWS[1]['days'] = saved


    def test_a_designation_that_names_several_units_must_be_tied_to_a_kit_card_that_prints_the_commander(self):
        g3 = [r for r in KE.ROWS if r['id'] == 'G-03'][0]['refs'][1]
        saved = g3['designation']['kit_id']
        g3['designation']['kit_id'] = 'US.ART.NoSuchCard'
        try:
            with self.assertRaises(SystemExit) as c:
                KE.build()
            self.assertIn('kit card', str(c.exception))
        finally:
            g3['designation']['kit_id'] = saved

    def test_the_references_that_print_a_name_and_a_commander_carry_both_anchors_in_the_record(self):
        e = {x['id']: x for x in KE.build()['emplacements']}
        r = e['G-03']['refs'][1]
        self.assertEqual(r['designation']['names'], ['1st PA F', '1st PA G'])
        self.assertEqual(e['G-09']['refs'][0]['designation']['regiment'], "Cabell's battalion")
        for rid in ('G-05', 'G-06', 'G-07', 'G-10'):                 # the row prints a clock time and no day: disclosed, not compared
            self.assertTrue(any('compared here' in n['why'] for n in e[rid]['not_compared']), rid)


class Expenditure(unittest.TestCase):                  # Q14.6
    def test_a_battery_that_fires_more_than_the_documented_allowance_fails(self):
        D = F.q14_dump()
        D['plans']['default'][0]['shots'] = 784105
        r = one(run(D=D), 'Q14.6', '/us-b1/')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('784105', r['reason'])

    def test_a_battery_inside_the_allowance_passes(self):
        self.assertEqual(one(run(), 'Q14.6', '/us-b1/')['result'], 'PASS')

    def test_without_the_documented_stock_the_item_is_blocked(self):
        def drop(K):
            del K['items']['ORD-BATT-WAR']
        self.assertEqual(one(run(mutate_k=drop), 'Q14.6', '/us-b1/')['result'], 'BLOCKED-INPUT')


class Crew(unittest.TestCase):                         # Q14.7
    def test_a_crew_size_that_is_not_selectable_fails(self):
        D = F.q14_dump()
        D['crew']['selectable'] = False
        self.assertEqual(one(run(D=D), 'Q14.7', 'crew-size')['result'], 'FAIL')

    def test_a_crew_conflict_that_is_not_registered_fails(self):
        K = F.q14_inputs()
        K['conflicts'] = {'conflicts': []}
        self.assertEqual(one(run(K=K), 'Q14.7', 'crew-size')['result'], 'FAIL')

    def test_a_post_with_no_documented_role_fails(self):
        D = F.q14_dump()
        D['crew']['posts'] = ['gunner', 'No. 1', 'No. 8']
        r = one(run(D=D), 'Q14.7', 'crew-posts')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('No. 8', r['reason'])

    def test_without_a_machine_list_in_the_dump_the_drill_state_machine_is_not_run_and_never_a_pass(self):
        D = F.q14_dump()
        del D['drill']
        r = one(run(D=D), 'Q14.7', 'drill-state-machine')
        self.assertEqual(r['result'], 'NOT-RUN')
        self.assertFalse(r['pass'])


class DrillStates(unittest.TestCase):                  # Q14.7 the drill state machine (plan B.6.14.3: twelve states)
    def _dump(self, edit=None):
        D = F.q14_dump()
        if edit:
            edit(D['drill'])
        return D

    def test_a_state_the_product_does_not_play_fails_and_so_does_the_machine(self):
        def off(dr):
            dr['states'][7].update({'status': 'library_only', 'reason': 'the clip exists in the library; the crowd driver does not play it'})
        out = run(D=self._dump(off))
        self.assertEqual(one(out, 'Q14.7', 'drill-state/08')['result'], 'FAIL')
        self.assertIn('library', one(out, 'Q14.7', 'drill-state/08')['reason'])
        self.assertEqual(one(out, 'Q14.7', 'drill-state/07')['result'], 'PASS')
        self.assertEqual(one(out, 'Q14.7', 'drill-state-machine')['result'], 'FAIL')

    def test_a_state_the_product_can_play_but_no_piece_of_the_real_scenario_plays_fails_whatever_the_node_child_says(self):
        # review of bc1c97fb: states 1, 8, 10, 11 and 12 passed on code presence and a constructed probe. The dump's own measurement of the REAL scenario decides, read here independently of the status the node child states.
        def none(dr):
            for n in ('11', '12'):
                dr['real_play']['states'].pop(n)          # status stays 'driven' (a lying or old node child): the gate still fails the two states
        out = run(D=self._dump(none))
        for n in ('11', '12'):
            r = one(out, 'Q14.7', 'drill-state/%s' % n)
            self.assertEqual(r['result'], 'FAIL', n)
            self.assertIn('REAL scenario', r['reason'])
        self.assertEqual(one(out, 'Q14.7', 'drill-state/10')['result'], 'PASS')
        m = one(out, 'Q14.7', 'drill-state-machine')
        self.assertEqual(m['result'], 'FAIL')
        self.assertIn('11', m['reason'])

    def test_a_dump_with_no_real_scenario_measurement_passes_no_state(self):
        def drop(dr):
            del dr['real_play']
        out = run(D=self._dump(drop))
        for n in range(1, 13):
            self.assertEqual(one(out, 'Q14.7', 'drill-state/%02d' % n)['result'], 'FAIL', n)

    def test_the_status_not_in_scenario_fails_the_state(self):
        def mark(dr):
            dr['states'][10].update({'status': 'not_in_scenario', 'reason': 'capable, no piece plays it'})
            dr['real_play']['states'].pop('11')
        r = one(run(D=self._dump(mark)), 'Q14.7', 'drill-state/11')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('capable', r['reason'])

    def test_a_state_that_is_absent_fails(self):
        def off(dr):
            dr['states'][9].update({'status': 'absent', 'reason': 'no canister variant'})
        self.assertEqual(one(run(D=self._dump(off)), 'Q14.7', 'drill-state/10')['result'], 'FAIL')

    def test_a_state_the_product_names_differently_from_the_plan_fails(self):
        def rename(dr):
            dr['states'][3]['name'] = 'Ram home'
        r = one(run(D=self._dump(rename)), 'Q14.7', 'drill-state/04')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('names the state', r['reason'])

    def test_a_plan_with_fewer_than_twelve_states_fails_the_machine(self):
        def drop(K):
            K['weapons']['artillery']['crew']['states'] = K['weapons']['artillery']['crew']['states'][:11]
        r = one(run(mutate_k=drop), 'Q14.7', 'drill-state-machine')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('twelve', r['reason'])

    def test_a_plan_state_the_product_has_no_entry_for_fails(self):
        def drop(dr):
            dr['states'] = [s for s in dr['states'] if s['n'] != 5]
        self.assertEqual(one(run(D=self._dump(drop)), 'Q14.7', 'drill-state/05')['result'], 'FAIL')

    def test_a_product_state_the_plan_does_not_print_fails_the_machine(self):
        def extra(dr):
            dr['states'].append(dict(dr['states'][0], n=13, name='Limber up'))
        out = run(D=self._dump(extra))
        self.assertEqual(one(out, 'Q14.7', 'drill-state-machine')['result'], 'FAIL')
        self.assertIn('13', json.dumps(one(out, 'Q14.7', 'drill-state-machine')['evidence']['product_states_not_in_the_plan']))

    def test_crew_clips_that_run_the_steps_out_of_the_plans_order_fail_every_cycle_state(self):
        def swap(dr):
            dr['crew_segments']['gun_crew_n1'] = ['sponge', 'ram', 'load', 'point', 'ready', 'fire', 'run_up']
        out = run(D=self._dump(swap))
        for n in ('02', '03', '04', '05', '06', '07', '09'):
            self.assertEqual(one(out, 'Q14.7', 'drill-state/%s' % n)['result'], 'FAIL', n)
        self.assertEqual(one(out, 'Q14.7', 'drill-state/01')['result'], 'PASS')

    def test_the_order_of_the_crew_steps_is_the_plans_state_order_not_the_products_own_list(self):
        # review of 9bbbe9bc: the order was compared with the product's own cycle_order, which is the same list the clips are built from. It is the plan's numbering of the states that fixes it.
        def swap(dr):
            wrong = ['sponge', 'ram', 'load', 'point', 'ready', 'fire', 'run_up']
            dr['cycle_order'] = wrong
            dr['crew_segments'] = {k: list(wrong) for k in dr['crew_segments']}
        out = run(D=self._dump(swap))
        for n in ('02', '03', '04', '05', '06', '07', '09'):
            self.assertEqual(one(out, 'Q14.7', 'drill-state/%s' % n)['result'], 'FAIL', n)
        self.assertIn('plan', one(out, 'Q14.7', 'drill-state/03')['reason'])

    def test_a_cycle_state_whose_step_no_crew_figure_moves_in_is_not_played_and_fails(self):
        def still(dr):
            dr['states'][6].update({'status': 'static', 'reason': 'no crew clip changes pose in the step fire (largest change 0.0)'})
        r = one(run(D=self._dump(still)), 'Q14.7', 'drill-state/07')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('no crew clip changes pose', r['reason'])

    def test_a_step_length_that_is_not_the_printed_motion_count_fails(self):
        def bad(dr):
            dr['steps'][0]['w'] = 3                      # the manual prints 4 motions for the sponge
        r = one(run(D=self._dump(bad)), 'Q14.7', 'drill-state/02')
        self.assertEqual(r['result'], 'FAIL')
        self.assertIn('motion', r['reason'])

    def test_a_manual_phrase_that_is_not_in_the_ocr_text_fails(self):
        out = run(ocr=F.FakeOcr(phrase='not_found'))
        self.assertEqual(one(out, 'Q14.7', 'drill-state/02')['result'], 'FAIL')

    def test_a_manual_text_that_is_not_on_the_machine_is_not_run_and_never_a_pass(self):
        out = run(ocr=F.FakeOcr(phrase='no_text'))
        r = one(out, 'Q14.7', 'drill-state/02')
        self.assertEqual(r['result'], 'NOT-RUN')
        self.assertFalse(r['pass'])
        self.assertEqual(one(out, 'Q14.7', 'drill-state-machine')['result'], 'NOT-RUN')

    def test_a_state_that_cites_no_manual_item_passes_only_where_the_plan_documents_it_otherwise(self):
        def nocite(dr):
            dr['states'][2]['src'] = []
        self.assertEqual(one(run(D=self._dump(nocite)), 'Q14.7', 'drill-state/03')['result'], 'FAIL')           # state 3 is inferred in the plan: it needs a manual item
        def nocite12(dr):
            dr['states'][11]['src'] = []
        self.assertEqual(one(run(D=self._dump(nocite12)), 'Q14.7', 'drill-state/12')['result'], 'PASS')          # state 12 is documented in the plan from other sources

    def test_a_manual_item_the_kit_does_not_hold_fails(self):
        def drop(K):
            del K['items']['ART-FA-44']
        self.assertEqual(one(run(mutate_k=drop), 'Q14.7', 'drill-state/07')['result'], 'FAIL')


class RegistryAndVersion(unittest.TestCase):          # runner version, threshold registry, diagnostic table
    def test_the_record_names_the_runner_version_and_the_threshold_it_used(self):
        out = run(vb=F.q14_vb())
        self.assertRegex(out['runner_version'], r'^[0-9a-f]{16}$')
        self.assertIn('q14_ordnance.py', out['runner_files'])
        self.assertEqual([(t['id'], t['value']) for t in out['thresholds']], [('T-Q02-1', 14)])

    def test_the_diagnostic_table_option_is_refused_for_the_stored_record(self):
        self.assertEqual(Q.main(['--table', '/nonexistent/verified_batteries.json', '--quiet']), 3)


class RealData(unittest.TestCase):
    """The real node child on the real product (the default scenario only, to keep the run short), writing into a scratch folder."""

    @classmethod
    def setUpClass(cls):
        cls.req = os.path.join(F.ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'requirements.json')
        with open(cls.req, 'rb') as f:
            cls.req_before = f.read()
        cls.out_dir = tempfile.mkdtemp(prefix='q14-real-')
        cls.code = Q.main(['--out', cls.out_dir, '--quiet', '--scenarios', 'default'])
        with open(os.path.join(cls.out_dir, 'Q14.json'), encoding='utf-8') as f:
            cls.rec = json.load(f)

    def test_the_record_has_the_fields_the_protocol_names(self):
        r = self.rec
        for k in ('schema', 'gate', 'inputs', 'input_hashes', 'runnable_here', 'items', 'counts', 'totals', 'verdict', 'owed'):
            self.assertIn(k, r)
        self.assertEqual(r['gate'], 'Q14')
        paths = {i['path']: i for i in r['inputs']}
        for need in ('docs/battle-theatre/kit/weapons.json', 'docs/battle-theatre/drill/ordnance_tables.json', 'docs/battle-theatre/app/src/anim3d/ballistics.mjs'):
            self.assertTrue(paths[need]['sha256'] and len(paths[need]['sha256']) == 64, need)
        for i in r['items']:
            self.assertTrue(set(['id', 'pass', 'reason', 'evidence']) <= set(i), i['id'])
            self.assertEqual(i['pass'], i['result'] == 'PASS')

    def test_the_real_product_is_checked_on_every_part_of_the_gate(self):
        for chk in ('Q14.1', 'Q14.2', 'Q14.3', 'Q14.4', 'Q14.5', 'Q14.6', 'Q14.7'):
            self.assertTrue([i for i in self.rec['items'] if i['check'] == chk], chk)
        self.assertEqual(len([i for i in self.rec['items'] if i['check'] == 'Q14.5' and '/US.' not in i['id'] and i['id'].count('-art') >= 0]) > 80, True)

    def test_without_the_verified_battery_table_no_gun_count_passes(self):
        if os.path.exists(os.path.join(F.ROOT, 'docs', 'battle-theatre', 'kit', 'verified_batteries.json')):
            self.skipTest('kit/verified_batteries.json exists now: this test describes the state without it')
        xs = [i for i in self.rec['items'] if i['check'] == 'Q14.5' and '/army-total/' not in i['id'] and '/G-' not in i['id']]
        self.assertTrue(xs)
        self.assertTrue(all(i['result'] in ('BLOCKED-INPUT', 'FAIL') for i in xs))
        self.assertTrue(any(i['result'] == 'BLOCKED-INPUT' and i['reason'].startswith('input missing:') for i in xs))
        self.assertNotEqual(self.rec['verdict'], 'PASS')

    def test_every_emplacement_row_is_compared_with_the_product_and_none_is_blocked_for_a_missing_record(self):
        gs = [i for i in self.rec['items'] if '/G-' in i['id'] and i['check'] == 'Q14.5']
        self.assertEqual(len(gs), 18)
        for i in gs:
            self.assertNotIn('no machine record', i['reason'], i['id'])
            self.assertEqual(i['evidence']['mapping_tier'], 'inferred', i['id'])
        by = {i['id'].split('/')[2]: i['result'] for i in gs}
        self.assertEqual(by['G-01'], 'PASS')                  # DEC-RECON-ROSTER-2: Calef's battery (2d US A) is a unit of the roster now (it was FAIL: the plan's kit table lists it and the roster had no such unit)
        self.assertEqual(by['G-14'], 'BLOCKED-INPUT')         # was FAIL while the Confederate side drew fewer guns than the lowest printed figure (138); with the inferred counts adopted (DEC-GUNS-INFERRED-1) it draws 171, inside 138-179, and the row names no membership: nothing to refute or to compare
        self.assertEqual(by['G-17'], 'BLOCKED-INPUT')         # the row prints nothing comparable
        g3 = [i for i in gs if i['id'].endswith('/G-03/default')][0]
        self.assertEqual(g3['result'], 'PASS')                # Hunt prints ONE entry (six 3-inch) for Ricketts' F and G: the layer shares it between the two roster units (3 + 3), it no longer draws 12
        ok = [c['name'] for c in g3['evidence']['conditions'] if c['v'] == 'ok' and 'prints one entry' in c['name']]
        self.assertTrue(ok and all('6 guns, and the product draws 6' in n for n in ok), ok)
        for k in ('G-05', 'G-06', 'G-07', 'G-09', 'G-10', 'G-12'):
            if by[k] == 'PASS':                                # a PASS names the anchors it used for each named battery, both of them for a row that prints a name and a commander
                i = [x for x in gs if x['id'].endswith('/%s/default' % k)][0]
                for r in i['evidence']['refs']:
                    self.assertEqual(r['anchors_used'], ['commander', 'designation'], (k, r['ref_id']))
        self.assertNotIn('BLOCKED-INPUT', {v for k, v in by.items() if k not in ('G-02', 'G-11', 'G-13', 'G-14', 'G-17', 'G-18')})

    def test_the_drill_state_machine_is_compared_state_by_state_with_the_real_product(self):
        ds = {i['id'].split('/')[3]: i for i in self.rec['items'] if '/drill-state/' in i['id']}
        self.assertEqual(sorted(ds), ['%02d' % n for n in range(1, 13)])
        for n in ('%02d' % k for k in range(1, 10)):          # the real scenario's pieces (the 29 guns that serve: XII Corps on 3 July, Cabell on 2 July) play states 1 to 9: the unlimber window, the cycle steps, the recoil
            self.assertEqual(ds[n]['result'], 'PASS', n)
        for n in ('10', '11', '12'):                          # state 10 (canister) was played only on a range artefact (review of 18d9e829, EG-GUN-04); no real piece has a resolved range inside 350 yd, so it is absent from the scenario now                                # no serving piece of the real layer retires by the prolonge, is overrun or loses a man: capable on a constructed piece, absent from the scenario: FAIL, never PASS
            self.assertEqual(ds[n]['result'], 'FAIL', n)
        m = [i for i in self.rec['items'] if i['id'].endswith('drill-state-machine/default')][0]
        self.assertEqual(m['result'], 'FAIL')

    def test_the_runner_writes_no_pass_flag_and_leaves_requirements_json_alone(self):
        with open(self.req, 'rb') as f:
            self.assertEqual(f.read(), self.req_before)
        self.assertEqual(sorted(os.listdir(self.out_dir)), ['Q14.json'])


class RealDataInjectedDefect(unittest.TestCase):
    """A defect injected into the REAL product's table: the printed 5-degree range of the Napoleon is raised to 1,900 yd in ballistics.mjs; the real node child reads it and the runner must fail that row."""

    def test_a_changed_range_in_the_products_own_table_is_found(self):
        d = tempfile.mkdtemp(prefix='q14-mut-')
        mut = os.path.join(d, 'mutate.mjs')
        base = F.ROOT.replace('\\', '/') + '/docs/battle-theatre/app/src/anim3d/ballistics.mjs'
        with open(mut, 'w', encoding='utf-8') as f:
            f.write("import { RANGE_TABLE_YD } from 'file://%s';\nexport function mutateLayer(layer) { RANGE_TABLE_YD.napoleon_12pdr_m1857.shot[4][1] = 1900; }\n" % base)
        out_dir = os.path.join(d, 'out')
        code = Q.main(['--out', out_dir, '--quiet', '--mutate', mut, '--scenarios', 'default'])
        with open(os.path.join(out_dir, 'Q14.json'), encoding='utf-8') as f:
            rec = json.load(f)
        bad = [i for i in rec['items'] if i['check'] == 'Q14.2' and i['result'] == 'FAIL' and 'shot@5' in i['id'] and 'napoleon' in i['id']]
        self.assertTrue(bad, 'the changed range was not found')
        self.assertIn('1900', bad[0]['reason'])
        self.assertEqual(code, 1)


class RealDataDrillDefects(unittest.TestCase):
    """Defects and a positive control injected into the REAL crowd driver (the real node child on the real layer): the drill states are read from what the real pieces play (review of bc1c97fb)."""

    @staticmethod
    def _run(js):
        d = tempfile.mkdtemp(prefix='q14-drill-mut-')
        mut = os.path.join(d, 'mutate.mjs')
        app = 'file://' + F.ROOT.replace('\\', '/') + '/docs/battle-theatre/app/src/'
        with open(mut, 'w', encoding='utf-8') as f:
            f.write(js.replace('APP/', app))
        out_dir = os.path.join(d, 'out')
        code = Q.main(['--out', out_dir, '--quiet', '--mutate', mut, '--scenarios', 'default'])
        with open(os.path.join(out_dir, 'Q14.json'), encoding='utf-8') as f:
            rec = json.load(f)
        return code, {i['id'].split('/')[3]: i for i in rec['items'] if '/drill-state/' in i['id']}, rec

    def test_a_recoil_that_never_plays_and_a_round_rule_that_never_picks_canister_fail_states_8_and_10_on_the_real_scenario(self):
        code, ds, rec = self._run("""import { UnitAnimator } from 'APP/anim3d/unit-anim.mjs';
import { ROUND_RULE } from 'APP/anim3d/gun-round.mjs';
export function mutateLayer() { UnitAnimator.prototype.pieceRecoil = () => null; ROUND_RULE.canister_inside_yd = 0; ROUND_RULE.double_canister_inside_yd = 0; }
""")
        for n in ('08', '10'):
            self.assertEqual(ds[n]['result'], 'FAIL', n)
        for n in ('01', '02', '03', '04', '05', '06', '07', '09'):
            self.assertEqual(ds[n]['result'], 'PASS', n)
        self.assertEqual(code, 1)

    def test_states_11_and_12_pass_when_real_pieces_retreat_and_are_overrun_and_not_before(self):
        # positive control: the real battery 4th US F is given a retreat 10 minutes into its fire, and 5th US K an enemy that stands 150 m off (canister, state 10) and then closes on the pieces. The same gate then PASSes 10, 11 and 12 from what the real pieces play.
        code, ds, rec = self._run("""import { Stage } from 'APP/stage.mjs';
import { GunScene } from 'APP/crowd/gun-scene.mjs';
export function mutateLayer() {
  const us = Stage.prototype.unitSegments; Stage.prototype.unitSegments = function (i) { const b = us.call(this, i); if (this.layer.units[i].id !== 'us-12c-art-4usf') return b; const out = []; for (const s of b) { out.push(s); if (s.activity === 'fire' || s.activity === 'serve_guns') out.push({ t0: s.t0 + 600, activity: 'retreat', speed: 1.1, night: false }); } return out; };
  const pr = GunScene.prototype.profile; GunScene.prototype.profile = function (ui, t0, t1, o) { const p = pr.call(this, ui, t0, t1, o); const par = this.st.extra[ui - this.nL].parent; if (this.st.layer.units[par].id !== 'us-12c-art-5usk') return p; return [{ t: t0, d: 150, tx: 150, tz: 0, gx: 0, gz: 0, unit: 1 }, { t: t0 + 300, d: 150, tx: 150, tz: 0, gx: 0, gz: 0, unit: 1 }, { t: t0 + 450, d: 8, tx: 8, tz: 0, gx: 0, gz: 0, unit: 1 }, { t: t0 + 800, d: 8, tx: 8, tz: 0, gx: 0, gz: 0, unit: 1 }]; };
}
""")
        for n in ('10', '11', '12'):
            self.assertEqual(ds[n]['result'], 'PASS', n)
        m = [i for i in rec['items'] if i['id'].endswith('drill-state-machine/default')][0]
        self.assertEqual(m['result'], 'PASS')


if __name__ == '__main__':
    unittest.main(verbosity=2)
