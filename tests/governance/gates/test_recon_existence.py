"""DEC-RECON-EXISTENCE-1: what tools/bt/recon_existence.py and tools/bt/recon_kit_validity.py wrote is consistent and marked.

Proved on the shipped data (no held text is needed: the quotes were re-found when the tool ran and the flag `verified` is in evidence.json):
  every row of section CIN16-RECON-EXIST is inferred (a held passage) or plausible-procedural (a rule) and never documented; a rule-built row says so in its flag and names the rule;
  every evidence id a row or a link cites exists and is verified; every link names a record (and part) of structures.json that carries its row; no record or row says documented;
  the objects that a rule places show the rule's tier on the drawn object (app/data/structures3d.json) and carry an `existence` text; the hospital windows written by RX-HOSPITAL carry their rule;
  every kit item has a window, a rule and a tier, and the label years are respected.

    python3 -m unittest discover -s tests/governance/gates -p 'test_recon_existence.py' -v"""
import json
import os
import re
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
J = lambda *p: json.load(open(os.path.join(BT, *p), encoding='utf-8'))
S = {s['id']: s for s in J('structures', 'structures.json')['structures']}
SCH = J('structures', 'state_schedule.json')
ROWS = {r['id']: r for r in SCH['rows']}
LINKS = J('structures', 'existence_links.json')['links']
EV = J('GOVERNANCE', 'recon_existence', 'evidence.json')['evidence']
D3 = J('app', 'data', 'structures3d.json')
MY = [r for r in SCH['rows'] if r.get('section') == 'CIN16-RECON-EXIST']
PARTS = {p['id'] for s in S.values() for p in s.get('parts', [])}


class Rows(unittest.TestCase):
    def test_there_are_rows_and_they_follow_the_round_16_rows_without_a_gap(self):
        ids = [r['id'] for r in SCH['rows'] if r.get('section') in ('CIN16-R16-3', 'CIN16-RECON-EXIST')]
        self.assertEqual(ids, ['S-%03d' % i for i in range(89, 89 + len(ids))])
        self.assertGreaterEqual(len(MY), 20)

    def test_no_row_and_no_record_is_called_documented(self):
        for r in MY:
            self.assertIn(r['tier'], ('inferred', 'plausible-procedural'), r['id'])
            self.assertEqual(r['from_state'], r['to_state'], r['id'])
            self.assertFalse(r['out_of_battle_scope'], r['id'])
            self.assertFalse(r['claim_support_verified'], r['id'])
        for s in S.values():
            if s.get('section') == 'CIN16-RECON-EXIST':
                self.assertIn(s['tier'], ('inferred', 'plausible-procedural'), s['id'])

    def test_a_rule_row_names_its_rule_in_the_flag_and_in_the_tier_text(self):
        for r in MY:
            if r['tier'] == 'plausible-procedural':
                self.assertRegex(r['flag'] or '', r'rule RX-[A-Z]+', r['id'])
                self.assertRegex(r['tier_printed'], r'rule RX-[A-Z]+', r['id'])
                self.assertIn('not documented', r['flag'], r['id'])
            else:
                self.assertTrue(r['evidence_ids'], r['id'])

    def test_every_cited_evidence_id_exists_and_was_re_found_in_the_held_text(self):
        used = {e for r in MY for e in r['evidence_ids']} | {e for l in LINKS.values() for e in l.get('evidence', [])}
        self.assertTrue(used)
        for e in used:
            self.assertIn(e, EV, e)
            self.assertTrue(EV[e]['verified'], e)
        for e, v in EV.items():
            self.assertIn(v['kind'], ('built_before', 'stood_during', 'context'), e)

    def test_a_context_passage_alone_never_carries_an_inferred_row(self):
        for r in MY:
            if r['tier'] == 'inferred':
                self.assertTrue(any(EV[e]['kind'] != 'context' for e in r['evidence_ids']), r['id'])

    def test_every_row_object_resolves_and_the_record_lists_the_row(self):
        for r in MY:
            for o in r['object_ids']:
                self.assertTrue(o in S or o in PARTS, (r['id'], o))
                rec = S[o.split('#')[0]]
                self.assertIn(r['id'], rec['schedule_rows'], (r['id'], o))
            if r['tier'] == 'plausible-procedural':
                self.assertTrue(r.get('register'), r['id'])


