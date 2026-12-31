"""The staged Q03 gate change (horde/q03-staging) stays in step with the gate: it applies cleanly while the gate still omits the staff map, and the README names the cause."""
import os, subprocess, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ST = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'q03-staging')
GATE = os.path.join(ROOT, 'tools', 'bt', 'gates', 'q03_anachronism.py')


class StagedQ03(unittest.TestCase):
    def test_gate_omits_staff_map_and_patch_applies(self):
        src = open(GATE, encoding='utf-8').read()
        if "get('staff')" in src:
            self.skipTest('the gate reads the staff map already: the staged patch is applied')
        r = subprocess.run(['git', 'apply', '--check', os.path.join(ST, 'q03-staff-map.patch')], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_patch_uses_the_product_mirror_not_new_rules(self):
        p = open(os.path.join(ST, 'q03-staff-map.patch'), encoding='utf-8').read()
        self.assertIn('CF.staff_marks(m, u)', p)
        self.assertNotIn('threshold', p.lower())

    def test_readme_present(self):
        t = open(os.path.join(ST, 'README.md'), encoding='utf-8').read()
        self.assertIn('STAGED, NOT APPLIED', t)
        self.assertIn('66', t)
