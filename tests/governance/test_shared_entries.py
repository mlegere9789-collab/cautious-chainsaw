"""A printed entry that stands for ONE consolidated battery (Ricketts' Batteries F and G, Turnbull's F and K, Thompson's C and F) is one figure, not one per roster unit.

    python3 -m unittest tests/governance/test_shared_entries.py -v

Found by the independent review of the Q14.5 emplacement gate (G-03): Hunt prints "Ricketts' (F and G, First Pennsylvania, six 3-inch)" once, the roster expands the printed token into two units and the
verified battery table credited the one entry to both: the product drew twelve guns. The builders carry the figure once with its members, the layer shares it, and the gate sums it over the members.
"""
import json
import os
import sys
import unittest

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_shared_entries as S  # noqa: E402

CITE = dict(source_id='OR27-1', report_id='OR27-1-R009', printed_page=168, offset=570271, quote='1st Pennsylvania Light, Batteries F and G, Capt. R. Bruce Ricketts.')


def roster(i, uid, suffix):
    return dict(CITE, id=i, unit_id=uid, field='roster', value={'designation': '1st Pennsylvania Light, Batteries F and G (Battery %s)' % suffix})


def gun(i, uid, total=6, as_of='1863-07-02', **kw):
    return dict(source_id='OR27-1', report_id='OR27-1-R028', printed_page=234, offset=772359, quote="Ricketts' (F and G, First Pennsylvania, six 3-inch)", id=i, unit_id=uid, field='guns', as_of=as_of,
                value={'pieces': [{'printed': 'six 3-inch', 'count': total}], 'total': total, 'state': 'present', 'scope': 'battery'}, **kw)


class Module(unittest.TestCase):
    def lines(self):
        return [roster('r1', 'us-f', 'F'), roster('r2', 'us-g', 'G'), gun('g1', 'us-f'), gun('g2', 'us-g')]

    def test_entry_group_is_the_expanded_printed_token(self):
        self.assertEqual(S.entry_groups(self.lines()), {'us-f': ('us-f', 'us-g'), 'us-g': ('us-f', 'us-g')})

    def test_identical_figure_of_the_members_is_shared(self):
        self.assertEqual(S.shared_lines(self.lines(), 'guns'), {'g1': ('us-f', 'us-g'), 'g2': ('us-f', 'us-g')})

    def test_a_figure_of_one_member_alone_is_not_shared(self):
        ls = self.lines()
        ls[3] = gun('g2', 'us-g', total=3)
        self.assertEqual(S.shared_lines(ls, 'guns'), {}, 'two different totals are two figures, nothing is shared')
        self.assertEqual(S.shared_lines(self.lines()[:3], 'guns'), {}, 'a figure held by one member of two is not the entry\'s')

    def test_separate_batteries_of_one_table_are_not_an_entry(self):
        a, b = dict(roster('r1', 'cs-a', 'x'), value={'designation': 'Morris'}), dict(roster('r2', 'cs-b', 'x'), value={'designation': 'Orange'})
        self.assertEqual(S.entry_groups([a, b, gun('g1', 'cs-a', total=4), gun('g2', 'cs-b', total=4)]), {}, 'equal totals on one printed page are not one entry')

    def test_split_keeps_the_total(self):
        for total in range(0, 13):
            for k in (1, 2, 3):
                self.assertEqual(sum(S.split(total, k, i) for i in range(k)), total)
        self.assertEqual([S.split(5, 2, 0), S.split(5, 2, 1)], [3, 2])


