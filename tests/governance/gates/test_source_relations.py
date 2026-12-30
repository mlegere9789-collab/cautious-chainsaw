"""Tests of the recorded relations between sources (Q19.3), cinema round 16: tools/bt/gates/lib/source_relations.json, written by tools/bt/source_relations_scan.py from the held texts.

    python3 tests/governance/gates/test_source_relations.py
The scan test needs the held texts under tmp/library (the main checkout's `tmp`) and is skipped where they are absent."""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
REL = os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib', 'source_relations.json')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib'))


def rel():
    with open(REL, encoding='utf-8') as f:
        return json.load(f)['relations']


class Relations(unittest.TestCase):
    def test_every_relation_is_either_a_root_or_derived_and_says_why(self):
        r = rel()
        self.assertGreaterEqual(len(r), 10)
        for k, d in r.items():
            self.assertTrue(('independent_of' in d) != ('derived_from' in d), k)
            if 'independent_of' in d:
                self.assertEqual(d['independent_of'], [], k)          # a root names nothing it copies
            else:
                self.assertTrue(d['derived_from'] and all(isinstance(x, str) for x in d['derived_from']), k)
                self.assertEqual(sorted(d['cites_read']), sorted(d['derived_from']), k)    # every derivation was read in the text, with its context
            self.assertTrue(d['basis'] and d['work'], k)

    def test_the_gate_reads_them_and_shows_independence_only_where_neither_cites_the_other(self):
        import datum_scan as ds
        import q19_claims as q19
        r = rel()
        fields = {k: {'independent_of': d.get('independent_of'), 'derived_from': d.get('derived_from')} for k, d in r.items()}
        rl = q19.Rel(type('M', (), {'fields': fields})())
        for a, b, want in (('OR27-1', 'NPS-CLR-CEMETERY', True), ('NPS-CLR-CEMETERY', 'NPS-DESIGN-GUIDE', True), ('OR27-1', 'HISTORY-ADAMS-1886', True),
                           ('OR27-1', 'NPS-CLR-1STDAY', False), ('OR27-1', 'NPS-CLR-LRT', False), ('NPS-CLR-ROT-V1', 'NPS-ROCK-CREEK', False), ('NPS-COMMON-PRIDE-3', 'NPS-CLI-PCB', False)):
            self.assertEqual(rl.independent(a, b), want, (a, b))
        self.assertFalse(rl.independent('OR27-1', 'OR27-1'))
        self.assertFalse(rl.independent('OR27-1', 'A-SOURCE-WITH-NO-RECORD'))          # not recorded is never independent

    def test_manifests_apply_a_relation_only_to_a_source_that_resolves_and_has_none(self):
        import datum_scan as ds
        env = type('E', (), {'bt': BT, 'gov': os.path.join(BT, 'GOVERNANCE'), 'root': ROOT})()
        rec = type('R', (), {'read_json': staticmethod(lambda p, why: json.load(open(p, encoding='utf-8')))})()
        man = ds.Manifests(env, rec, [])
        got = [k for k in rel() if man.resolves(k)]
        self.assertIn('NPS-CLR-CEMETERY', got)
        for k in got:
            f = man.fields[k]
            self.assertTrue(f.get('independent_of') is not None or f.get('derived_from') is not None, k)
        for k in rel():
            if not man.resolves(k):
                self.assertNotIn(k, man.fields)                                      # nothing is created for an unresolved id

    @unittest.skipUnless(os.path.isdir(os.path.join(ROOT, 'tmp', 'library', 'web', 'nps', 'NPS-CLR-1STDAY')), 'the held texts are not in this tree')
    def test_the_file_is_what_the_scan_of_the_held_texts_gives(self):
        r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'source_relations_scan.py'), '--check'], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == '__main__':
    unittest.main()
