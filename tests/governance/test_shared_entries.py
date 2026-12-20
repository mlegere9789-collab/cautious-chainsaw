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
        by = {v['history']: v for v in bg['verified']}
        for grp in self.GROUPS:
            ts = [by[u]['shared_entry']['entry_total'] for u in grp if u in by]
            self.assertEqual(len(ts), 2, grp)
            self.assertEqual(ts[0], ts[1])
            self.assertEqual(sum(by[u]['total'] for u in grp), ts[0], 'the members together draw the entry\'s guns: %s' % (grp,))
        f = by['us-art-reserve-huntington-1paf']
        self.assertEqual(f['total'] + by['us-art-reserve-huntington-1pag']['total'], 6)
        self.assertEqual(f['shared_entry']['split_tier'], 'plausible-procedural')
        self.assertEqual(f['shared_entry']['entry_tier'], 'documented')


if __name__ == '__main__':
    unittest.main(verbosity=1)
