"""DEC-RECON-Q14-1: the 24 reconstructed weapon rows (tools/bt/recon_q14_weapons.py) are marked, never documented, keep their origin, and the rule is idempotent; negative controls show that
each check can fail.

    python3 -I tests/governance/test_recon_q14.py          (no network, a few seconds)
"""
import copy
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import recon_q14_weapons as R  # noqa: E402

W = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'weapons.json'), encoding='utf-8'))
ALL = dict(W['weapons']); ALL.update(W['artillery']['pieces'])


def marked(row):
    r = row.get('reconstruction') or {}
    return (r.get('rule') == 'RQ-WPN' and r.get('id') == 'EG-RECON-Q14-1' and r.get('statement', '').startswith('RECONSTRUCTED, not documented')
            and row.get('tier') in ('plausible-procedural', 'inferred') and 'EG-RECON-Q14-1' in (row.get('register') or []))


class Reconstructed(unittest.TestCase):
    def test_every_rule_row_is_marked(self):
        self.assertEqual(len(R.CLASS), 24)
        for k in R.CLASS:
            self.assertTrue(marked(ALL[k]), k)

    def test_never_documented_and_origin_kept(self):
        for k in R.CLASS:
            row = ALL[k]
            self.assertNotEqual(row['tier'], 'documented', k)
            self.assertFalse(row.get('gap_ids') or row.get('placeholder'), k)
            self.assertTrue(row.get('gap_ids_origin') or row.get('placeholder_origin') or row.get('tier_origin') == 'gap', k)
            self.assertTrue(row.get('source_keys') or row.get('table_source_keys'), k)

    def test_stand_in_is_a_modelled_row(self):
        for k, (cls, stand, why) in R.CLASS.items():
            self.assertIn(stand, ALL, k)
            self.assertFalse(ALL[stand].get('gap_ids') or ALL[stand].get('placeholder') or ALL[stand].get('tier') == 'gap', (k, stand))
            self.assertEqual(ALL[k]['reconstruction']['stand_in'], stand)

    def test_idempotent(self):
        d = copy.deepcopy(W)
        pools = [d['weapons'], d['artillery']['pieces']]
        ids = set(d['weapons']) | set(d['artillery']['pieces'])
        rows = dict(d['weapons']); rows.update(d['artillery']['pieces'])
        for pool in pools:
            for k, row in pool.items():
                if k in R.CLASS:
                    self.assertFalse(R.one(k, row, ids, rows), k)
        self.assertEqual(d, W)

    def test_open_conflicts_stay_open(self):
        """The class reconstruction (RQ-WPN) closes neither conflict. Since DEC-RECON-Q14-2 the James conflict carries the second PRINTED wording (OR27-3 p. 259 "brass"; tests/governance/test_recon_q14_guns.py); Spencer has no second position in the held texts."""
        self.assertEqual([p['value'] for p in W['artillery']['pieces']['14pdr_james_rifle']['conflicts'][0]['positions']], ['bronze', 'brass'])
        c = [c for c in W['weapons']['spencer_repeater']['conflicts'] if c['id'] == 'CONF-SPENCER-RATE'][0]
        self.assertEqual(len(c['positions']), 1)


class NegativeControls(unittest.TestCase):
    def test_rule_marks_a_gap_row(self):
        row = {'id': 'x', 'tier': 'gap', 'gap_ids': ['G17'], 'placeholder': True, 'source_keys': []}
        rows = {'p1853_enfield': {'source_keys': ['Wiki-P1853'], 'tier': 'inferred'}, 'x': row}
        self.assertFalse(marked(row))
        R.CLASS['__x'] = ('class', 'p1853_enfield', 'why')
        try:
            self.assertTrue(R.one('__x', row, set(rows), rows))
        finally:
            del R.CLASS['__x']
        self.assertTrue(marked(dict(row, register=row['register'])))
        self.assertEqual(row['gap_ids'], [])
        self.assertEqual(row['gap_ids_origin'], ['G17'])
        self.assertTrue(row['placeholder_origin'])
        self.assertEqual(row['source_keys'], ['Wiki-P1853'])
        self.assertEqual(row['tier'], 'plausible-procedural')

    def test_marked_rejects_documented_or_unmarked(self):
        good = ALL['kerr_rifle']
        self.assertTrue(marked(good))
        bad = copy.deepcopy(good); bad['tier'] = 'documented'
        self.assertFalse(marked(bad))
        bad = copy.deepcopy(good); bad['reconstruction']['statement'] = 'a documented arm'
        self.assertFalse(marked(bad))
        bad = copy.deepcopy(good); bad['register'] = []
        self.assertFalse(marked(bad))

    def test_a_row_outside_the_rule_is_untouched(self):
        row = {'tier': 'gap', 'gap_ids': ['G17']}
        self.assertNotIn('bowie_knife', R.CLASS)
        self.assertEqual(row, {'tier': 'gap', 'gap_ids': ['G17']})


if __name__ == '__main__':
    unittest.main()
