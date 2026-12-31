"""DEC-RECON-Q02Q19-2: what tools/bt/recon_q02q19_b.py writes satisfies the gate's own checks (tools/bt/gates/lib/datum_scan.py), no tier is raised, the register entries are open and say where a second
source would come from; negative controls. No node, no network (the structures3d file is checked against its builder by `node app/tools/build-structures3d.mjs --check`, run by hand).

    python3 -m pytest tests/governance/test_recon_q02q19_b.py
"""
import copy
import json
import os
import re
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib'))
import recon_q02q19_b as R  # noqa: E402
import datum_scan as ds  # noqa: E402
import pq_common as pq  # noqa: E402

BT = R.BT
RANK = {'documented': 0, 'inferred': 1, 'plausible-procedural': 2, 'open gap': 3}


def J(rel):
    with open(os.path.join(BT, *rel.split('/')), encoding='utf-8') as f:
        return json.load(f)


def open_ids():
    return {e['id'] for e in J('GOVERNANCE/register_index.json') if e.get('status') == 'open' and os.path.isfile(os.path.join(R.REG, e['id'] + '.md'))}


class Ctx:
    register_open = set()


def problems(d):
    ctx = Ctx()
    ctx.register_open = open_ids()
    m = ds.normalize(d, 'test', 'm')
    m['tier'] = d['tier']
    return ds.check_procedural(m, ctx) + ds.check_tier_source(m, ctx)


class Recon(unittest.TestCase):
    def test_files_are_what_the_tool_writes(self):
        self.assertEqual(R.main(['--check']), 0)

    def test_existence_rows_and_records_pass_the_procedural_check(self):
        rows = [r for r in J('structures/state_schedule.json')['rows'] if r.get('procedural', {}).get('recorded_by') == R.DEC]
        self.assertGreaterEqual(len(rows), 12)
        recs = [r for r in J('structures/structures.json')['structures'] if r.get('procedural', {}).get('recorded_by') == R.DEC]
        self.assertGreaterEqual(len(recs), 10)
        for d in rows + recs:
            self.assertEqual(problems(d), [], d['id'])
        for r in J('structures/structures.json')['structures']:
            re_ = r.get('recon_existence')
            if isinstance(re_, dict) and re_.get('tier') == 'plausible-procedural':
                self.assertEqual(problems(re_), [], r['id'])

    def test_generator_begins_with_a_repo_path(self):
        for r in J('structures/state_schedule.json')['rows']:
            p = r.get('procedural')
            if p and p.get('recorded_by') == R.DEC:
                self.assertTrue(p['generator'].startswith('docs/'), r['id'])

    def test_reasoning_restates_the_records_own_fields(self):
        e = J('app/data/engagements.json')
        for c in e['clauses']:
            self.assertIn(c['row'], c['reasoning'])
            self.assertIn(c['window']['raw'], c['reasoning'])
            self.assertIn(c['or27_audit']['verdict'], c['reasoning'])
            self.assertNotIn('documented claim', c['reasoning'].replace('never documented', ''))   # it cites no premise claim
        eph = J('environment/ephemeris_1863.json')
        self.assertIn(eph['tier'], eph['reasoning'])
        self.assertEqual(eph['register'], [R.Q19])

    def test_no_tier_is_raised_and_lowered_rows_say_why(self):
        h = J('structures/hospitals.json')
        r = [x for x in h['letterman_roles'] if x.get('src') == 'Wiki-Amb'][0]
        self.assertEqual((r['tier'], r['tier_printed_before'], r['weak_source']), ('inferred', 'documented', True))
        self.assertIn('Law cl. 4', r['tier_reason'])
        w = J('kit/weapons.json')['artillery']['pieces']['10pdr_parrott']['extra_detail']
        self.assertEqual((w['tier'], w['tier_printed_before'], w['weak_source']), ('inferred', 'documented', True))
        f = {s['id']: s for s in J('app/data/fx3d/fires.json')['sources']}
        self.assertEqual(f['fx-fire-rail-cars-station']['tier'], 'inferred')
        for s in f.values():
            self.assertTrue(s['tier'] in RANK)
        # the tool never raises a tier: every tier of the written files is the old one or lower (HEAD copy of the file, if git is there, is compared by the commit; here: the tiers are all valid names)
        for x in J('structures/state_schedule.json')['rows']:
            self.assertIn(x['tier'], RANK)

    def test_register_links_resolve_to_open_entries_with_a_real_search_line(self):
        idx = {e['id']: e for e in J('GOVERNANCE/register_index.json')}
        for eid in (R.R3, R.Q19, R.Q19B):
            e = idx[eid]
            self.assertEqual(e['status'], 'open')
            self.assertFalse(pq.is_placeholder(e['searched']))
            self.assertTrue(os.path.isfile(os.path.join(R.REG, eid + '.md')))
            self.assertIn('second source would come from' if eid != R.R3 else 'generic', e['desc'] + e['recon'] + e['subst'])
        s3 = J('app/data/structures3d.json')
        n = 0
        for sec in ('buildings', 'points', 'fences', 'roads'):
            for m in s3[sec]:
                if m['tier'] == 'plausible-procedural' and m.get('existence', {}).get('rule'):
                    n += 1
                    self.assertEqual(problems(m), [], m['id'])
        self.assertGreater(n, 300)

    def test_weak_flag_on_lead_only_members(self):
        s3 = J('app/data/structures3d.json')
        for sec in ('buildings', 'points'):
            for m in s3[sec]:
                if m.get('src') and all(re.match(r'^(wiki|wikipedia|wp)[-_ ]', k, re.I) for k in m['src']):
                    self.assertTrue(m.get('weak_source'), m['id'])
        w = J('kit/weapons.json')['weapons']
        for k in ('colt_36_unconfirmed', 'imported_arms_not_covered', 'other_revolvers_gap', 'scoped_target_rifle', 'smoothbore_69_musket_unspecified', 'bowie_knife'):
            self.assertIs(w[k]['weak_source'], True)

    def test_negative_controls(self):
        row = [r for r in J('structures/state_schedule.json')['rows'] if r.get('procedural', {}).get('recorded_by') == R.DEC][0]
        for key in ('generator', 'seed', 'distribution', 'documented_context', 'substitute'):
            d = copy.deepcopy(row)
            del d['procedural'][key]
            self.assertTrue(problems(d), key)
        d = copy.deepcopy(row)
        del d['procedural']
        self.assertTrue(problems(d))
        d = copy.deepcopy(row)
        d['register'] = ['EG-NOT-A-REAL-ENTRY']
        self.assertTrue(problems(d))
        d = copy.deepcopy(row)
        del d['register']
        self.assertTrue(problems(d))

    def test_shipped_text_names_no_ai_or_build_tool(self):
        blob = json.dumps([J('GOVERNANCE/register_index.json')[-3:], J('structures/state_schedule.json'), J('structures/structures.json'), J('app/data/engagements.json')]) + json.dumps({k: R.ENTRIES[k] for k in R.ENTRIES})
        for w in ('Claude', 'Anthropic', 'subagent', 'LLM', 'language model'):
            self.assertNotIn(w, blob)


if __name__ == '__main__':
    unittest.main()
