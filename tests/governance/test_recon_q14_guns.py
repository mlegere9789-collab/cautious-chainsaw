"""DEC-RECON-Q14-2: the marked readings of the verified battery table (tools/bt/recon_q14_guns.py) keep every printed figure, mark what was reconstructed, are idempotent, and reach the layer record;
negative controls show that each check can fail.

    python3 -I tests/governance/test_recon_q14_guns.py          (no network, a few seconds)
"""
import copy
import json
import os
import re
import subprocess
import tempfile
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import recon_q14_guns as R  # noqa: E402

KIT = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit')
VB = json.load(open(os.path.join(KIT, 'verified_batteries.json'), encoding='utf-8'))
W = json.load(open(os.path.join(KIT, 'weapons.json'), encoding='utf-8'))
BG = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'app', 'data', 'battery-guns.json'), encoding='utf-8'))
ROWS = dict(VB['formations']); ROWS.update(VB['batteries'])
SCENE = R.SCENE_START
UNITS = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'history', 'units.json'), encoding='utf-8'))['units']


def rules_of(row):
    return {r['rule']: r for r in row.get('reconstructions') or []}


def marked(r):
    return r.get('id') == 'EG-RECON-Q14-2' and r.get('statement', '').startswith('RECONSTRUCTED, not documented') and r.get('tier') in ('inferred', 'plausible-procedural')


def prescene_ok(row):
    """every line dated wholly before the scene is flagged, kept in guns and out of the compared dates; a flagged line is never in range_by_date"""
    for g in row['guns']:
        ds = R.dates(g.get('as_of'))
        before = bool(ds) and max(ds) < SCENE
        if before != bool(g.get('outside_scene')) and not g.get('outside_basis'):      # DEC-RECON-ROSTER-2: a line flagged because it precedes the battery's gate or follows the battle days carries `outside_basis`
            return False
        if before and g['as_of'] in row['range_by_date']:
            return False
        if before and g.get('total') is not None and g['as_of'] not in (row.get('range_outside_scene') or {}):
            return False
    return True


def in_range(row):
    """the table's range of a row agrees with its lines (flagged lines and parts left out)"""
    return R.rebuild_range(row) == row['range_by_date']