class Tables(unittest.TestCase):
    """The checked-in tables (built from the evidence by kit_verified.py, build_guns_by_date.py, build_expenditure.py, app/tools/build-guns.mjs)."""
    GROUPS = {('us-art-reserve-huntington-1paf', 'us-art-reserve-huntington-1pag'), ('us-art-reserve-ransom-3usf', 'us-art-reserve-ransom-3usk'), ('us-art-reserve-mcgilvery-pac', 'us-art-reserve-mcgilvery-paf')}

    def vb(self):
        return json.load(open(os.path.join(BT, 'kit', 'verified_batteries.json'), encoding='utf-8'))

    def test_verified_table_names_the_members_of_every_shared_entry(self):
        v = self.vb()
        got = {tuple(e['units']) for e in v['shared_entries']}
        self.assertEqual(got, self.GROUPS)
        for e in v['shared_entries']:
            for u in e['units']:
                fig = [g for g in v['batteries'][u]['guns'] if g['evidence_ids'][0] in e['evidence_ids'].values()]
                self.assertTrue(fig and all(g.get('shared_with') == [x for x in e['units'] if x != u] for g in fig), u)

    def test_every_figure_of_a_member_is_the_entrys(self):
        v = self.vb()
        for grp in self.GROUPS:
            for u in grp:
                for g in v['batteries'][u]['guns']:
                    self.assertTrue(g.get('shared_with'), '%s %s %s: a figure of a consolidated battery is credited to the entry, none to the unit alone' % (u, g['as_of'], g['state']))
                for d, st in v['batteries'][u]['range_by_date'].items():
                    for s, r in st.items():
                        self.assertTrue(r.get('shared_with'), '%s %s %s' % (u, d, s))

    def test_no_other_battery_is_marked(self):
        v = self.vb()
        members = {u for grp in self.GROUPS for u in grp}
        for tb in ('batteries', 'formations'):
            for u, b in v[tb].items():
                if u not in members:
                    self.assertFalse(any(g.get('shared_with') for g in b.get('guns') or []), u)

    def test_guns_by_date_lines_keep_the_marker(self):
        d = json.load(open(os.path.join(BT, 'kit', 'guns_by_date.json'), encoding='utf-8'))['batteries']
        for u in ('us-art-reserve-mcgilvery-pac', 'us-art-reserve-mcgilvery-paf'):
            self.assertTrue(all(ln.get('shared_with') for ln in d[u]['lines']), u)

    def test_expenditure_of_the_entry_is_divided_not_repeated(self):
        e = json.load(open(os.path.join(BT, 'app', 'data', 'ordnance-expenditure.json'), encoding='utf-8'))['batteries']
        f, g = e['us-art-reserve-huntington-1paf'], e['us-art-reserve-huntington-1pag']
        self.assertEqual((f['entry_rounds'], g['entry_rounds']), (1200, 1200))
        self.assertEqual(f['rounds_expended'] + g['rounds_expended'], 1200, 'one captain, one report, 1,200 rounds: not 2,400')
        self.assertEqual(f['shared_with'], ['us-art-reserve-huntington-1pag'])

    def test_layer_data_draws_the_entry_once(self):
        bg = json.load(open(os.path.join(BT, 'app', 'data', 'battery-guns.json'), encoding='utf-8'))
        # DEC-GUNS-INFERRED-1 (2026-12-30): a count whose unit, day or figure is read from the page sits in `inferred` (drawn, marked tier inferred); an entry's members may be split across the two lists
        by = {v['history']: v for v in bg['verified'] + bg.get('inferred', [])}
        for grp in self.GROUPS:
            ts = [by[u]['shared_entry']['entry_total'] for u in grp if u in by]
            self.assertEqual(len(ts), 2, grp)
            self.assertEqual(ts[0], ts[1])
            self.assertEqual(sum(by[u]['total'] for u in grp), ts[0], 'the members together draw the entry\'s guns: %s' % (grp,))
        f = by['us-art-reserve-huntington-1paf']
        self.assertEqual(f['total'] + by['us-art-reserve-huntington-1pag']['total'], 6)
        self.assertEqual(f['shared_entry']['split_tier'], 'plausible-procedural')
        self.assertEqual(f['shared_entry']['entry_tier'], 'documented')


