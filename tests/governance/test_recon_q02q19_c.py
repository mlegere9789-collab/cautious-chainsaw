"""DEC-RECON-Q02Q19-3: what the three tools write (vegetation members that are not units, source keys of the conflict values, battery and cavalry source keys / lowered tiers) satisfies the gate's own checks,
no tier is raised, each key is read from a record that supports it, negative controls. No node, no network, no OR27 text.

    python3 -m pytest tests/governance/test_recon_q02q19_c.py
"""
import copy
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'vegetation'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'conflicts'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib'))
import datum_scan as ds  # noqa: E402
import pq_common as pq  # noqa: E402
import veg_procedural as VP  # noqa: E402
import recon_value_sources as RV  # noqa: E402
import recon_battery_sources as RB  # noqa: E402

BT = os.path.join(ROOT, 'docs', 'battle-theatre')
G = os.path.join(BT, 'GOVERNANCE')
RANK = {'documented': 0, 'inferred': 1, 'plausible-procedural': 2, 'open gap': 3}


def J(*parts):
    with open(os.path.join(BT, *parts), encoding='utf-8') as f:
        return json.load(f)


def run(tool, *args):
    return subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', *tool.split('/'))] + list(args), capture_output=True, text=True, cwd=ROOT)


class Ctx:
    register_open = set()


def open_ids():
    return {e['id'] for e in J('GOVERNANCE', 'register_index.json') if e.get('status') == 'open' and os.path.isfile(os.path.join(G, 'register', e['id'] + '.md'))}


class Vegetation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = J('app', 'data', 'vegetation.json')
        cls.ctx = Ctx()
        cls.ctx.register_open = open_ids()

    def test_tool_check_current(self):
        r = run('recon_veg_procedural.py', '--check')
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_every_member_passes_q02_2_and_q02_5(self):
        """the gate's own walker over every dict that has a tier"""
        bad = []
        for path, m in VP._walk(self.doc):
            if path and path[0] == 'claims':
                continue
            n = ds.normalize(m, 'data.vegetation', '$.' + '.'.join(map(str, path)))
            if n['tier'] is None:
                continue
            for r in ds.check_tier_source(n, self.ctx) + ds.check_procedural(n, self.ctx):
                bad.append((path, r))
        self.assertEqual([], bad[:5])

    def test_documented_members_took_keys_only_from_named_claims(self):
        claims = {c['id']: c for c in self.doc['claims']}
        n = 0
        for path, m in VP._walk(self.doc):
            if 'source_keys_from' not in m:
                continue
            n += 1
            named = VP._claim_ids(m, claims, '')
            if path[:2] == ('meta', 'named'):
                self.assertEqual(['TM-WARREN-1869'], m['source_keys'])
                self.assertIn('Warren sheet', m['via'])
            elif path[:2] == ('calendar', 'orchard_fruit'):
                parent = VP._at(self.doc, path[:-2])
                parent_ids = VP._claim_ids(parent, claims, '')
                self.assertTrue(set(m['source_keys']) <= {VP._base(claims[c]['src']) for c in parent_ids})
            else:
                self.assertTrue(named, path)
                self.assertEqual(sorted(m['source_keys']), sorted({VP._base(claims[c]['src']) for c in named}), path)
        self.assertGreaterEqual(n, 18)

    def test_no_tier_changed_and_texts_name_no_tool(self):
        raw = json.dumps(self.doc)
        for bad in ('build_vegetation', 'model.mjs', 'Claude', 'Anthropic'):
            self.assertNotIn(bad, json.dumps([m.get('procedural') for _p, m in VP._walk(self.doc) if isinstance(m.get('procedural'), dict) and m['procedural'].get('recorded_by') == VP.RECORDED_BY_3]), bad)
        self.assertIn('plausible-procedural', raw)

    def test_negative_controls(self):
        doc = copy.deepcopy(self.doc)
        g = doc['gaps'][0]
        del g['procedural']
        done, unsolved = VP.add_member_statements(doc)
        self.assertEqual([('gaps', 0)], [tuple(p) for p in done])
        self.assertEqual([], unsolved)
        for k in ('seed', 'generator', 'distribution', 'documented_context'):
            n = ds.normalize(dict(g, procedural={x: y for x, y in g['procedural'].items() if x != k}), 'c', 'm')
            self.assertTrue(ds.check_procedural(n, self.ctx), k)
        doc2 = copy.deepcopy(self.doc)
        sp = doc2['species']['red_cedar']
        del sp['procedural']
        sp['register'] = ['EG-NOT-AN-ENTRY']
        n = ds.normalize(sp, 'c', 'm')
        self.assertTrue(any('not an open entry' in r for r in ds.check_procedural(n, self.ctx)))
        doc3 = {'claims': [], 'gaps': [], 'species': {'x': {'tier': 'documented', 'why': 'no claim named'}}}
        done, unsolved = VP.add_member_statements(doc3)
        self.assertEqual([('species', 'x')], [tuple(p) for p in unsolved])          # a documented member that names no claim gets nothing invented