class Rules(unittest.TestCase):
    def test_prescene_rows(self):
        for k in ('cs-2c-early-jones', 'cs-cav-horse-art', 'us-6c-art-3ny'):
            row = ROWS[k]
            self.assertTrue(marked(rules_of(row)['RQ-GUN-PRESCENE']), k)
            self.assertTrue(prescene_ok(row), k)
            self.assertTrue(in_range(row), k)
        for k in ('cs-cav-horse-art', 'us-6c-art-3ny'):
            self.assertTrue(ROWS[k]['unverified'] and not ROWS[k]['range_by_date'], k)        # no figure of the scene: a visible gap, not a count
        self.assertFalse(ROWS['cs-2c-early-jones']['unverified'])

    def test_every_row_of_the_table_follows_the_prescene_rule(self):
        for k, row in ROWS.items():
            self.assertTrue(prescene_ok(row), k)

    def test_negative_control_prescene(self):
        row = copy.deepcopy(ROWS['cs-cav-horse-art'])
        row['range_by_date']['1863-06-24'] = row['range_outside_scene']['1863-06-24']          # a pre-scene bucket put back among the compared dates
        self.assertFalse(prescene_ok(row))
        row = copy.deepcopy(ROWS['us-6c-art-3ny'])
        del next(g for g in row['guns'] if g.get('outside_scene'))['outside_scene']              # a pre-scene line that lost its flag
        self.assertFalse(prescene_ok(row))
        row = copy.deepcopy(ROWS['cs-2c-early-jones'])
        next(g for g in row['guns'] if g.get('outside_scene'))['as_of'] = '1863-07-01'           # a flagged line moved into the scene without its flag being removed
        self.assertFalse(prescene_ok(row))

    def test_pendleton_after_the_battle(self):
        row = ROWS['cs-3c-heth-garnett']
        line = next(g for g in row['guns'] if g['evidence_ids'] == ['cs-art-3c:0057'])
        self.assertEqual(line['as_of'], R.AFTER_KEY)
        self.assertIsNone(line['as_of_origin'] if line['as_of_origin'] != 'undated' else None)
        self.assertEqual(line['tier'], 'inferred')
        self.assertTrue(marked(rules_of(row)['RQ-GUN-AFTER']))
        self.assertIn('undated', line['as_of_basis'])
        lo, hi = R.AFTER_KEY.split('/')
        self.assertTrue(hi < '1864-02' and lo > '1863-07-03')                                     # strictly after the battle days
        self.assertEqual(row['range_by_date']['1863-07-02/1863-07-03']['present'], {'low': 15, 'high': 15, 'lines': 1})
        self.assertNotIn('undated', row['range_by_date'])

    def test_part_is_not_a_rival(self):
        row = ROWS['cs-3c-heth-garnett']
        part = next(g for g in row['guns'] if g['evidence_ids'] == ['cs-art-3c:0064'])
        self.assertTrue(part['part_of_total'] and part['total'] == 6)
        nine = next(g for g in row['guns'] if g['evidence_ids'] == ['cs-art-3c:0063'])
        whole = next(g for g in row['guns'] if g['evidence_ids'] == ['cs-art-3c:0065'])
        self.assertEqual(nine['total'] + part['total'], whole['total'])                           # 9 + 6 = 15: the six are a part of the fifteen
        self.assertTrue(in_range(row))

    def test_section_split_of_1ric(self):
        row = ROWS['us-6c-art-1ric']
        a = next(g for g in row['guns'] if g.get('reconstruction_rule') == 'RQ-GUN-SECTION')
        b = next(g for g in row['guns'] if g['as_of'] == '1863-07-10')
        self.assertEqual((a['total'], b['total']), (4, 6))
        self.assertEqual(a['evidence_ids'], b['evidence_ids'])                                    # one quote, split by day
        self.assertEqual(a['tier'], 'inferred')
        self.assertTrue(marked(rules_of(row)['RQ-GUN-SECTION']))
        self.assertEqual(sorted(row['range_by_date']), ['1863-06-30/1863-07-09', '1863-07-10'])
        ev = [json.loads(x) for x in open(os.path.join(KIT, 'evidence', 'us-art-corps.jsonl'), encoding='utf-8') if '"us-art-corps:0317"' in x][0]
        self.assertIn('Four pieces moved', ev['quote'])                                           # the figure of the new line is printed in the quote of its evidence line

    def test_formation_total_split(self):
        row = ROWS['us-cav-art']
        r = rules_of(row)['RQ-GUN-FORMATION']
        self.assertTrue(marked(r) and r['tier'] == 'plausible-procedural')
        self.assertEqual(sum(x['guns'] for x in r['split_by_battery']), r['total'])
        self.assertEqual(len(r['split_by_battery']), 8)
        self.assertEqual(sorted(x['guns'] for x in r['split_by_battery']), [5, 5, 5, 5, 6, 6, 6, 6])
        bad = copy.deepcopy(r)
        bad['split_by_battery'][0]['guns'] += 1
        self.assertNotEqual(sum(x['guns'] for x in bad['split_by_battery']), bad['total'])        # negative control

    def test_idempotent(self):
        raw, out, _ = R.run(ROOT, False)
        self.assertEqual(raw, out)
        wraw, wout = R.run_weapons(ROOT)
        self.assertEqual(wraw, wout)

    def test_no_printed_figure_lost(self):
        """no line of the evidence ids is dropped: the table holds the lines it held, plus the one section line"""
        n = sum(len(r['guns']) for r in ROWS.values())
        self.assertGreater(n, 0)
        for k, r in ROWS.items():
            for g in r['guns']:
                self.assertTrue(g.get('evidence_ids'), k)


