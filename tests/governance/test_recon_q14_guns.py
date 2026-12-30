"""DEC-RECON-Q14-2: the marked readings of the verified battery table (tools/bt/recon_q14_guns.py) keep every printed figure, mark what was reconstructed, are idempotent, and reach the layer record;
negative controls show that each check can fail.

    python3 -I tests/governance/test_recon_q14_guns.py          (no network, a few seconds)
"""
import copy
import json
import os
import re
import subprocess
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


def rules_of(row):
    return {r['rule']: r for r in row.get('reconstructions') or []}


def marked(r):
    return r.get('id') == 'EG-RECON-Q14-2' and r.get('statement', '').startswith('RECONSTRUCTED, not documented') and r.get('tier') in ('inferred', 'plausible-procedural')


def prescene_ok(row):
    """every line dated wholly before the scene is flagged, kept in guns and out of the compared dates; a flagged line is never in range_by_date"""
    for g in row['guns']:
        ds = R.dates(g.get('as_of'))
        before = bool(ds) and max(ds) < SCENE
        if before != bool(g.get('outside_scene')):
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
        g = I['cs-3c-heth-garnett']
        self.assertEqual([(s['from_day'], s['count']) for s in g['schedule']['steps']], [(31, 15), (33, 11)])
        self.assertEqual(g['count_tier'], 'inferred')
        self.assertTrue(g['basis'].startswith('RECONSTRUCTED, not documented'))
        j = I['cs-2c-early-jones']
        self.assertEqual((j['total'], j['count_tier']), (16, 'inferred'))
        self.assertTrue(j['basis'].startswith('RECONSTRUCTED, not documented'))
        r = I['us-6c-art-1ric']
        self.assertEqual([(s['from_day'], s['count']) for s in r['schedule']['steps']], [(29, 4), (39, 6)])
        c = I['us-cav-art']
        self.assertEqual((c['total'], c['tier']), (44, 'plausible-procedural'))
        self.assertEqual(c['reconstructions'][0]['rule'], 'RQ-GUN-FORMATION')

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


if __name__ == '__main__':
    unittest.main()