class ConflictValues(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.st = J('GOVERNANCE', 'conflicts_structured.json')['conflicts']

    def test_tool_check_current(self):
        r = run('conflicts/recon_value_sources.py', '--check')
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_labels_and_counts_untouched(self):
        """the validators compare each label to the PDF row; no value added or dropped"""
        for c in self.st:
            res = json.load(open(os.path.join(G, 'conflicts', 'resolutions', c['id'] + '.json'), encoding='utf-8'))
            self.assertEqual([v['label'] for v in c['values']], res['pdf_row']['values'], c['id'])
        self.assertEqual(47, len(self.st))
        self.assertEqual(120, sum(len(c['values']) for c in self.st))

    def test_every_key_is_a_support_source_of_a_position_that_reads_the_value(self):
        n = 0
        for c in self.st:
            res = json.load(open(os.path.join(G, 'conflicts', 'resolutions', c['id'] + '.json'), encoding='utf-8'))
            for v in c['values']:
                if RV.PRINTED_KEY.search(v['label']):
                    self.assertNotIn('sources', v)
                    continue
                mine = [p for p in res['positions'] if p.get('pdf_label') and RV.ws(p['pdf_label']) == RV.ws(v['label'])]
                self.assertTrue(mine, (c['id'], v['label']))
                allowed = {s['source'] for p in mine for s in p.get('support') or []}
                self.assertEqual(sorted(allowed), sorted(v['sources']), (c['id'], v['label']))
                if not v['sources']:
                    self.assertIn('no source found', v['sources_basis'])
                    self.assertTrue(sum(len(p.get('failed_lookups') or []) for p in mine), (c['id'], v['label']))
                n += 1
        self.assertEqual(107, n)

    def test_gate_reading_of_the_file(self):
        """Q02.7's own rule: the values without a key are exactly the 25 whose resolution holds no support"""
        bad = []
        for c in self.st:
            for v in c['values']:
                if not (re.search(r'\(([A-Za-z0-9][^()]*)\)\s*$', v['label']) or v.get('sources') or v.get('source')):
                    bad.append((c['id'], v['label']))
        self.assertEqual(25, len(bad))

    def test_negative_control_unsupported_value_gets_no_key(self):
        doc = copy.deepcopy({'conflicts': self.st})
        v = [v for c in doc['conflicts'] if c['id'] == 'C-004' for v in c['values'] if v['label'] == '22:30 Jul 1'][0]
        v['sources'] = ['INVENTED']
        RV.apply(doc)
        self.assertEqual([], v['sources'])


class BatteriesAndCavalry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ab = J('kit', 'artillery_batteries.json')
        cls.cu = J('kit', 'cavalry_units.json')
        cls.ks = J('kit', 'kit_specs.json')
        cls.vb = J('kit', 'verified_batteries.json')['batteries']
        cls.idx = {r['id'] for r in J('library', 'or27_index.json')['records']}

    def test_tool_check_current(self):
        r = run('recon_battery_sources.py', '--check')
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        r = run('recon_kit_sources_union.py', '--check')
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_no_documented_record_rests_on_weak_keys_alone(self):
        tables = (self.ab['sources'], self.ks['sources'])
        for kid, b in self.ab['batteries'].items():
            self.assertFalse(RB.weak_only(b, tables), kid)
        for f in self.cu['formations']:
            self.assertFalse(RB.weak_only(f, (self.cu['sources'], self.ks['sources'])), f['id'])
        for u in self.ab['units'].values():
            if isinstance(u.get('presence'), dict):
                self.assertFalse(RB.weak_only(u['presence'], tables))

    def test_every_added_key_is_an_or27_report_id_of_a_supporting_line(self):
        n = 0
        by_kit = {}
        for x in self.vb.values():
            for k in x['kit_ids']:
                by_kit.setdefault(k, []).append(x)
        for kid, b in self.ab['batteries'].items():
            ss = b.get('second_source')
            if not ss:
                continue
            n += 1
            tot = sum(g['count'] for g in b['guns'])
            self.assertEqual('stated', b['guns_status'])
            for k in ss['keys']:
                self.assertIn(k, self.idx)
                self.assertIn(k, b['source_keys'])
                self.assertIn(k, self.ks['sources'])
                self.assertTrue(any(g.get('tier') == 'documented' and g.get('total') == tot and not g.get('shared_with') and (g.get('cite') or {}).get('report_id') == k for x in by_kit[kid] for g in x['guns']), (kid, k))
            self.assertEqual('documented', b['tier'])
        self.assertEqual(14, n)

    def test_lowered_records_were_documented_never_raised(self):
        low = 0
        for rec in list(self.ab['batteries'].values()) + list(self.cu['formations']) + [u['presence'] for u in self.ab['units'].values() if isinstance(u.get('presence'), dict)]:
            if 'tier_printed_before' in rec:
                low += 1
                self.assertEqual('documented', rec['tier_printed_before'])
                self.assertEqual('inferred', rec['tier'])
                self.assertIs(True, rec['weak_source'])
                self.assertIn('Law cl. 4', rec['tier_reason'])
                self.assertNotIn('second_source', rec)
        self.assertEqual(70 + 3, low)
        for rec in self.ab['batteries'].values():
            self.assertLessEqual(RANK[rec['tier']], RANK.get(rec.get('tier_printed'), 9) + 1)

    def test_cavalry_keys_support_designation_commander_parent(self):
        n = 0
        vo = J('kit', 'verified_oob.json')['units']
        for f in self.cu['formations']:
            ss = f.get('second_source')
            if not ss:
                continue
            n += 1
            u = vo[ss['unit']]
            self.assertEqual('documented', u['presence']['tier'])
            self.assertIn(u['commanders'][0]['name'].split()[-1].lower(), f['name'].lower())
            self.assertIn('note', ss['not_covered'])
        self.assertEqual(11, n)

    def test_checks_of_the_gate_for_both_classes(self):
        class C(Ctx):
            pass
        env = pq.Env(ROOT, '/tmp/q02-recon-c-test')

        class R:
            def read_json(self, p, l):
                return json.load(open(p, encoding='utf-8'))

            def note(self, *a):
                pass

            def add_input(self, *a, **k):
                pass
        man = ds.Manifests(env, R(), [{'key': k, 'kind': 'secondary', 'weak': True} for k in ('SS-ArtReserve', 'SS-ConfArt-96', 'Wiki-OOB-Union', 'Wiki-OOB-Confed', 'SS-2ndDivCav', 'Wiki-Farnsworth')])
        ctx = C()
        ctx.manifests = man
        for src in (list(self.ab['batteries'].values()), list(self.cu['formations'])):
            for rec in src:
                m = ds.normalize(rec, 'c', rec['id'])
                self.assertEqual([], ds.check_quarantine(m, ctx), rec['id'])

    def test_negative_control_unequal_count_is_lowered(self):
        ab = copy.deepcopy(self.ab)
        kid = 'US.ART.1st_US_H'
        ab['batteries'][kid]['guns'][0]['count'] += 1
        ab['batteries'][kid].pop('second_source', None)
        ab['batteries'][kid]['source_keys'] = ['SS-ArtReserve']
        ab['batteries'][kid]['tier'] = 'documented'
        orig = RB.load
        try:
            def fake(p, _o=orig):
                return ab if p.endswith('artillery_batteries.json') else _o(p)
            RB.load = fake
            _p, out, taken, lowered = RB.run()
        finally:
            RB.load = orig
        self.assertNotIn(kid, taken)
        self.assertIn(kid, lowered)
        self.assertEqual('inferred', out['batteries'][kid]['tier'])
        self.assertEqual('documented', out['batteries'][kid]['tier_printed_before'])


if __name__ == '__main__':
    unittest.main()
