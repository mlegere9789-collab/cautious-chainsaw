"""DEC-RECON-Q02Q19-4: what tools/bt/recon_q02q19_d.py, the conflict-defaults builder and oob_adopt.py now write (procedural blocks of the command phrases, the recordings and the conflict options;
source ids of the documented charges and of the documented strengths; one weak flag) satisfies the gate's own checks, no tier is changed, the statements come from the records' own fields.
No node (except the builder's --check), no network.

    python3 -m pytest tests/governance/test_recon_q02q19_d.py
"""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib'))
import datum_scan as ds  # noqa: E402
import oob_adopt as OA  # noqa: E402

BT = os.path.join(ROOT, 'docs', 'battle-theatre')
G = os.path.join(BT, 'GOVERNANCE')


def J(*parts):
    with open(os.path.join(BT, *parts), encoding='utf-8') as f:
        return json.load(f)


class Ctx:
    register_open = set()


def open_ids():
    return {e['id'] for e in J('GOVERNANCE', 'register_index.json') if e.get('status') == 'open' and os.path.isfile(os.path.join(G, 'register', e['id'] + '.md'))}


def members(doc, cid, fname, **kw):
    return ds.walk_members(doc, cid, fname, {}, **kw)


class Tool(unittest.TestCase):
    def test_files_equal_what_the_tool_writes(self):
        r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'bt', 'recon_q02q19_d.py'), '--check'], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_conflict_defaults_are_current(self):
        r = subprocess.run(['node', os.path.join(ROOT, 'tools', 'bt', 'build_conflict_defaults.mjs'), '--check'], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_oob_adoption_is_current(self):
        self.assertEqual(OA.check(), [])


class Blocks(unittest.TestCase):
    def setUp(self):
        self.ctx = Ctx()
        self.ctx.register_open = open_ids()

    def _judge(self, m):
        self.assertEqual(ds.check_procedural(m, self.ctx), [], m['id'])

    def test_command_phrases(self):
        d = J('app', 'data', 'audio3d', 'commands.json')
        self.assertEqual(len(d['phrases']), 8)
        for ph in d['phrases']:
            p = ph['procedural']
            self.assertTrue(p['generator'].startswith('docs/battle-theatre/'))
            for w in ph['words']:
                self.assertIn(w, p['documented_context'])            # the statement names the words of the record
            self.assertEqual(ph['register'], 'EG-RECON-Q02Q19-4')
            m = ds.normalize(dict(ph, tier=d['tier_voice']), 'data.audio_commands', 'x', {'sources': ['items']}, {})
            self._judge(m)

    def test_recordings(self):
        d = J('app', 'data', 'audio3d', 'sources.json')
        n = 0
        for s in d['sources']:
            if s.get('tier') != 'plausible-procedural':
                self.assertNotIn('procedural', s)
                continue
            n += 1
            self.assertIn(s['sha256'], s['procedural']['seed'])
            self.assertIn(s['howRecorded'], s['procedural']['documented_context'])
            self.assertIn(s['register'], ('EG-AUD-G01', 'EG-AUD-G03', 'EG-AUD-G04', 'EG-0002'))
            self._judge(ds.normalize(s, 'data.audio_sources', 'x', {'sources': ['sourceUrl']}, {}))
        self.assertEqual(n, 13)

    def test_charges(self):
        d = J('app', 'data', 'fx3d', 'weapons.json')
        nd = npp = 0
        for m in members(d, 'data.fx_weapons', 'weapons.json'):
            if m['tier'] == 'documented':
                nd += 1
                self.assertTrue(m['sources'], m['id'])
                self.assertEqual(ds.check_tier_source(m, self.ctx), [])
            elif m['tier'] == 'plausible-procedural':
                npp += 1
                self._judge(m)
                self.assertEqual(ds.check_tier_source(m, self.ctx), [])
        self.assertEqual((nd, npp), (12, 39))

    def test_a_documented_charge_names_the_work_its_own_basis_names(self):
        d = J('app', 'data', 'fx3d', 'weapons.json')
        for w in d['weapons'].values():
            for c in [w['charge']] + list((w.get('charge_by_proj') or {}).values()):
                if c['tier'] == 'documented':
                    for k in c['sources']:
                        self.assertIn({'GIBBON-1860': 'Gibbon 1860', 'FIELDART-1863': 'Instruction for Field Artillery'}[k], c['basis'])

    def test_conflict_options(self):
        d = J('app', 'data', 'conflict-defaults.json')
        n = 0
        for cid, c in d['conflicts'].items():
            opts = list(c.get('scenarios', [])) + list(c.get('positions', [])) + ([c['previous_default']] if c.get('previous_default') else []) + [c]
            for o in opts:
                if o.get('tier') == 'plausible-procedural':
                    n += 1
                    self.assertEqual(o['register_ids'], ['EG-RECON-Q02Q19-5'])
                    self.assertNotIn('register', o)                    # test_register_links16: `register` only on an open-gap option
                    if o.get('reason_not_chosen'):
                        self.assertIn(o['reason_not_chosen'], o['procedural']['documented_context'])
                    self._judge(ds.normalize(o, 'data.conflict_defaults', 'x', None, {}))
                else:
                    self.assertNotIn('procedural', o)
        self.assertEqual(n, 49)

    def test_no_tier_changed(self):
        """each option of the committed file has the tier, label and source of the option of the decision file it is built from (the builder changed nothing but the block and the register ids)."""
        d = J('app', 'data', 'conflict-defaults.json')
        src = J('GOVERNANCE', 'decisions', 'conflict_defaults.json')['conflicts']
        n = 0
        for cid, c in d['conflicts'].items():
            by = {s['id']: s for s in src[cid]['scenarios']}
            for o in c['scenarios']:
                n += 1
                self.assertEqual(o.get('tier'), by[o['id']].get('tier'), (cid, o['id']))
                self.assertEqual(o['label'], by[o['id']]['label'], (cid, o['id']))
            self.assertEqual(c['tier'], src[cid]['tier'], cid)
            self.assertEqual(c['default_scenario_id'], src[cid]['default_scenario_id'], cid)
        self.assertGreater(n, 200)


class Strengths(unittest.TestCase):
    def test_every_documented_strength_names_a_source(self):
        doc = J('history', 'units.json')
        src = OA.load_source_records()
        n = 0
        for u in doc['units']:
            sv = u.get('strength_verified') or {}
            if sv.get('status') == 'adopted' and sv.get('tier') == 'documented':
                n += 1
                self.assertTrue(sv['sources'], u['id'])
        self.assertEqual(n, 98)                              # the 98 documented members of layer.unit.strength (gate Q02.2), each with a source id; was 97: DEC-SOURCES-5 enters the Adjutant General's effective strength of Battery E (Knap's) Pennsylvania, 139, documented (us-art-corps:0372, Pennsylvania at Gettysburg II p. 1062)
        for k in ('us-5c:0215', 'cs-pickett:0001'):
            self.assertIn(k, src)

    def test_a_lead_class_volume_is_never_named(self):
        doc = J('history', 'units.json')
        own = OA.load_source_records()
        for u in doc['units']:
            for s in (u.get('strength_verified') or {}).get('sources') or []:
                if s in own:
                    self.assertNotIn(own[s].get('class'), OA.LEAD_CLASSES_OWN, u['id'])

    def test_registry_lists_what_the_records_name(self):
        doc = J('history', 'units.json')
        reg = doc['meta']['oob_adoption']['sources']
        for u in doc['units']:
            for s in (u.get('strength_verified') or {}).get('sources') or []:
                self.assertIn(s, reg, u['id'])


class Flag(unittest.TestCase):
    def test_the_lead_only_scene_record_is_flagged_weak(self):
        d = J('kit', 'kit_specs.json')
        r = d['scene_evidence_records'][0]
        self.assertEqual(r['source_keys'], ['Wiki-HomeRebel', 'Prologue'])
        self.assertTrue(r['weak_source'])
        self.assertEqual(r['tier'], 'open_gap')                    # no tier is raised or lowered


class Copy(unittest.TestCase):
    def test_shipped_text_names_no_ai_or_build_tool(self):
        import re
        bad = re.compile(r'\b(claude|anthropic|chatgpt|openai|subagent|language model|AI-generated)\b', re.I)
        for rel in (('app', 'data', 'audio3d', 'commands.json'), ('app', 'data', 'audio3d', 'sources.json'), ('app', 'data', 'fx3d', 'weapons.json'), ('app', 'data', 'conflict-defaults.json'), ('kit', 'kit_specs.json')):
            with open(os.path.join(BT, *rel), encoding='utf-8') as f:
                self.assertIsNone(bad.search(f.read()), rel)


if __name__ == '__main__':
    unittest.main()