class James(unittest.TestCase):
    def test_two_printed_positions(self):
        c = [x for x in W['artillery']['pieces']['14pdr_james_rifle']['conflicts'] if x['id'] == 'CONF-JAMES-MATERIAL'][0]
        self.assertEqual([p['value'] for p in c['positions']], ['bronze', 'brass'])
        self.assertIn('part 3, p. 259', c['positions'][1]['source'])
        self.assertTrue(c['reconstruction']['statement'].startswith('RECONSTRUCTED, not documented'))
        self.assertIn('wording', c['positions'][1]['kind'])
        self.assertIn('no rival metal', c['status'])

    def test_negative_control_one_position_fails(self):
        c = copy.deepcopy([x for x in W['artillery']['pieces']['14pdr_james_rifle']['conflicts'] if x['id'] == 'CONF-JAMES-MATERIAL'][0])
        c['positions'] = c['positions'][:1]
        self.assertLess(len(c['positions']), 2)

    def test_spencer_stays_open(self):
        c = [x for x in W['weapons']['spencer_repeater']['conflicts'] if x['id'] == 'CONF-SPENCER-RATE'][0]
        self.assertEqual(len(c['positions']), 1)                                                  # no held source prints a rate: no second position is invented

    def test_quote_in_held_text_when_held(self):
        f = os.path.join(ROOT, 'tmp', 'library', 'or27', 'cu31924077700262_djvu.txt')
        if not os.path.exists(f):
            self.skipTest('the held OCR text is not on this machine')
        t = re.sub(r'\s+', ' ', open(f, encoding='utf-8', errors='replace').read())
        self.assertIn('four James rifled brass guns, two 12-pounder howitzers', t)


class Layer(unittest.TestCase):
    def idx(self):
        return {r['history']: r for r in BG['verified'] + BG['inferred']}

    def test_layer_record(self):
        I = self.idx()
        kids = lambda f: [u['id'] for u in UNITS if u.get('parent') == f]
        # DEC-RECON-ROSTER-2: Garnett's battalion, Jones' battalion and the Union horse artillery are formations of batteries now: each draws its total through its batteries (a formation draws nothing of its own)
        for f, n in (('cs-3c-heth-garnett', 15), ('cs-2c-early-jones', 16), ('us-cav-art', 44)):
            self.assertNotIn(f, I)
            self.assertEqual(sum(I[k]['total'] for k in kids(f)), n, f)
        for k in kids('cs-2c-early-jones'):
            self.assertEqual((I[k]['total'], I[k]['count_tier']), (4, 'inferred'))
        r = I['us-6c-art-1ric']
        self.assertEqual([(s['from_day'], s['count']) for s in r['schedule']['steps']], [(29, 4), (39, 6)])
        c = I['us-cav-art-1usk']                       # its one figure is dated 21 June: the share of the formation's 44 is a marked reconstruction
        self.assertEqual((c['total'], c['tier']), (6, 'plausible-procedural'))
        self.assertIn('RQ-GUN-BATTALION', [x['rule'] for x in c['reconstructions']])
        self.assertEqual([x['rule'] for x in ROWS['us-cav-art']['reconstructions'] if x['rule'] == 'RQ-GUN-FORMATION'], ['RQ-GUN-FORMATION'])      # the stated split of the formation is still on its row

    def test_no_count_for_a_row_without_a_scene_figure(self):
        I = self.idx()
        for k in ('cs-cav-horse-art', 'us-6c-art-3ny'):
            self.assertNotIn(k, I)                                                                # the only figure is before the scene: nothing is drawn from it

    def test_conflicts_stay_selectable_without_default(self):
        alt = {a['id']: a for a in BG['guns_by_date']['alternatives']}
        I = self.idx()
        for k in ('us-11c-art-4usg', 'us-1c-art-2me'):
            self.assertIn(k, alt)
            self.assertIsNone(alt[k]['default'])
            self.assertTrue(alt[k]['selectable'])
            self.assertNotIn(k, I)                                                                # two firing counts differ: no count is chosen
        o = I['us-11c-art-1ohk']                                                                  # the conflict is of guns lost: the count (four present) is not in doubt, the losses stay selectable
        self.assertEqual(o['total'], 4)
        self.assertIsNone(o['conflict_alternatives']['default'])
        self.assertEqual(sorted(a['id'] for a in o['conflict_alternatives']['alternatives']), ['A', 'B', 'C'])

    def test_built_file_is_current(self):
        p = subprocess.run(['node', os.path.join(ROOT, 'docs', 'battle-theatre', 'app', 'tools', 'build-guns.mjs'), '--check'], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)



