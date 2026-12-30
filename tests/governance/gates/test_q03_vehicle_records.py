"""Q03.7 on the REAL type records of app/data/artillery-train.json (DEC-DELEG-K K6, EG-0966).

The gate's own fixtures (test_q03.py) prove the rule; this file proves what the shipped data says. A vehicle type passes only with a valid_from, a valid_to and the army it
served; K6 allows (a) a type documented for the Union only to be drawn for the Confederate army MARKED INFERRED and never documented, and (b) an open end that no source gives
MARKED plausible-procedural. The limber and the caisson are in the printed Union manual (FIELDART-1863, approved 6 March 1860, printed 1863: ART-FA-07, 09, 55, 71, 72, 80); the
battery wagon and the forge had only forum quotes: their window now comes from dated passages of the held Official Records (Ser. III vol. 2, 27 May 1862) and the Southern Historical Society Papers (vol. 12), DEC-RECON-EXISTENCE-1.

    python3 -m unittest discover -s tests/governance/gates -p 'test_q03_vehicle_records.py' -v"""
import json
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib'))
import q03_structures as S  # noqa: E402

TRAIN = json.load(open(os.path.join(BT, 'app', 'data', 'artillery-train.json'), encoding='utf-8'))
MANUAL = {i['id']: i for i in json.load(open(os.path.join(BT, 'drill', 'drill_artillery.json'), encoding='utf-8'))['items']}


class Rec:
    def __init__(self):
        self.items = {}

    def item(self, iid, result, reason, ev=None, **kw):
        self.items[iid] = (result, reason, ev or {})


class Env:
    @staticmethod
    def btp(p):
        return os.path.join(BT, p)


class R:
    @staticmethod
    def struct():
        return []


class Inp:
    train = TRAIN


def run(train=None):
    inp = Inp()
    inp.train = train if train is not None else TRAIN
    dump = {'train': {'by_army': {a: {k: 3 for k in S.KIND_OF_VEHICLE} for a in ('union', 'confederate')}, 'times': []}}
    rec = Rec()
    S.q037(Env, rec, inp, dump, R)
    return rec.items


class VehicleRecords(unittest.TestCase):
    def test_the_limber_and_the_caisson_pass_for_both_armies(self):
        out = run()
        for kind in ('limber', 'caisson'):
            for army in ('union', 'confederate'):
                self.assertEqual(out['Q03/Q03.7/%s/%s' % (kind, army)][0], 'PASS', (kind, army, out['Q03/Q03.7/%s/%s' % (kind, army)][1]))

    def test_the_battery_wagon_and_the_forge_have_a_window_from_dated_passages_marked_by_tier(self):
        """DEC-RECON-EXISTENCE-1: the window of the two types comes from the passages of GOVERNANCE/recon_existence/evidence.json (each re-found in the held text), not from the weak PDF sources."""
        out = run()
        ev = json.load(open(os.path.join(BT, 'GOVERNANCE', 'recon_existence', 'evidence.json'), encoding='utf-8'))['evidence']
        for kind, k in (('wagon', 'battery_wagon'), ('forge', 'forge')):
            for army in ('union', 'confederate'):
                self.assertEqual(out['Q03/Q03.7/%s/%s' % (kind, army)][0], 'PASS', (kind, army, out['Q03/Q03.7/%s/%s' % (kind, army)][1]))
            v = TRAIN['vehicles'][k]
            self.assertEqual(v['valid_from'], '1862-05-27', k)
            self.assertEqual(v['valid_from_tier'], 'documented', k)
            self.assertEqual(v['valid_to'], 'open', k)
            self.assertEqual(v['valid_to_tier'], 'plausible-procedural', k)
            self.assertEqual(v['army_basis']['union']['tier'], 'documented', k)
            self.assertEqual(v['army_basis']['confederate']['tier'], 'inferred', k)           # the Confederate use rests on a retrospective passage of 1884
            self.assertEqual(v['tier'], 'inferred', k)                                         # the record tier is never promoted
            for army in ('union', 'confederate'):
                for e in v['army_basis'][army]['evidence']:
                    self.assertTrue(ev[e]['verified'], e)

    def test_the_window_is_the_manual_date_the_open_end_is_marked_and_the_confederate_use_is_inferred(self):
        for k in ('limber', 'caisson'):
            v = TRAIN['vehicles'][k]
            self.assertEqual(v['valid_from'], '1860-03-06', k)
            self.assertIn('approved 6 March 1860', v['valid_from_basis'], k)
            self.assertEqual(v['valid_from_tier'], 'documented', k)
            self.assertEqual(v['valid_to'], 'open', k)
            self.assertEqual(v['valid_to_tier'], 'plausible-procedural', k)
            self.assertEqual(sorted(v['army']), ['confederate', 'union'], k)
            ab = v['army_basis']
            self.assertEqual(ab['union']['tier'], 'documented', k)
            self.assertEqual(ab['confederate']['tier'], 'inferred', k)
            self.assertNotEqual(ab['confederate'].get('manual_item_ids'), None)
            self.assertEqual(v['tier'], 'inferred', k)          # the record tier is never promoted

    def test_every_manual_item_cited_exists_is_documented_and_is_of_the_union_manual(self):
        for k in ('limber', 'caisson'):
            ids = TRAIN['vehicles'][k]['army_basis']['union']['manual_item_ids']
            self.assertTrue(ids, k)
            for i in ids:
                self.assertIn(i, MANUAL, i)
                self.assertEqual(MANUAL[i]['manual'], 'FIELDART-1863', i)
                self.assertEqual(MANUAL[i]['tier'], 'documented', i)

    def test_the_cited_items_actually_name_the_vehicle(self):
        word = {'limber': 'limber', 'caisson': 'caisson'}
        for k, w in word.items():
            ids = TRAIN['vehicles'][k]['army_basis']['union']['manual_item_ids']
            self.assertTrue(any(w in MANUAL[i]['paraphrase'].lower() for i in ids), k)

    def test_the_gate_still_fails_a_window_that_starts_after_the_first_scene_day(self):
        t = json.loads(json.dumps(TRAIN))
        t['vehicles']['limber']['valid_from'] = '1864-01-01'
        self.assertEqual(run(t)['Q03/Q03.7/limber/union'][0], 'FAIL')


if __name__ == '__main__':
    unittest.main()
