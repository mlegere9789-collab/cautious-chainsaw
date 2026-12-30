"""Q20 triage: the classifier names a cause for every non-passing item of the stored gate record, every cause has a declared kind, and the written triage is what the generator gives.

    python3 -m unittest discover -s tests/governance/gates -p 'test_q20_triage.py' -v"""
import json
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import q20_triage as T  # noqa: E402

RESULT = json.load(open(T.RESULT, encoding='utf-8'))


class Q20Triage(unittest.TestCase):
    def test_every_non_passing_item_has_a_cause_and_the_counts_add_up(self):
        t = T.tally(RESULT)
        self.assertEqual([k for k in t if k[2] == 'unclassified'], [])
        c = RESULT['counts']
        self.assertEqual(sum(t.values()), c['FAIL'] + c['BLOCKED-INPUT'] + c['NOT-RUN'])

    def test_every_cause_has_a_kind_and_text(self):
        for k, (kind, what, owed) in T.CAUSE.items():
            self.assertIn(kind, ('product', 'record', 'owner', '-'), k)
            self.assertTrue(what and owed, k)

    def test_a_negative_control_unknown_item_is_unclassified_and_passing_items_are_not_counted(self):
        self.assertEqual(T.classify({'check': 'Q20.9', 'result': 'FAIL', 'reason': 'x', 'evidence': {}}), 'unclassified')
        self.assertEqual(T.tally({'items': [{'check': 'Q20.1', 'result': 'PASS', 'reason': ''}]}), {})

    def test_the_classifier_reads_the_failed_condition_not_only_the_sub_gate(self):
        it = {'check': 'Q20.3', 'result': 'FAIL', 'reason': 'manifest: soldier types', 'evidence': {'conditions': [{'name': 'soldier types: a trooper, an officer', 'ok': False}, {'name': 'horse furniture', 'ok': True}]}}
        self.assertEqual(T.classify(it), 'no-officer-or-trumpeter-union')
        it['evidence']['conditions'][1]['ok'] = False
        self.assertEqual(T.classify(it), 'confederate-furniture-arms-types')

    def test_the_written_triage_is_what_the_generator_gives(self):
        t = T.tally(RESULT)
        want = T.render(t, None, RESULT, None)
        self.assertEqual(open(T.OUT, encoding='utf-8', newline='').read(), want)


if __name__ == '__main__':
    unittest.main()
