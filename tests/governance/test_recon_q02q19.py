"""DEC-RECON-Q02Q19-1: the procedural blocks and reasoning written by tools/bt/recon_q02q19.py satisfy the gate's own checks (tools/bt/gates/lib/datum_scan.py), with negative controls.

    python3 -m unittest tests/governance/test_recon_q02q19.py    (no node, no network)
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
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib'))
import recon_q02q19 as R  # noqa: E402
import datum_scan as ds  # noqa: E402

BT = R.BT


def J(rel):
    with open(os.path.join(BT, *rel.split('/')), encoding='utf-8') as f:
        return json.load(f)


def member(d):
    """The datum as the gate reads it; the app's tierName reads a statement that begins with a tier name as that tier."""
    m = ds.normalize(d, 'test', 'm')
    raw = (m['tier_raw'] or '').lower()
    for t in ('plausible-procedural', 'inferred', 'documented'):
        if raw.startswith(t) or (t == 'plausible-procedural' and t in raw):  # "documented (the burning), plausible-procedural (where and how long)" is read as the weaker tier
            m['tier'] = t
            break
    return m


def open_ids():
    return {e['id'] for e in J('GOVERNANCE/register_index.json') if e.get('status') == 'open' and os.path.isfile(os.path.join(R.REG, e['id'] + '.md'))}


class Ctx:
    register_open = set()


def procedural_problems(d):
    ctx = Ctx()
    ctx.register_open = open_ids()
    m = member(d)
    return ds.check_procedural(m, ctx) + ds.check_tier_source(m, ctx)


def members():
    """(name, dict) of every plausible-procedural member the tool writes."""
    out = [('skeleton', J('app/data/figures3d/skeleton.json')['conventions'])]
    h = J('app/data/fx3d/fires.json')['host_placed']
    out += [('fires.' + k, h[k]) for k in ('campfire', 'horse_carcass')]
    out += [('gap.' + g['id'], g) for g in J('app/data/fx3d/GAPS.json')['gaps'] if g['tier'] == 'plausible-procedural']
    out += [('sibling.' + a['id'], a) for a in J('app/data/sibling-approach.json')['approach'] if a['tier'] == 'plausible-procedural']
    for hs in J('structures/hospitals.json')['hospitals']:
        for w in ('closing_window', 'setup_window'):
            r = (hs.get(w) or {}).get('reconstruction')
            if isinstance(r, dict) and r.get('tier') == 'plausible-procedural':
                out.append(('hospital.%s.%s' % (hs.get('id'), w), r))
    ws = J('structures/works_stages.json')
    out += [('works.item%d' % i['n'], i) for i in ws['assumptions']['items'] if i['tier'] == 'plausible-procedural']
    out.append(('works.stage_share', ws['stage_share_procedure']))
    out.append(('train.plausible_fill', J('app/data/artillery-train.json')['gun_policies']['plausible_fill']))
    out.append(('terrain', J('render/prototype/data/terrain.json')))
    return out


class Recon(unittest.TestCase):
    def test_files_are_what_the_tool_writes(self):
        self.assertEqual(R.main(['--check']), 0)

    def test_every_block_passes_the_gate_checks(self):
        ms = members()
        self.assertGreaterEqual(len(ms), 30)
        for name, d in ms:
            self.assertEqual(procedural_problems(d), [], name)

    def test_tier_is_never_raised(self):
        for name, d in members():
            self.assertNotIn(member(d)['tier'], ('documented',), name)
            self.assertEqual(member(d)['tier'], 'plausible-procedural', name)

    def test_negative_controls(self):
        name, d = members()[0]
        for key in R.__dict__.get('PROC', ()) or ds.PROC_KEYS:
            x = copy.deepcopy(d)
            del x['procedural'][key]
            self.assertTrue([p for p in procedural_problems(x) if 'procedural block lacks' in p], key)
        x = copy.deepcopy(d)
        del x['procedural']
        self.assertTrue(any('no procedural block' in p for p in procedural_problems(x)))
        x = copy.deepcopy(d)
        x['procedural']['seed'] = 'none'
        self.assertTrue(any('lacks seed' in p for p in procedural_problems(x)))
        x = copy.deepcopy(d)
        x['register'] = ['EG-DOES-NOT-EXIST']
        self.assertTrue(any('not an open entry' in p for p in procedural_problems(x)))
        x = copy.deepcopy(d)
        x['register'] = []
        self.assertTrue(any('no register id' in p for p in procedural_problems(x)))

    def test_reasoning_members_have_it_and_no_claim_is_invented(self):
        ws = J('structures/works_stages.json')['works']
        for k in ('E-02', 'E-12', 'E-14'):
            b = ws[k]['begin']
            self.assertEqual(b['tier'], 'inferred')
            self.assertFalse(ds.pq.is_placeholder(member(b)['reasoning']), k)
            self.assertEqual(member(b)['claim_ids'], [], k)  # no premise claim is cited: Q02.4 stays open, by design
        x = copy.deepcopy(ws['E-02']['begin'])
        del x['reasoning']
        self.assertTrue(ds.check_tier_source(member(x), Ctx()))

    def test_register_entries_are_open_and_marked_reconstructed(self):
        for eid in (R.R1, R.R2):
            body = open(os.path.join(R.REG, eid + '.md'), encoding='utf-8').read()
            self.assertIn('| Status | open |', body)
            self.assertIn('plausible-procedural', body)
            self.assertNotIn('DECIDED', body)
            self.assertIn(eid, open_ids())

    def test_shipped_text_names_no_ai_or_build_tool(self):
        bad = re.compile(r'\b(claude|anthropic|chatgpt|openai)\b|\bAI[- ]generated\b', re.I)
        for name, d in members():
            self.assertIsNone(bad.search(json.dumps(d.get('procedural', {}))), name)


if __name__ == '__main__':
    unittest.main()
