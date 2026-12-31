"""EG-RECON-Q14-3 (DEC-RECON-Q14-3): the register entry, its search log and its index row are what tools/bt/register_recon_q14_3.py gives (idempotent), and the entry says what it must say."""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import register_recon_q14_3 as R  # noqa: E402

G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')


class Entry(unittest.TestCase):
    def test_in_step_and_idempotent(self):
        p = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'register_recon_q14_3.py'), '--check'], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_entry_marks_and_holds_what_stays_open(self):
        e = R.E1
        self.assertEqual(e['tier'], 'inferred')
        self.assertEqual(e['status'], 'open')
        for word in ('4th US G', '2nd Maine B', 'state 11', 'G-04', 'G-08', 'CONF-SPENCER-RATE', 'STAGED'):
            self.assertIn(word, e['title'] + e['why'])
        md = open(os.path.join(G, 'register', 'EG-RECON-Q14-3.md'), encoding='utf-8').read()
        self.assertIn('| Owner decision and date | (filled only from the Decision Log) |', md)
        self.assertNotIn('DECIDED', md)

    def test_search_log_is_dated_and_complete(self):
        log = json.load(open(os.path.join(G, 'register', 'search_logs', 'EG-RECON-Q14-3.json'), encoding='utf-8'))
        self.assertTrue(log)
        for row in log:
            self.assertEqual(sorted(row), sorted(['source_id', 'locator', 'date_searched', 'result', 'note']))
            self.assertRegex(row['date_searched'], r'^\d{4}-\d\d-\d\d$')

    def test_index_row_once(self):
        idx = json.load(open(os.path.join(G, 'register_index.json'), encoding='utf-8'))
        self.assertEqual([x['id'] for x in idx].count('EG-RECON-Q14-3'), 1)

    def test_decision_log_names_the_entry_without_the_forbidden_word(self):
        t = open(os.path.join(G, 'decision_log.md'), encoding='utf-8').read()
        i = t.index('### DEC-RECON-Q14-3.')
        self.assertIn('EG-RECON-Q14-3', t[i:])
        self.assertNotIn('DECIDED', t[i:])


if __name__ == '__main__':
    unittest.main()
