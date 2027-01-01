"""The staged Q06 gate change (horde/q06-staging) stays in step with the gate: it applies cleanly while the gate reads the default plan of every scenario, and the README names the cause."""
import os, subprocess, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ST = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'q06-staging')
GATE = os.path.join(ROOT, 'tools', 'bt', 'gates', 'q06_path.mjs')


class StagedQ06(unittest.TestCase):
    def test_gate_reads_default_plan_and_patch_applies(self):
        src = open(GATE, encoding='utf-8').read()
        if 'layer.plansFor' in src:
            self.skipTest('the gate reads the plan of the scenario already: the staged patch is applied')
        r = subprocess.run(['git', 'apply', '--check', os.path.join(ST, 'q06-plan-of-scenario.patch')], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_patch_changes_only_the_plan_source(self):
        p = open(os.path.join(ST, 'q06-plan-of-scenario.patch'), encoding='utf-8').read()
        self.assertIn('layer.plansFor({ choices: sc.choices, optionText: sc.optionText })', p)
        added = [l for l in p.splitlines() if l.startswith('+') and not l.startswith('+++')]
        self.assertEqual(len(added), 1)
        self.assertNotIn('threshold', p.lower())
        self.assertNotIn('JOIN_M', p)

    def test_readme_present(self):
        t = open(os.path.join(ST, 'README.md'), encoding='utf-8').read()
        self.assertIn('STAGED, NOT APPLIED', t)
        self.assertIn('1,132', t)
