"""R22 phase D (DEC-R22-EPILOGUE-LOOK-1): the register entry of the epilogue look (procedural hair, hands, face, bandage, ground shadows; grey platform; WebGPU open), its index row and the three dated notes are what
tools/bt/register_r22_epilogue_look.py writes (idempotent); the entry is open, marked plausible-procedural, and names what is still a reconstruction."""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import register_r22_epilogue_look as R  # noqa: E402

G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')


class Entry(unittest.TestCase):
    def test_in_step_and_idempotent(self):
        p = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'register_r22_epilogue_look.py'), '--check'], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_entry_is_marked_and_names_what_stays_open(self):
        e = R.NEW[0]
        self.assertEqual(e['tier'], 'plausible-procedural')
        for word in ('hair', 'hands', 'bandage', 'blob shadow', 'WebGPU', 'likeness', 'grey'):
            self.assertIn(word, e['desc'])
        self.assertEqual(sorted(R.UPDATES), ['EG-0996', 'EG-0999', 'EG-1000'])

    def test_entry_is_in_the_index_and_open(self):
        idx = json.load(open(os.path.join(G, 'register_index.json'), encoding='utf-8'))
        rows = [r for r in idx if r.get('proposed_id') == R.NEW[0]['id']]
        self.assertEqual(len(rows), 1)
        self.assertTrue(os.path.exists(os.path.join(G, 'register', rows[0]['id'] + '.md')))


if __name__ == '__main__':
    unittest.main()
