"""Red-first tests of the Q23 triage fixes (GOVERNANCE/Q23-TRIAGE.md): each class (a) defect that the triage fixed in data or in a generator is pinned here, and each test fails on the
tree before the fix (run it with Q23_ROOT=<an export of the commit before the fix>) and passes after it.

    python3 -I tests/governance/test_q23_triage_fixes.py          (no network, a few seconds)
    Q23_ROOT=<dir> python3 -I tests/governance/test_q23_triage_fixes.py   (the same checks over another tree with the same layout)

The tests read the files that the product loads and the gate reads; none of them writes anything.
"""
import glob
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.environ.get('Q23_ROOT') or os.path.join(HERE, '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
FLAG_OF = {'documented': 0, 'inferred': 1, 'plausible-procedural': 2}
TIERS = ('documented', 'inferred', 'plausible-procedural', 'open gap', 'open_gap')


def jload(*parts):
    with open(os.path.join(BT, *parts), encoding='utf-8') as f:
        return json.load(f)


def read(*parts, base=None):
    with open(os.path.join(base or ROOT, *parts), encoding='utf-8', newline='') as f:
        return f.read()


class RenderFlagMatchesTier(unittest.TestCase):
    """Q23.2 ledger.positions (139 rows) and ledger.troopmaps (39 rows): `tier: inferred` with `render_flag: 0`."""

    FILES = ['positions_E.jsonl', 'troopmap_jul1_b1876.jsonl', 'troopmap_jul1_hour_loc99447494.jsonl', 'troopmap_jul2_b1876.jsonl', 'troopmap_jul3_b1876.jsonl']

    def test_every_ledger_row_with_a_flag_carries_the_flag_of_its_tier(self):
        bad = []
        files = sorted(glob.glob(os.path.join(BT, 'history', 'positions', 'positions_*.jsonl')) + glob.glob(os.path.join(BT, 'history', 'positions', 'troopmap_*.jsonl')))
        self.assertGreaterEqual(len(files), 9)
        for fn in files:
            with open(fn, encoding='utf-8') as f:
                for line in f:
                    if not line.strip():
                        continue
                    d = json.loads(line)
                    t, rf = d.get('tier'), d.get('render_flag')
                    if t in FLAG_OF and rf is not None and rf != FLAG_OF[t]:
                        bad.append('%s:%s tier %s flag %s' % (os.path.basename(fn), d.get('claim_id'), t, rf))
        self.assertEqual(bad, [], '%d row(s): %s' % (len(bad), bad[:5]))

    def test_generators_derive_the_flag_from_the_tier(self):
        # the rows are written by these builders: a literal render_flag=0 next to a tier that can be inferred would write the defect again
        lib = read('tools', 'bt', 'positions_E_lib.py')
        self.assertNotRegex(lib, r'render_flag=0\b', 'positions_E_lib.add defaults the flag to 0 for every tier')
        self.assertIn("{'documented': 0, 'inferred': 1, 'plausible-procedural': 2}[tier]", lib)
        for fn in ('build_claims.py', 'build_claims_c.py', 'build_claims_j1a.py', 'build_claims_j1h.py'):
            src = read('tools', 'bt', 'troopmaps', fn)
            for m in re.finditer(r"tier=('inferred'|'documented' if [^,]+ else 'inferred'), render_flag=([^,]+),", src):
                self.assertNotEqual(m.group(2).strip(), '0', '%s writes render_flag 0 on a row that can be inferred' % fn)

    def test_the_ledger_hash_tables_follow_the_ledger(self):
        # claim-dispositions.json and placement-claims.json hold the sha256 of positions_E.jsonl: a patched ledger with the old hash would fail the app's own tests
        import hashlib
        h = hashlib.sha256(open(os.path.join(BT, 'history', 'positions', 'positions_E.jsonl'), 'rb').read()).hexdigest()
        self.assertEqual(jload('app', 'data', 'claim-dispositions.json')['ledgers']['E']['sha256'], h)


class StructuresCarryATier(unittest.TestCase):
    """Q23.2 structures.structures: 23 members with `tier: null`."""

    def setUp(self):
        self.rows = jload('structures', 'structures.json')['structures']

    def test_every_record_has_a_tier_the_product_reads(self):
        bad = [r['id'] for r in self.rows if r.get('tier') not in TIERS]
        self.assertEqual(bad, [], bad)

    def test_a_road_carries_the_tier_its_own_note_states(self):
        roads = [r for r in self.rows if r['id'].startswith('RD-') and 'plausible-procedural' in (r.get('tier_note') or '')]
        self.assertGreaterEqual(len(roads), 7)
        for r in roads:
            self.assertEqual(r['tier'], 'plausible-procedural', r['id'])

    def test_a_stub_that_cites_no_source_is_never_documented(self):
        stubs = [r for r in self.rows if r.get('section') in ('B.8.7', 'B.12.3')]
        self.assertGreaterEqual(len(stubs), 16)
        for r in stubs:
            if not r.get('source_keys'):
                self.assertNotEqual(r['tier'], 'documented', r['id'])
                self.assertTrue(r.get('reasoning'), r['id'] + ': an inferred record states its reasoning')


class DataClassesCarryATier(unittest.TestCase):
    def test_casualty_sources_state_a_tier_for_each_army(self):
        d = jload('app', 'data', 'casualty-sources.json')
        for army, v in d['armies'].items():
            self.assertEqual(v.get('tier'), 'inferred', army)

    def test_witness_trees_carry_a_tier(self):
        for t in jload('app', 'data', 'vegetation.json')['witness_trees']:
            self.assertIn(t.get('tier'), ('documented', 'inferred', 'plausible-procedural'), t['id'])
        gen = read('tools', 'bt', 'vegetation', 'build_vegetation.py')
        self.assertEqual(len(re.findall(r"'pos_tier': 'inferred', 'tier': 'inferred', 'claims': \['VC-NPSX", gen)), 2, 'the builder must write the tier of WT-01 and WT-02')

    def test_a_weak_printed_row_reads_as_inferred_and_weak(self):
        d = jload('kit', 'kit_specs.json')
        for uid in ('US.MN_CO_L', 'CS.3GASSBN', 'CS.1SCRIFLES', 'CS.SCSSBN', 'CS.SS_GENERIC'):
            p = d['units'][uid]['printed']
            self.assertEqual((p['tier'], p['tier_printed'], p['weak_source']), ('inferred', 'weak', True), uid)

    def test_rank_rule_tables_carry_a_tier(self):
        rr = jload('kit', 'kit_specs.json')['rank_rules']
        self.assertEqual(rr['confederate']['nco_trouser_stripe']['tier'], 'inferred')
        self.assertEqual(rr['confederate']['nco_trouser_stripe']['owner_decision'], 'PENDING OWNER', 'the conflict stays carried, no default is chosen')
        self.assertEqual(rr['union']['sword']['tier'], 'plausible-procedural')

    def test_the_spencer_entry_of_the_6th_michigan_has_its_own_tier_like_its_siblings(self):
        allowed = jload('kit', 'cavalry_units.json')['units']['US.CAV.6MICH']['fields']['weapon']['allowed']
        self.assertTrue(all('tier' in a for a in allowed), [a['item'] for a in allowed if 'tier' not in a])

    def test_artillery_records_of_the_weapons_table_carry_a_tier(self):
        art = jload('kit', 'weapons.json')['artillery']
        for k in ('crew', 'known_battery_armament'):
            self.assertIn(art[k].get('tier'), ('inferred', 'plausible-procedural'), k)


class GapLinks(unittest.TestCase):
    """Q23.8: an open gap links to the register entry whose subject it is (never to one that merely sits nearby)."""

    def test_the_horse_gap_row_links_to_the_entry_on_horse_colours_and_harness(self):
        idx = {e['id']: e for e in jload('GOVERNANCE', 'register_index.json')}
        row = next(h for h in jload('kit', 'cavalry_units.json')['horses'] if h.get('tier') == 'gap')
        self.assertEqual(row['register'], ['EG-FIG-0007'])
        e = idx['EG-FIG-0007']
        self.assertEqual(e['status'], 'open')
        self.assertRegex(e['title'] + e['desc'], r'(?i)coat colour')
        self.assertTrue(os.path.isfile(os.path.join(BT, 'GOVERNANCE', 'register', 'EG-FIG-0007.md')))


class RegisterMarking(unittest.TestCase):
    """Q23.7, EG-0006 (Q23 review): the first triage wrote `No product content ... no total of 691 is shown anywhere in the product`. The product prints `th.timeline.length` (691 rows) in the Events search box, the
    Events counter and the About panel, so the statement was false and the entry's marking is again the placeholder `n/a` (Q23.7 FAIL for EG-0006) until the product marks the count or the owner decides."""

    def marking(self):
        return re.search(r'^\| Product marking \| (.*?) \|$', read('docs', 'battle-theatre', 'GOVERNANCE', 'register', 'EG-0006.md'), re.M).group(1).strip()

    def test_file_and_index_say_the_same(self):
        e = next(x for x in jload('GOVERNANCE', 'register_index.json') if x['id'] == 'EG-0006')
        self.assertEqual(e['marking'], self.marking())

    def test_a_marking_that_says_no_total_is_shown_is_only_allowed_while_the_product_prints_no_row_count(self):
        shown = []
        for fn in glob.glob(os.path.join(BT, 'app', 'src', '**', '*.mjs'), recursive=True):
            if re.search(r'\$\{[^}]*\btimeline\.length\b[^}]*\}', open(fn, encoding='utf-8').read()):
                shown.append(os.path.relpath(fn, BT))
        says_none = re.search(r'(?i)no total[^.]*is shown|shown nowhere|not shown anywhere', self.marking())
        if says_none:
            self.assertEqual(shown, [], 'the marking says no row total is shown, but these files print the number of timeline rows: %s' % shown)

    def test_the_product_does_print_the_row_total_so_the_statement_of_absence_must_not_return(self):
        # pins the fact the statement contradicted: the Events panel and the About panel print the number of rows
        src = read('docs', 'battle-theatre', 'app', 'src', 'ui', 'panels.mjs')
        # DEC-REGRESS-5 (2026-12-24): since the plan-row count of EG-0006 the count is printed through the helpers of ui/tl-elements.mjs (rowCounts(th.timeline) -> rowCountNote / rowCountAbout), no longer as a bare ${th.timeline.length}
        self.assertRegex(src, r'rowCountNote\(RC, regLink\)')
        self.assertRegex(src, r'rowCountAbout\(rowCounts\(th\.timeline\)\)')


class WrapperIsNotAMember(unittest.TestCase):
    """The datum scan (tools/bt/gates/lib/datum_scan.py) judged `fields` and `pieces` wrappers as untiered members (Q23.2 kit.artillery_batteries, kit.weapons, kit.kit_specs)."""

    @classmethod
    def setUpClass(cls):
        for p in (os.path.join(ROOT, 'tools', 'bt', 'gates'), os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib')):
            if p not in sys.path:
                sys.path.insert(0, p)
        import datum_scan
        cls.ds = datum_scan

    def members(self, doc):
        return {m['id'] for m in self.ds.walk_members(doc, 'x', 'f.json', {})}

    def test_a_wrapper_of_tiered_members_is_not_a_member_but_the_members_are(self):
        doc = {'u': {'presence': {'tier': 'documented'}, 'fields': {'a': {'tier': 'inferred'}}, 'printed': {'tier': 'documented'}}}
        ids = self.members(doc)
        self.assertIn('f.json:$.u.fields.a', ids)
        self.assertNotIn('f.json:$.u.fields', ids)

    def test_an_empty_dict_holds_nothing_to_flag(self):
        doc = {'u': {'presence': {'tier': 'documented'}, 'fields': {}, 'printed': {'tier': 'documented'}}}
        self.assertNotIn('f.json:$.u.fields', self.members(doc))

    def test_a_dict_with_content_of_its_own_and_no_tier_is_still_a_member(self):
        # mutation guard: widening is_wrapper to "any dict that has a tiered child" would hide this record, which holds a scalar of its own
        doc = {'u': {'presence': {'tier': 'documented'}, 'crew': {'printed': 'a sequence', 'roles': {'tier': 'inferred'}}, 'printed': {'tier': 'documented'}}}
        self.assertIn('f.json:$.u.crew', self.members(doc))

    def test_a_wrapper_with_one_untiered_child_is_still_a_member(self):
        doc = {'u': {'presence': {'tier': 'documented'}, 'fields': {'a': {'tier': 'inferred'}, 'b': {'x': 1}}, 'printed': {'tier': 'documented'}}}
        ids = self.members(doc)
        self.assertIn('f.json:$.u.fields', ids)


    def test_a_child_whose_tier_is_a_list_or_a_dict_is_no_member_so_it_must_not_make_its_parent_a_wrapper(self):
        # Q23 review: with the first rule the parent was dropped and the child was never a member either, so a tier the product cannot read passed unseen
        for bad in (['inferred'], {'value': 'inferred'}):
            doc = {'u': {'presence': {'tier': 'documented'}, 'fields': {'a': {'tier': bad}}, 'printed': {'tier': 'documented'}}}
            self.assertIn('f.json:$.u.fields', self.members(doc), repr(bad))

    def test_a_wrapped_member_with_no_tier_value_is_still_reported(self):
        doc = {'u': {'presence': {'tier': 'documented'}, 'fields': {'a': {'tier': None}}, 'printed': {'tier': 'documented'}}}
        m = {x['id']: x for x in self.ds.walk_members(doc, 'x', 'f.json', {})}
        self.assertIn('f.json:$.u.fields.a', m)
        self.assertIsNone(m['f.json:$.u.fields.a']['tier'])

    def test_the_stripped_member_of_a_wrapper_of_three_is_found_by_the_sibling_rule(self):
        doc = {'pieces': {'p1': {'tier': 'inferred'}, 'p2': {'tier': 'inferred'}, 'p3': {'note': 'no tier'}}}
        self.assertIn('f.json:$.pieces.p3', self.members(doc))

    def test_the_names_fields_and_pieces_give_no_exemption(self):
        # a dict called `fields` or `pieces` that holds a scalar, a list or an untiered dict is content and is reported like any other
        for name in ('fields', 'pieces'):
            for body in ({'n': 1}, {'l': [1]}, {'d': {'x': 1}}, {'a': {'tier': 'inferred'}, 'n': 1}):
                doc = {'u': {'presence': {'tier': 'documented'}, name: body, 'printed': {'tier': 'documented'}}}
                self.assertIn('f.json:$.u.' + name, self.members(doc), (name, body))

    def test_a_wrapper_inside_a_list_of_records_is_dropped_only_when_every_child_is_a_tiered_member(self):
        recs = [{'tier': 'inferred'}, {'tier': 'documented'}, {'tier': 'inferred'}, {'a': {'tier': 'inferred'}}, {'a': {'x': 1}}]
        ids = self.members({'rows': recs})
        self.assertNotIn('f.json:$.rows[3]', ids)
        self.assertIn('f.json:$.rows[4]', ids)


if __name__ == '__main__':
    unittest.main(verbosity=2)
