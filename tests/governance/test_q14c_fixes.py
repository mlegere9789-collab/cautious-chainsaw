"""Red-first tests of the second Q14 triage (GOVERNANCE/horde/Q14-TRIAGE.md, scratch run after 6e099116): each class (a) defect that the triage fixed in data or in a generator is pinned here.
Each test fails on the tree before the fix and passes after it (run it with Q14C_ROOT=<an export of the commit before the fix> to see the red state).

    python3 -I tests/governance/test_q14c_fixes.py          (no network, a few seconds)

The tests read the files that the product loads and the gate reads; none of them writes anything.
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.environ.get('Q14C_ROOT') or os.path.join(HERE, '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))


def jload(*parts):
    with open(os.path.join(BT, *parts), encoding='utf-8') as f:
        return json.load(f)


class WeaponsTierIsNotAboveItsEvidence(unittest.TestCase):
    """Q14.1: a weapons-table row says `documented` while its own tier_basis says claim_support_verified is false and no manual item (drill/*.json) confirms it: a tier above its evidence (CLAUDE.md Law cl.4)."""

    def rows(self):
        W = jload('kit', 'weapons.json')
        return list((W.get('weapons') or {}).items())

    def test_no_small_arm_row_is_documented_without_a_manual_confirmation(self):
        bad = [wid for wid, r in self.rows() if r.get('tier') == 'documented' and not r.get('manual_confirmation') and 'claim_support_verified false' in str(r.get('tier_basis'))]
        self.assertEqual(bad, [], 'rows that say documented on a source list whose claim support was never verified: %s' % bad)

    def test_a_downgraded_row_keeps_the_printed_tier_and_says_why(self):
        W = jload('kit', 'weapons.json')['weapons']
        for wid in ('m1861_springfield', 'sharps_carbine', 'whitworth_rifle'):
            r = W[wid]
            self.assertEqual(r['tier'], 'inferred', wid)
            self.assertIn('claim support', r.get('tier_note', ''), wid)
            self.assertTrue(r.get('source_keys'), wid)         # the sources stay named: only the tier moves

    def test_the_generator_and_the_checked_in_table_agree(self):
        import build_kit_data as B
        _ks, w, _a, _c = B.build_tables()
        cur = jload('kit', 'weapons.json')
        self.assertEqual(w['weapons'], cur['weapons'])


if __name__ == '__main__':
    unittest.main()