class OobTable(unittest.TestCase):
    """The order of battle table (kit/verified_oob.json, tools/bt/kit_verified.py): the strength, casualties and horses of a printed entry are the entry's, carried once with their members (the Q01 follow-up)."""
    GROUPS = Tables.GROUPS

    def t(self):
        with open(os.path.join(BT, 'kit', 'verified_oob.json'), encoding='utf-8') as f:
            return json.load(f)

    def test_entries_and_their_members(self):
        t = self.t()
        self.assertEqual({tuple(e['units']) for e in t['entries']}, self.GROUPS)
        self.assertEqual(t['totals']['entries'], 3)
        for e in t['entries']:
            for u in e['units']:
                self.assertEqual(t['units'][u]['entry']['members'], e['units'])
        self.assertFalse([u for u, r in t['units'].items() if r.get('entry') and u not in {x for g in self.GROUPS for x in g}], 'no other unit is a member of an entry')

    @staticmethod
    def _core(x):
        """The gate's own reading of "held alike" (tools/bt/gates/q01_oob.py _core): a line without its evidence ids, id and member list. Citation and quote stay in: two printed letters are two lines."""
        if isinstance(x, dict):
            return {k: OobTable._core(v) for k, v in x.items() if k not in ('evidence_ids', 'shared_with', 'id')}
        if isinstance(x, list):
            return [OobTable._core(v) for v in x]
        return x

    def test_every_figure_of_a_member_that_the_members_hold_alike_is_marked(self):
        """DEC-TEST-RED-1: "alike" is the gate's definition (identical line, citation included), computed from the data. Batteries C and F of the Pennsylvania Light hold the consolidated
        effective strength from two letters of the Adjutant General (PA-GB-1914-v2 pp. 1157 and 1159): two printings, two citations, so the line is not held identically and the gate refuses to mark it."""
        t = self.t()
        for grp in self.GROUPS:
            for u in grp:
                r = t['units'][u]
                other = [x for x in grp if x != u]
                holders = lambda x, f: (((x.get(f) or {}).get('figures')) or []) if f in ('strength', 'casualties') else (x.get(f) or [])
                for f in ('strength', 'casualties', 'horses'):
                    for fg in holders(r, f):
                        alike = all(any(self._core(g) == self._core(fg) for g in holders(t['units'][m], f)) for m in other)
                        self.assertEqual(fg.get('shared_with'), other if alike else None, (u, f, fg.get('evidence_ids')))
                for k, rg in ((r.get('strength') or {}).get('ranges') or {}).items():
                    basis, men = k.split('|')
                    figs = [g for g in holders(r, 'strength') if g.get('basis') == basis and g.get('men') == men]
                    every = all(g.get('shared_with') == other for g in figs)
                    self.assertEqual(rg.get('shared_with'), other if figs and every else None, (u, k))

    def test_the_figures_of_the_pairs(self):
        t = self.t()
        self.assertEqual({k: (v['low'], v['high']) for k, v in t['units']['us-art-reserve-huntington-1paf']['strength']['ranges'].items()}, {'aggregate_present|officers_and_men': (144, 144)})
        self.assertEqual({k: (v['low'], v['high']) for k, v in t['units']['us-art-reserve-mcgilvery-paf']['strength']['ranges'].items()}, {'effective_total|officers_and_men': (105, 105), 'taken_into_action|officers_and_men': (105, 105)})
        self.assertIsNone(t['units']['us-art-reserve-ransom-3usf'].get('strength'), 'a recorded gap: the table holds no strength for Turnbull\'s F and K')

    def test_the_gate_finds_nothing_wrong_with_the_markers(self):
        sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates'))
        sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt', 'gates', 'lib'))
        import q01_oob as Q
        self.assertEqual(Q.shared_defects(self.t()['units']), [])

    def test_a_unit_that_is_not_in_an_entry_is_never_marked(self):
        t = self.t()
        members = {x for g in self.GROUPS for x in g}
        for u, r in t['units'].items():
            if u in members:
                continue
            blob = json.dumps({k: r.get(k) for k in ('strength', 'casualties', 'horses', 'officers', 'ammunition', 'detachments')})
            self.assertNotIn('shared_with', blob, u)


class Builder(unittest.TestCase):
    """kit_verified.py: the marker helpers, on synthetic lines."""

    def test_a_range_of_the_entrys_lines_is_the_entrys(self):
        import kit_verified as V
        a, b = {'id': 'a1', 'unit_id': 'a'}, {'id': 'a2', 'unit_id': 'a'}
        sh = {'a1': ('a', 'b'), 'a2': ('a', 'b')}
        self.assertEqual(V.range_sw(sh, [a, b], 'a'), ['b'])
        self.assertIsNone(V.range_sw({}, [a, b], 'a'))

    def test_a_range_that_mixes_the_entrys_figure_with_the_units_own_is_refused(self):
        import kit_verified as V
        a, b = {'id': 'a1', 'unit_id': 'a'}, {'id': 'a2', 'unit_id': 'a'}
        with self.assertRaises(SystemExit):
            V.range_sw({'a1': ('a', 'b')}, [a, b], 'a', 'strength')

    def test_entries_are_listed_once_each_with_the_printed_designation(self):
        ls = [roster('r1', 'us-f', 'F'), roster('r2', 'us-g', 'G'), roster('r3', 'us-h', 'H'), dict(roster('r4', 'us-solo', 'x'), value={'designation': 'Weir, Lieut. G. A. Weir'})]
        e = S.entries(ls)
        self.assertEqual(len(e), 1)
        self.assertEqual((e[0]['units'], e[0]['printed'], e[0]['evidence_ids']), (['us-f', 'us-g', 'us-h'], '1st Pennsylvania Light, Batteries F and G', {'us-f': 'r1', 'us-g': 'r2', 'us-h': 'r3'}))
        self.assertEqual(e[0]['cite']['report_id'], 'OR27-1-R009')

    def test_figures_of_other_fields_are_shared_by_the_same_rule(self):
        ls = [roster('r1', 'us-f', 'F'), roster('r2', 'us-g', 'G')]
        for u, i in (('us-f', 's1'), ('us-g', 's2')):
            ls.append(dict(CITE, id=i, unit_id=u, field='strength', as_of='1863-07-02', value={'low': 144, 'high': 144, 'men': 'officers_and_men'}, basis='aggregate_present'))
        self.assertEqual(S.shared_lines(ls, 'strength'), {'s1': ('us-f', 'us-g'), 's2': ('us-f', 'us-g')})
        ls[3]['value'] = {'low': 140, 'high': 140, 'men': 'officers_and_men'}
        self.assertEqual(S.shared_lines(ls, 'strength'), {}, 'two different figures are two figures')


if __name__ == '__main__':
    unittest.main(verbosity=1)