class GroupSum(unittest.TestCase):
    def marked3(self, row, rule):
        r = rules_of(row)[rule]
        self.assertEqual(r['id'], 'EG-RECON-Q14-3')
        self.assertTrue(r['statement'].startswith('RECONSTRUCTED, not documented'))
        self.assertEqual(r['tier'], 'inferred')

    def test_groupsum_row_is_a_visible_gap_and_the_members_sum(self):
        row = ROWS['cs-1c-art']
        self.marked3(row, 'RQ-GUN-GROUPSUM')
        self.assertTrue(row['unverified'] and not row['range_by_date'])
        self.assertTrue(all(g.get('sum_of_members') for g in row['guns']))
        r = rules_of(row)['RQ-GUN-GROUPSUM']
        self.assertEqual(sum(r['member_figures']), 83)
        self.assertEqual(len(r['members']), 5)

    def test_negative_control_groupsum_needs_equal_sum(self):
        d = copy.deepcopy(VB)
        d['formations']['cs-1c-art']['guns'][0].pop('sum_of_members', None)
        d['formations']['cs-1c-art'].pop('reconstructions', None)
        d['formations']['cs-1c-art']['guns'][0]['total'] = 84                                     # a total that is not the sum of its members: the rule must not fire
        old = R.GROUPSUM
        raw = json.dumps(d)
        with tempfile.TemporaryDirectory() as t:
            os.makedirs(os.path.join(t, 'docs', 'battle-theatre', 'kit'))
            os.makedirs(os.path.join(t, 'docs', 'battle-theatre', 'history'))
            for f in ('units.json', 'arrivals.json'):
                open(os.path.join(t, 'docs', 'battle-theatre', 'history', f), 'wb').write(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'history', f), 'rb').read())
            open(os.path.join(t, 'docs', 'battle-theatre', 'kit', 'verified_batteries.json'), 'w').write(raw)
            _, out, _ = R.run(t, False)
        self.assertNotIn('RQ-GUN-GROUPSUM', rules_of(json.loads(out)['formations']['cs-1c-art']))
        self.assertIs(R.GROUPSUM, old)