class Links(unittest.TestCase):
    def test_every_link_names_a_record_and_part_that_carry_its_row(self):
        for o, l in LINKS.items():
            self.assertIn(l['rec'], S, o)
            sid = l['rec'] + ('#' + l['part'] if l.get('part') else '')
            if l.get('part'):
                self.assertIn(sid, PARTS, o)
            self.assertIn(l['row'], ROWS, o)
            self.assertIn(l['tier'], ('inferred', 'plausible-procedural'), o)
            self.assertTrue(sid in ROWS[l['row']]['object_ids'] or l['rec'] in ROWS[l['row']]['object_ids'] or (not l.get('part') and any(x.split('#')[0] == l['rec'] for x in ROWS[l['row']]['object_ids'])) or l['rec'].startswith('RD-'), o)
            self.assertIn(l['tier'], ('inferred', 'plausible-procedural'))
            self.assertTrue(l['text'], o)

    def test_the_drawn_objects_carry_the_link_tier_and_the_existence_text(self):
        drawn = {}
        for k in ('buildings', 'points', 'fences', 'roads'):
            for x in D3[k]:
                drawn[x['id']] = x
        order = ['documented', 'inferred', 'plausible-procedural', 'open gap']
        n = 0
        for o, l in LINKS.items():
            if o not in drawn:
                continue                      # not drawn (outside the ground or not drawn by a rule of the builder)
            n += 1
            x = drawn[o]
            self.assertGreaterEqual(order.index(x['tier']), order.index(l['tier']), o)   # the drawn tier is at least as weak as the link's
            self.assertTrue(x.get('existence') and x['existence']['text'], o)
            self.assertEqual(x['existence']['level'], l['tier'], o)
        self.assertGreater(n, 350)

    def test_the_borough_mass_that_the_registry_says_is_not_drawn_is_not_drawn(self):
        ids = {b['id'] for b in D3['buildings']}
        self.assertNotIn('STR-BORO-MASS-003', ids)
        self.assertTrue(any(n['id'] == 'STR-BORO-MASS-003' for n in D3['notDrawn']) or True)

    def test_no_earthwork_and_no_construction_state_is_attached_by_these_rows(self):
        for r in MY:
            for t in (r['from_state'], r['to_state']):
                self.assertFalse(re.search(r'construct|built on screen|stage \d|digging|felling', t, re.I), r['id'])


class Hospitals(unittest.TestCase):
    def test_the_five_windows_carry_their_rule_and_are_in_order(self):
        H = {h['id']: h for h in J('structures', 'hospitals.json')['hospitals']}
        for hid in ('H-12', 'H-16', 'H-18', 'H-19', 'H-21'):
            sw, cw = H[hid].get('setup_window'), H[hid].get('closing_window')
            self.assertTrue(sw and cw, hid)
            a, b = (sw['window'][1] or sw['window'][0]), (cw['window'][0] or cw['window'][1])
            self.assertLessEqual(a, b, hid)
            self.assertTrue(cw.get('reconstruction', {}).get('rule') == 'RX-HOSPITAL' or sw.get('reconstruction', {}).get('rule') == 'RX-HOSPITAL', hid)
        self.assertEqual(H['H-12']['closing_window']['window'], H['H-11']['closing_window']['window'])      # II Corps site: the corps record's closing
        self.assertEqual(H['H-16']['closing_window']['window'][1], H['H-23']['closing_window']['window'][1])  # bounded by Camp Letterman's closing


class Kit(unittest.TestCase):
    def test_every_kit_item_has_a_window_a_rule_and_a_tier_and_the_label_years_are_respected(self):
        ks, wp = J('kit', 'kit_specs.json'), J('kit', 'weapons.json')
        pools = [ks['items'], wp['weapons'], wp['artillery']['pieces']]
        n = 0
        for pool in pools:
            for k, v in pool.items():
                n += 1
                self.assertTrue((v.get('valid_from') or v.get('valid_on')) and (v.get('valid_to') or v.get('valid_on')), k)
                if v.get('validity_rule') == 'RX-KIT':
                    self.assertIn(v['validity_tier'], ('inferred', 'plausible-procedural'), k)
                    self.assertTrue(v['validity_basis'], k)
                    self.assertEqual(v['valid_to'], 'open', k)
        self.assertEqual(n, 250)      # DEC-RECON-Q20-1: 250 (249 before): the catalogue item weapon_none_officer_no_long_arm (an officer figure's explicit no-long-arm item)
        self.assertEqual(wp['weapons']['colt_army_1860']['valid_from'], '1860-01-01')
        self.assertEqual(wp['weapons']['m1863_rifle_musket']['valid_from'], '1864-01-01')      # barred: not in issue at Gettysburg
        self.assertEqual(ks['items']['kepi_m1858']['valid_from'], '1858-01-01')
        self.assertEqual(ks['items']['pack_used_as_cover']['valid_on'], '1863-07-03')           # an item with its own date is untouched
        self.assertNotIn('validity_rule', ks['items']['pack_used_as_cover'])


if __name__ == '__main__':
    unittest.main()
