"""Q14.5 per-battery comparison and the emplacement rule for a printed entry that stands for ONE consolidated battery (Ricketts' F and G): the figure is the members' together.

    python3 -m unittest discover -s tests/governance/gates -p 'test_q14_shared.py' -v
"""
import copy
import unittest

import gates_fixtures as F  # noqa: E402  (also puts tools/bt/gates and its lib on sys.path)
import q14_emplacements as EMP  # noqa: E402
from test_q14 import bat, items, run  # noqa: E402


def world(counts):
    """Two batteries of one consolidated entry drawing `counts`; the verified table holds the entry (six 3-inch) for both, each row naming the other as shared_with."""
    a, b = bat('us-f', '1st PA F', counts[0], ('3inch_ordnance_rifle',)), bat('us-g', '1st PA G', counts[1], ('3inch_ordnance_rifle',))
    rows = {}
    for me, other, bt in (('us-f', 'us-g', a), ('us-g', 'us-f', b)):
        rows[me] = {'name': bt['name'], 'status': 'verified', 'unverified': False, 'kit_ids': ['US.ART.1st_Pennsylvania_F_G'],
                    'range_by_date': {'1863-07-02': {'present': {'low': 6, 'high': 6, 'lines': 1, 'shared_with': [other]}}},
                    'guns': [{'as_of': '1863-07-02', 'state': 'present', 'scope': 'battery', 'pieces': [{'printed': 'six 3-inch', 'count': 6, 'type_candidates': ['3inch_ordnance_rifle']}], 'total': 6, 'tier': 'documented',
                              'shared_with': [other], 'cite': {'id': 'ev-' + me, 'source_id': 'OR27-1', 'report_id': 'R028', 'printed_page': 234, 'offset': 772359}}]}
    D = F.q14_dump()
    D['batteries'] = [a, b]
    return D, {'schema': 'kit-verified-batteries-1', 'batteries': rows, 'formations': {}}


def result(out, uid):
    xs = [i for i in items(out, 'Q14.5', '/%s/' % uid)]
    assert len(xs) == 1, (uid, [i['id'] for i in xs])
    return xs[0]


class PerBattery(unittest.TestCase):
    def test_the_members_that_draw_the_entrys_six_between_them_pass(self):
        D, vb = world((3, 3))
        out = run(D=D, vb=vb)
        for u in ('us-f', 'us-g'):
            r = result(out, u)
            self.assertEqual(r['result'], 'PASS', r['reason'])
            self.assertIn('entry', ' '.join(c['name'] for c in r['evidence']['conditions']).lower())

    def test_a_copy_of_the_entry_for_each_member_fails_both(self):
        D, vb = world((6, 6))
        out = run(D=D, vb=vb)
        for u in ('us-f', 'us-g'):
            self.assertEqual(result(out, u)['result'], 'FAIL', u)

    def test_a_member_alone_cannot_pass_on_the_whole_entry(self):
        D, vb = world((6, 0))
        D['batteries'][1]['guns'].update({'status': 'not_drawn', 'count': None})
        D['batteries'][1]['world']['guns'] = 0
        out = run(D=D, vb=vb)
        self.assertEqual(result(out, 'us-f')['result'], 'PASS', 'the six are drawn once, by the one member: the entry has its figure')
        D, vb = world((3, 2))
        out = run(D=D, vb=vb)
        self.assertEqual(result(out, 'us-f')['result'], 'FAIL')

    def test_a_figure_of_a_unit_alone_is_still_compared_unit_by_unit(self):
        D, vb = world((3, 3))
        for r in vb['batteries'].values():
            del r['range_by_date']['1863-07-02']['present']['shared_with']
            del r['guns'][0]['shared_with']
        out = run(D=D, vb=vb)
        self.assertEqual(result(out, 'us-f')['result'], 'FAIL', '3 is not inside a figure of 6 that is the unit\'s own')


class Emplacements(unittest.TestCase):
    def vb(self, shared=True):
        _, vb = world((3, 3))
        if not shared:
            for r in vb['batteries'].values():
                r['guns'][0].pop('shared_with'); r['range_by_date']['1863-07-02']['present'].pop('shared_with')
        return vb['batteries']

    def test_the_marker_groups_the_members_of_an_entry(self):
        vb = self.vb()
        vb['us-g']['guns'][0]['cite']['offset'] = 1                    # cites that differ: the table's own marker still names the entry
        g = EMP.shared_entries(['us-f', 'us-g'], vb)
        self.assertEqual([x['units'] for x in g], [['us-f', 'us-g']])

    def test_the_cite_alone_still_groups_them_as_the_review_found(self):
        g = EMP.shared_entries(['us-f', 'us-g'], self.vb(shared=False))
        self.assertEqual([x['units'] for x in g], [['us-f', 'us-g']])


if __name__ == '__main__':
    unittest.main(verbosity=1)
