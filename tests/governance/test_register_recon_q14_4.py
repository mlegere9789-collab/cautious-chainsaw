"""EG-RECON-Q14-4 (DEC-RECON-Q14-4): register entry in step; the published list of gun stretches with no target is consistent with the rule it names (distance <= sigma), and the check has a negative control."""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import register_recon_q14_4 as R  # noqa: E402

G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')


def violations(doc):
    """rows that do not obey the rule, or whose totals disagree"""
    bad = [r for r in doc['rows'] if not (r['sigma_m'] > 0 and r['distance_m'] <= r['sigma_m'])]
    tot = {}
    for r in doc['rows']:
        tot[r['battery']] = tot.get(r['battery'], 0) + 1
    if tot != doc['batteries'] or len(doc['rows']) != doc['pieces']:
        bad.append('totals')
    return bad


class Entry(unittest.TestCase):
    def test_register_in_step(self):
        p = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'register_recon_q14_4.py'), '--check'], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_entry_text(self):
        e = R.E1
        self.assertEqual(e['tier'], 'plausible-procedural')
        self.assertEqual(e['status'], 'open')
        for w in ('EG-GUN-04', 'Cabell', 'DEC-RECON-Q14-4', '84 m', '98 m'):
            self.assertIn(w, ' '.join(str(v) for v in e.values()))

    def test_list_obeys_its_rule(self):
        doc = json.load(open(os.path.join(G, 'gun_fire_unresolved.json'), encoding='utf-8'))
        self.assertEqual(violations(doc), [])
        for b in ('cs-1c-mclaws-cabell-1ncarta', 'cs-1c-mclaws-cabell-1richmondhowitzers', 'cs-1c-mclaws-cabell-pulaskiga', 'cs-1c-mclaws-cabell-troupga'):
            self.assertIn(b, doc['batteries'])

    def test_negative_control(self):
        doc = json.load(open(os.path.join(G, 'gun_fire_unresolved.json'), encoding='utf-8'))
        doc['rows'][0] = dict(doc['rows'][0], distance_m=doc['rows'][0]['sigma_m'] + 14)          # a resolved range does not belong here
        self.assertNotEqual(violations(doc), [])


if __name__ == '__main__':
    unittest.main()
