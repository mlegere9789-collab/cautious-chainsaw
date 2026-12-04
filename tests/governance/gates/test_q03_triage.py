"""Q03 triage: the classifier names a cause for every FAIL, BLOCKED-INPUT and NOT-RUN item of the stored gate record, every record or owner cause has a register proposal, and the register
entries the flag rule maps (gates/q03_flags.json) exist, are open and complete at link level L1.

    python3 -m unittest discover -s tests/governance/gates -p 'test_q03_triage.py' -v"""
import json
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates'))
import q03_triage as T  # noqa: E402
import propose_q03_gaps as P  # noqa: E402

RESULT = json.load(open(T.RESULT, encoding='utf-8'))
GOV = T.GOV


class Triage(unittest.TestCase):
    def test_every_non_passing_item_has_a_cause(self):
        rows = T.tally(RESULT)
        self.assertEqual([k for k in rows if k.endswith('|unclassified')], [])
        c = RESULT['counts']
        self.assertEqual(sum(rows.values()), c['FAIL'] + c['BLOCKED-INPUT'] + c['NOT-RUN'])

    def test_the_cause_table_names_every_cause_the_classifier_returns(self):
        for k in T.tally(RESULT):
            self.assertIn(k.split('|')[2], T.CAUSE)

    def test_the_classifier_is_deterministic_and_total_on_a_fabricated_item(self):
        it = {'check': 'Q03.9', 'result': 'FAIL', 'id': 'Q03/Q03.9/x', 'reason': 'x', 'evidence': {}}
        self.assertEqual(T.classify(it), 'unclassified')

    def test_a_later_building_and_a_constant_star_count_are_product_causes(self):
        self.assertEqual(T.CAUSE['later-building-outline'][0], 'product')
        self.assertEqual(T.CAUSE['star-count-constant'][0], 'product')
        it = {'check': 'Q03.2', 'result': 'FAIL', 'id': 'Q03/Q03.2/stars/1863-07-04', 'reason': 'x', 'evidence': {}}
        self.assertEqual(T.classify(it), 'star-count-constant')

    def test_a_kind_is_declared_for_every_cause(self):
        for k, (kind, meaning, fix) in T.CAUSE.items():
            self.assertIn(kind, ('product', 'record', 'owner', '-'), k)
            self.assertTrue(meaning and fix, k)


class Proposals(unittest.TestCase):
    def test_every_record_or_owner_cause_is_mapped_to_a_proposal(self):
        for cause, (kind, _, _) in T.CAUSE.items():
            if kind in ('record', 'owner'):
                self.assertIn(cause, P.MAP, cause)
        self.assertEqual([c for c in P.MAP if c not in T.CAUSE], [])

    def test_every_mapped_proposal_is_built_and_integrated_into_the_register(self):
        built = {e['id'] for e in P.build(RESULT)}
        idx = {e.get('proposed_id'): e for e in json.load(open(os.path.join(GOV, 'register_index.json'), encoding='utf-8'))}
        for cause, pid in P.MAP.items():
            if pid:
                self.assertIn(pid, built, cause)
                self.assertIn(pid, idx, '%s is not integrated: run tools/bt/register_from_proposed.py' % pid)
                self.assertEqual(idx[pid]['status'], 'open')

    def test_the_flag_map_names_only_open_complete_entries_with_an_owner_question(self):
        import oobgates_common as og
        fm = json.load(open(os.path.join(ROOT, 'tools', 'bt', 'gates', 'q03_flags.json'), encoding='utf-8'))['flags']
        ids = set()
        for spec in fm.values():
            ids |= set(spec.get('register_ids') or [])
            for v in (spec.get('by_dispute') or {}).values():
                ids |= set(v)

        class Env:
            root, gov = ROOT, GOV
        for eid in sorted(ids):
            st = og.register_state(Env, eid)
            self.assertTrue(st['open'] and st['fields_ok'] and st['owner_q_ok'], '%s: %s' % (eid, st))
        self.assertTrue(fm['FLAG_KEPI_PRIVATE_PURCHASE']['register_ids'] and fm['FLAG_BADGE_UNRESOLVED']['register_ids'])
        self.assertTrue(all(fm['DISPUTED_FLAGGED']['by_dispute'].values()))


if __name__ == '__main__':
    unittest.main()
