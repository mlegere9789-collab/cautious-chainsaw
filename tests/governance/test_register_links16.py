"""Tests of the R16-2 register links (gate Q23.8 `open-gaps-no-usable-register-entry`), cinema round 16.

    python3 tests/governance/test_register_links16.py
Every datum that the layer or the data calls an open gap names an OPEN register entry that has a file; the new entries are what tools/bt/register_data16.py writes; the builders refuse an open-gap datum
that has no entry (a new gap class needs its entry first)."""
import json
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
GOV = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')


def idx():
    return {e['id']: e for e in json.load(open(os.path.join(GOV, 'register_index.json'), encoding='utf-8'))}


def is_open(i, eid):
    return eid in i and i[eid]['status'] in ('open', 'awaiting owner') and os.path.isfile(os.path.join(GOV, 'register', eid + '.md'))


class Links(unittest.TestCase):
    def test_the_entries_are_what_the_tool_writes(self):
        r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'register_data16.py'), '--check'], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_every_entry_the_conflicts_name_is_open_and_has_a_file(self):
        i = idx()
        src = open(os.path.join(ROOT, 'tools', 'bt', 'build_conflict_defaults.mjs'), encoding='utf-8').read()
        block = src[src.index('export const CONFLICT_REGISTER'):src.index('const reg = ')]
        ids = set(re.findall(r"'(EG-[A-Z0-9-]+)'", block))
        self.assertGreaterEqual(len(ids), 25)
        for e in sorted(ids):
            self.assertTrue(is_open(i, e), e)

    def test_conflict_defaults_carry_the_link_on_every_open_gap_option_and_on_nothing_else(self):
        d = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'app', 'data', 'conflict-defaults.json'), encoding='utf-8'))['conflicts']
        i = idx()
        n = 0
        for cid, c in d.items():
            for o in list(c.get('scenarios', [])) + list(c.get('positions', [])) + ([c['previous_default']] if c.get('previous_default') else []):
                if o.get('tier') == 'open gap':
                    n += 1
                    self.assertTrue(o.get('register') and all(is_open(i, e) for e in o['register']), (cid, o.get('id')))
                else:
                    self.assertNotIn('register', o, (cid, o.get('id')))
        self.assertEqual(n, 99)

    def test_kit_specs_link_every_open_member_to_open_entries(self):
        i = idx()
        k = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'kit_specs.json'), encoding='utf-8'))
        sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
        import kit_register as KR
        n = 0
        for uid, u in k['units'].items():
            p = u.get('printed')
            if isinstance(p, dict) and KR.reads_open(p.get('tier')):
                n += 1
                self.assertTrue(p.get('register') and all(is_open(i, e) for e in p['register']), uid)
        self.assertEqual(n, 81)

    def test_the_layer_units_name_their_entries(self):
        i = idx()
        for rel, ids in (('docs/battle-theatre/app/src/history/strength.mjs', ('EG-0942', 'EG-D16-03')), ('docs/battle-theatre/app/src/history/kit.mjs', ('EG-D16-01',)), ('docs/battle-theatre/app/src/history/real.mjs', ('EG-D16-02',))):
            t = open(os.path.join(ROOT, *rel.split('/')), encoding='utf-8').read()
            for e in ids:
                self.assertIn(e, t, (rel, e))
                self.assertTrue(is_open(i, e), e)

    def test_the_position_ledgers_carry_the_link_on_every_open_gap_row(self):
        i = idx()
        want = {'A': 'EG-D16-05', 'B': 'EG-D16-06', 'C': 'EG-D16-07', 'D': 'EG-D16-08'}
        for k, e in want.items():
            self.assertTrue(is_open(i, e), e)
            n = 0
            for line in open(os.path.join(ROOT, 'docs', 'battle-theatre', 'history', 'positions', 'positions_%s.jsonl' % k), encoding='utf-8'):
                if line.strip():
                    r = json.loads(line)
                    if r.get('tier') == 'open gap':
                        n += 1
                        self.assertEqual(r.get('register'), [e], r['claim_id'])
            self.assertGreater(n, 0)

    def test_the_vegetation_gaps_name_the_filed_entries(self):
        i = idx()
        d = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'app', 'data', 'vegetation.json'), encoding='utf-8'))
        self.assertEqual(len(d['gaps']), 25)
        for g in d['gaps']:
            self.assertEqual(g['register'], 'EG-VEG-' + g['id'])
            self.assertTrue(is_open(i, g['register']), g['register'])

    def test_a_builder_refuses_an_open_gap_with_no_entry(self):
        src = open(os.path.join(ROOT, 'tools', 'bt', 'build_conflict_defaults.mjs'), encoding='utf-8').read()
        self.assertIn("an open-gap option and no register entry in CONFLICT_REGISTER", src)
        self.assertIn('OPEN_GAP_REGISTER has no entry for it', open(os.path.join(ROOT, 'tools', 'bt', 'build_structures.py'), encoding='utf-8').read())
        self.assertIn('names gap', open(os.path.join(ROOT, 'tools', 'bt', 'kit_register.py'), encoding='utf-8').read())


if __name__ == '__main__':
    unittest.main()
