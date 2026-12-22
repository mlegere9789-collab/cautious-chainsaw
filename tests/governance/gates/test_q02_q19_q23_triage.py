"""Tests of the Q02/Q19/Q23 triage generators and of the data defects they led to fix (red first).

    python3 tests/governance/gates/test_q02_q19_q23_triage.py       (python unittest; the data tests read the repository, the triage tests write to a scratch file)
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib'))


def j(*p):
    with open(os.path.join(*p), encoding='utf-8') as f:
        return json.load(f)


class Triage(unittest.TestCase):
    def test_every_non_passing_item_has_a_classified_cause(self):
        import q2x_triage_lib as L
        for g in ('q02', 'q19', 'q23'):
            m = __import__(g + '_triage')
            res = L.load(os.path.join(L.RES, g.upper() + '.json'))
            for it in res['items']:
                if it['result'] in L.BAD:
                    cs = L.item_causes(m.RULES, it)
                    self.assertTrue(cs, it['id'])
                    self.assertNotIn('unclassified', cs, (it['id'], [f for f, _ in L.fragments(it)][:3]))
                    for c in cs:
                        self.assertIn(c, m.CAUSES, (it['id'], c))
                        self.assertIn(L.kind_of(m.CAUSES, c, it['id']), L.KINDS)

    def test_scripts_write_a_deterministic_file_and_check_passes(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, 'T.md')
            for g in ('q02', 'q19', 'q23'):
                r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', g + '_triage.py'), '--out', out], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            a = open(out, encoding='utf-8').read()
            for g in ('q02', 'q19', 'q23'):
                r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', g + '_triage.py'), '--out', out, '--check'], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(a, open(out, encoding='utf-8').read())
            for g in ('Q02', 'Q19', 'Q23'):
                self.assertIn('<!-- BEGIN %s -->' % g, a)


class DaypositionsData(unittest.TestCase):
    def test_render_flag_follows_the_tier(self):
        # validate_provenance.py: render_flag must equal 0/1/2 for documented/inferred/plausible-procedural; Q23.2 reads the same rule
        flag = {'documented': 0, 'inferred': 1, 'plausible-procedural': 2}
        bad = [k for k, c in j(BT, 'app', 'data', 'daypositions.json')['claims'].items() if c['tier'] in flag and c['render_flag'] != flag[c['tier']]]
        self.assertEqual(bad, [])

    def test_the_troop_map_sheet_id_is_read_as_the_source_of_a_day_position(self):
        import datum_scan as ds
        reg = j(ROOT, 'tools', 'bt', 'gates', 'datum_classes.json')
        c = next(x for x in reg['classes'] if x['id'] == 'data.daypositions')
        fields = c['source'].get('fields')
        claims = j(BT, 'app', 'data', 'daypositions.json')['claims']
        for k, d in list(claims.items())[:50]:
            m = ds.normalize(d, 'data.daypositions', k, fields, None)
            self.assertEqual(m['sources'], [d['report']], k)


class SourceAliases(unittest.TestCase):
    ALIASES = os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib', 'source_aliases.json')

    def test_every_alias_is_identified_by_the_data_and_the_ledger(self):
        al = j(self.ALIASES)['aliases']
        self.assertTrue(al)
        ledger = {r['source_id']: r for r in j(BT, 'GOVERNANCE', 'library', 'acquired.json')['items'] if 'source_id' in r}
        claims = j(BT, 'app', 'data', 'daypositions.json')['claims'].values()
        for a, d in al.items():
            self.assertIn(d['target'], ledger, a)
            self.assertIn(d['scan'], ledger[d['target']]['title'], a)                       # the ledger entry names the same scan file
            self.assertTrue(any(c['report'] == a and c['scan'].startswith(d['scan']) for c in claims), a)   # the data names it as well

    def test_a_data_alias_resolves_in_the_manifests(self):
        import datum_scan as ds
        import pq_common as pq
        env = type('E', (), {'bt': BT, 'gov': os.path.join(BT, 'GOVERNANCE'), 'root': ROOT})()
        rec = type('R', (), {'read_json': staticmethod(lambda p, why: j(p)) })()
        man = ds.Manifests(env, rec, [])
        for a in j(self.ALIASES)['aliases']:
            self.assertTrue(man.resolves(a), a)


if __name__ == '__main__':
    unittest.main()