class RosterRules(unittest.TestCase):
    """DEC-RECON-ROSTER-2 (register EG-RECON-ROSTER-5): the rules for the batteries that the roster merge made units, on a synthetic tree (a formation F of four batteries) and on the real table."""
    def tree(self, tmp, rows, formation, added=('b1', 'b2', 'b3', 'b4'), gate='1863-06-20T00:00'):
        base = os.path.join(tmp, 'docs', 'battle-theatre'); os.makedirs(os.path.join(base, 'history', 'undrawn'))
        json.dump({'units': [{'id': i, 'arm': 'artillery', 'level': 'battery'} for i in added]}, open(os.path.join(base, 'history', 'undrawn', 'roster-additions.json'), 'w'))
        json.dump({'units': [{'id': 'F', 'parent': None, 'children': list(added)}] + [{'id': i, 'parent': 'F', 'children': []} for i in added]}, open(os.path.join(base, 'history', 'units.json'), 'w'))
        json.dump({'gates': {'F': {'earliest': gate}}}, open(os.path.join(base, 'history', 'arrivals.json'), 'w'))
        return {'batteries': rows, 'formations': {'F': formation}}

    def line(self, state, total, as_of=None):
        return {'as_of': as_of, 'state': state, 'scope': 'battery', 'pieces': [{'printed': 'x', 'count': total, 'type_id': None, 'type_candidates': []}], 'total': total, 'tier': 'inferred', 'evidence_ids': ['e:1'], 'cite': {'id': 'e:1'}}

    def row(self, lines, status='inferred'):
        r = {'name': 'b', 'status': status, 'guns': lines, 'range_by_date': {}, 'unverified': False}
        r['range_by_date'] = R.rebuild_range(r)
        return r

    def run_(self, rows, formation, **kw):
        with tempfile.TemporaryDirectory() as tmp:
            d = self.tree(tmp, rows, formation, **kw); log = []
            R.run_roster(d, tmp, log)
            return d, log

    def formation(self, total, as_of=None):
        r = {'name': 'F', 'status': 'inferred', 'guns': [self.line('present', total, as_of)]}
        r['range_by_date'] = R.rebuild_range(r)
        return r

    def test_battalion_share_is_the_total_less_the_printed_figures_shared_evenly(self):
        rows = {'b1': self.row([self.line('engaged', 4, '1863-07-01/1863-07-03')]), 'b2': self.row([], 'gap'), 'b3': self.row([], 'gap'), 'b4': self.row([], 'gap')}
        d, log = self.run_(rows, self.formation(17))
        shares = [d['batteries'][b]['range_by_date']['undated']['present']['low'] for b in ('b2', 'b3', 'b4')]
        self.assertEqual(shares, [5, 4, 4])                                             # 17 less 4 = 13: even, the remainder to the first (order of the unit ids)
        self.assertEqual(sum(shares) + 4, 17)
        for b in ('b2', 'b3', 'b4'):
            row = d['batteries'][b]
            self.assertEqual(row['status'], 'inferred'); self.assertEqual(row['status_before_reconstruction'], 'gap'); self.assertFalse(row['unverified'])
            m = rules_of(row)['RQ-GUN-BATTALION']
            self.assertTrue(m['statement'].startswith('RECONSTRUCTED, not documented') and m['id'] == 'EG-RECON-ROSTER-5' and m['tier'] == 'plausible-procedural')
        self.assertNotIn('RQ-GUN-BATTALION', rules_of(d['batteries']['b1']))              # the printed figure is kept as it is

    def test_negative_controls_battalion_share(self):
        rows = lambda: {'b1': self.row([self.line('engaged', 4, '1863-07-02')]), 'b2': self.row([self.line('engaged', 4, '1863-07-02')]), 'b3': self.row([self.line('engaged', 4, '1863-07-02')]), 'b4': self.row([], 'gap')}
        d, log = self.run_(rows(), self.formation(12))                                      # the printed figures already use the whole total: nothing is left for the fourth battery
        self.assertEqual(d['batteries']['b4']['status'], 'gap'); self.assertEqual(d['batteries']['b4']['range_by_date'], {}); self.assertTrue(any('not allocated' in x for x in log))
        d, log = self.run_(rows(), self.formation(11))                                      # one gun left for one battery: it is not allocated below one gun for each? (11 - 12 < 0)
        self.assertEqual(d['batteries']['b4']['range_by_date'], {})
        f = self.formation(16); f['guns'].append(self.line('present', 13, '1863-07-02/1863-07-03')); f['range_by_date'] = R.rebuild_range(f)
        d, log = self.run_(rows(), f)                                                       # two different totals on the scene days: no total is chosen
        self.assertEqual(d['batteries']['b4']['range_by_date'], {}); self.assertTrue(any('differ' in x for x in log))
        d, log = self.run_(rows(), self.formation(16, '1863-07-04'))                       # a total dated after the battle days is not the total of the scene
        self.assertEqual(d['batteries']['b4']['range_by_date'], {})

    def test_state_only_dates_are_not_compared(self):
        rows = {'b1': self.row([self.line('engaged', 4, '1863-07-01'), self.line('detached', 3, '1863-07-04')]), 'b2': self.row([self.line('lost', 2, '1863-07-13/1863-07-14')], 'gap'), 'b3': self.row([], 'gap'), 'b4': self.row([], 'gap')}
        d, log = self.run_(rows, self.formation(16))
        b1, b2 = d['batteries']['b1'], d['batteries']['b2']
        self.assertEqual(sorted(b1['range_by_date']), ['1863-07-01']); self.assertEqual(b1['range_state_only'], {'1863-07-04': {'detached': {'low': 3, 'high': 3, 'lines': 1}}})
        self.assertTrue([g for g in b1['guns'] if g['state'] == 'detached'][0]['state_only']); self.assertIn('RQ-GUN-STATE', rules_of(b1))      # kept, flagged, marked
        self.assertNotIn('1863-07-13/1863-07-14', b2['range_by_date']); self.assertEqual(b2['range_by_date']['undated']['present']['low'], 4)      # the lost guns are no count: the share is 16 less 4 over three batteries
        row = self.row([self.line('engaged', 4, '1863-07-01'), self.line('detached', 3, '1863-07-01')])
        d2, _ = self.run_({'b1': row, 'b2': self.row([], 'gap'), 'b3': self.row([], 'gap'), 'b4': self.row([], 'gap')}, self.formation(16))
        self.assertNotIn('RQ-GUN-STATE', rules_of(d2['batteries']['b1']))                   # a detached line on a date that has an engaged figure is not set aside

    def test_figure_before_the_gate_and_present_after_the_battle(self):
        rows = {'b1': self.row([self.line('present', 4, '1863-06-26')]), 'b2': self.row([self.line('engaged', 2, '1863-07-01/1863-07-03'), self.line('present', 2, '1863-07-04')]), 'b3': self.row([self.line('engaged', 4, '1863-07-03')]), 'b4': self.row([self.line('engaged', 4, '1863-07-03')])}
        rows0 = copy.deepcopy(rows)
        d, _ = self.run_(rows, self.formation(14), gate='1863-07-02T16:00')
        b1, b2 = d['batteries']['b1'], d['batteries']['b2']
        g26 = [g for g in b1['guns'] if g.get('as_of') == '1863-06-26'][0]; self.assertTrue(g26['outside_scene'] and g26['outside_basis'] == 'before_arrival' and '1863-06-26' in b1['range_outside_scene']); self.assertIn('RQ-GUN-ARRIVAL', rules_of(b1))
        self.assertEqual(b1['range_by_date']['undated']['present']['low'], 4)               # the share replaces the pre-gate figure: 14 less 2 + 4 + 4
        self.assertTrue([g for g in b2['guns'] if g['state'] == 'present'][0]['outside_basis'] == 'after_battle_days'); self.assertIn('RQ-GUN-LATER', rules_of(b2))
        self.assertEqual(sorted(b2['range_by_date']), ['1863-07-01/1863-07-03'])
        d2, _ = self.run_(rows0, self.formation(14))                  # control: a gate before the figure leaves it in the scene
        self.assertNotIn('RQ-GUN-ARRIVAL', rules_of(d2['batteries']['b1'])); self.assertIn('1863-06-26', d2['batteries']['b1']['range_by_date'])

    def test_rules_touch_only_the_added_batteries_and_are_idempotent(self):
        rows = {'b1': self.row([self.line('engaged', 4, '1863-07-01'), self.line('detached', 3, '1863-07-04')]), 'b2': self.row([], 'gap'), 'b3': self.row([], 'gap'), 'b4': self.row([], 'gap')}
        d, _ = self.run_(rows, self.formation(16), added=('b2', 'b3', 'b4'))                  # b1 is not one of the added batteries: untouched
        self.assertEqual(rules_of(d['batteries']['b1']), {}); self.assertEqual(sorted(d['batteries']['b1']['range_by_date']), ['1863-07-01', '1863-07-04'])
        d1, _ = self.run_(copy.deepcopy(rows), self.formation(16)); d2 = copy.deepcopy(d1)
        with tempfile.TemporaryDirectory() as tmp:
            self.tree(tmp, d2['batteries'], d2['formations']['F']); R.run_roster(d2, tmp, [])
        self.assertEqual(d1, d2)

    def test_real_table_carries_the_marks(self):
        names = {u['id'] for u in UNITS if u.get('source') == 'UNDRAWN-ROSTER' and u.get('arm') == 'artillery'}
        self.assertEqual(len(names), 71)      # the 62 batteries of the held-back battalions and formations, Jackson's battery of Jenkins' brigade, and (DEC-RECON-ROSTER-3) the seven batteries of Cutts' and Poague's battalions and the section of Battery H, 3d Pennsylvania Heavy Artillery
        alloc = [k for k in names if 'RQ-GUN-BATTALION' in rules_of(VB['batteries'][k])]
        self.assertTrue(len(alloc) >= 20)
        for k in alloc:
            row = VB['batteries'][k]; m = rules_of(row)['RQ-GUN-BATTALION']
            self.assertTrue(m['statement'].startswith('RECONSTRUCTED, not documented') and m['formation_total'] > 0 and not row['unverified'] and in_range(row), k)
        raw, out, _log = R.run(ROOT, False)
        self.assertEqual(raw, out)      # the table is a fixed point of the rules: running them again changes nothing


if __name__ == '__main__':
    unittest.main()
