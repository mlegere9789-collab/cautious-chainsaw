"""EG-RECON-Q06-1 (DEC-RECON-Q06-1): the register entry, its search log and its index row are what tools/bt/register_recon_q06_1.py gives (idempotent), and the entry says what it must say."""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import register_recon_q06_1 as R  # noqa: E402

G = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE')


class Entry(unittest.TestCase):
    def test_in_step_and_idempotent(self):
        p = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'register_recon_q06_1.py'), '--check'], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_entry_marks_and_names_what_it_is(self):
        e = R.E1
        self.assertEqual(e['tier'], 'plausible-procedural')
        self.assertEqual(e['status'], 'open')
        for word in ('East Cavalry Field', 'headingPlans', 'RC-HORSEART-1', 'DEC-RECON-Q06-1'):
            self.assertIn(word, e['title'] + e['desc'] + e['subst'] + e['why'] + e['owner_q'] + e['marking'])
        md = open(os.path.join(G, 'register', 'EG-RECON-Q06-1.md'), encoding='utf-8').read()
        self.assertIn('| Owner decision and date | (filled only from the Decision Log) |', md)
        self.assertNotIn('DECIDED', md)

    def test_search_log_is_dated_and_says_no_text_was_searched(self):
        self.assertIn('No report text searched', R.E1['searched'])
        log = json.load(open(os.path.join(G, 'register', 'search_logs', 'EG-RECON-Q06-1.json'), encoding='utf-8'))
        self.assertTrue(log)
        for row in log:
            self.assertEqual(sorted(row), sorted(['source_id', 'locator', 'date_searched', 'result', 'note']))
            self.assertRegex(row['date_searched'], r'^\d{4}-\d\d-\d\d$')

    def test_index_row_once(self):
        idx = json.load(open(os.path.join(G, 'register_index.json'), encoding='utf-8'))
        self.assertEqual([x['id'] for x in idx].count('EG-RECON-Q06-1'), 1)
