"""Tests of the QC-20 mechanical rules of the kit evidence checker, part B (tools/bt/kit_evidence_qc20b.py, hooked in kit_evidence_check.py; LIST_DAY_WIDER extended in kit_evidence_qc19b.py):
DERIVED_BADGE_NO_ASOF, RETURN_ROW_FIRST_DAY, FOOTNOTE_DAY_DOCUMENTED, and LIST_DAY_WIDER over commander lines.
The defect fixtures are the lines as the kit held them at the QC-20 snapshot 21bd7538 (tests/governance/fixtures/qc20b_defect_lines.json).
The population tests read the committed evidence files: the rules have no unwaived hit in the 26 groups.
Run: python3 -I tests/governance/test_kit_evidence_qc20b.py"""
import collections, copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc20b as Q
import kit_evidence_qc19b as Q19B

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc20b_defect_lines.json'), encoding='utf-8'))


def groups():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
        if os.path.basename(f).startswith('examples'):
            continue
        lines = []
        with open(f, encoding='utf-8') as fh:
            for ln in fh:
                if ln.strip():
                    o = json.loads(ln)
                    if o.get('type') == 'evidence':
                        lines.append((o['id'], o))
        out[os.path.basename(f)[:-6]] = lines
    return out


def codes(o):
    return [c for c, _m in Q.line_findings(o)]


class DerivedBadge(unittest.TestCase):
    def test_snapshot_line(self):
        self.assertEqual(codes(L['us-2c-1d:0392']), ['DERIVED_BADGE_NO_ASOF'])

    def test_with_as_of_is_not_a_hit(self):
        self.assertEqual(codes(dict(L['us-2c-1d:0392'], as_of='1863-07-02')), [])

    def test_other_derived_lines_are_not_read(self):
        o = copy.deepcopy(L['us-2c-1d:0392'])
        o['kit_field'] = 'weapon'
        self.assertEqual(codes(o), [])
        o = dict(L['us-2c-1d:0392'], basis='regimental_history')
        self.assertEqual(codes(o), [])


class ReturnRow(unittest.TestCase):
    def test_snapshot_rows(self):
        for i in ('us-5c:0118', 'us-6c:0126'):
            self.assertEqual(codes(L[i]), ['RETURN_ROW_FIRST_DAY'], i)

    def test_first_day_sentence_is_not_a_hit(self):
        o = dict(L['us-5c:0118'], note=L['us-5c:0118']['note'] + ' The unit was not engaged on 1 July: the Fifth Corps reached the field by 2 July.')
        self.assertEqual(codes(o), [])
        o = dict(L['us-6c:0126'], note=L['us-6c:0126']['note'] + ' The Sixth Corps reached the field on 2 July, so no loss of it is dated 1 July.')
        self.assertEqual(codes(o), [])

    def test_groups_on_the_field_on_1_july_are_not_read(self):
        o = dict(L['us-5c:0118'], id='us-1c:0118')
        self.assertEqual(codes(o), [])

    def test_other_spans_and_bases_are_not_read(self):
        self.assertEqual(codes(dict(L['us-5c:0118'], as_of='1863-07-02/1863-07-04')), [])
        self.assertEqual(codes(dict(L['us-5c:0118'], basis='derived')), [])


class ReturnRowLateDivisions(unittest.TestCase):
    """DEC-QC20-ROWDAY: the Confederate divisions of the First Corps, the Twelfth Corps, the Artillery Reserve and the horse artillery"""
    CS = {'type': 'evidence', 'id': 'cs-mclaws:0061', 'unit_id': 'cs-1c-mclaws-kershaw-2sc', 'field': 'casualties', 'basis': 'casualty_return', 'as_of': '1863-07-01/1863-07-03', 'note': 'Surgeon Guild\'s return.'}
    UN = {'type': 'evidence', 'id': 'us-12c:0098', 'unit_id': 'us-12c-1d-mcdougall-5ct', 'field': 'casualties', 'basis': 'casualty_return', 'as_of': '1863-07-01/1863-07-04', 'note': 'Return of Casualties.'}

    def test_confederate_rows_of_the_three_divisions(self):
        for gid, basis in (('cs-mclaws', 'casualty_return'), ('cs-hood', 'corrected_return'), ('cs-pickett', 'casualty_return')):
            o = dict(self.CS, id=gid + ':0001', basis=basis)
            self.assertEqual(codes(o), ['RETURN_ROW_FIRST_DAY'], gid)
            self.assertEqual(codes(dict(o, note=o['note'] + ' The unit was not engaged on 1 July: so no loss of it is dated 1 July.')), [])

    def test_confederate_groups_on_the_field_and_other_lines_are_not_read(self):
        self.assertEqual(codes(dict(self.CS, id='cs-early:0001')), [])
        self.assertEqual(codes(dict(self.CS, basis='report_statement')), [])           # the footnote lines of the Addenda return are not rows
        self.assertEqual(codes(dict(self.CS, as_of='1863-07-02/1863-07-03')), [])

    def test_twelfth_corps_and_reserve_rows(self):
        self.assertEqual(codes(self.UN), ['RETURN_ROW_FIRST_DAY'])
        o = dict(self.UN, id='us-art-reserve-horse:0102', unit_id='us-art-reserve-ransom')
        self.assertEqual(codes(o), ['RETURN_ROW_FIRST_DAY'])
        self.assertEqual(codes(dict(o, note='The unit was not engaged on 1 July: the brigade reached the field.')), [])

    def test_horse_artillery_on_the_field_on_1_july(self):
        a = dict(self.UN, id='us-art-reserve-horse:0095', unit_id='US.ART.2nd_US_A')
        self.assertEqual(codes(a), [])                                                  # Calef's battery fired the first gun of 1 July
        t = dict(self.UN, id='us-art-reserve-horse:0096', unit_id=None, value={'label_read': 'Total Second Brigade'})
        self.assertEqual(codes(t), [])
        k = dict(self.UN, id='us-art-reserve-horse:0094', unit_id='US.ART.1st_US_K')
        self.assertEqual(codes(k), ['RETURN_ROW_FIRST_DAY'])


class FootnoteDay(unittest.TestCase):
    def test_snapshot_line(self):
        self.assertEqual(codes(L['cs-mclaws:0171']), ['FOOTNOTE_DAY_DOCUMENTED'])

    def test_inferred_is_not_a_hit(self):
        self.assertEqual(codes(dict(L['cs-mclaws:0171'], tier='inferred')), [])


class ListDayCommander(unittest.TestCase):
    def test_commander_line_dates_the_list_line(self):
        for lst, cmd in (('us-2c-2d3d:0236', 'us-2c-2d3d:0206'), ('us-3c-1d:0161', 'us-3c-1d:0284'), ('us-2c-2d3d:0227', 'us-2c-2d3d:0216'), ('us-2c-1d:0195', 'us-2c-1d:0086')):
            self.assertIn(lst, Q19B.list_day_wider([(lst, L[lst]), (cmd, L[cmd])]), lst)

    def test_day_outside_the_span_is_not_a_hit(self):
        lst, cmd = 'us-2c-2d3d:0236', 'us-2c-2d3d:0206'
        self.assertEqual(Q19B.list_day_wider([(lst, L[lst]), (cmd, dict(L[cmd], as_of='1863-07-04'))]), {})

    def test_another_man_is_not_a_hit(self):
        lst, cmd = 'us-2c-2d3d:0236', 'us-2c-2d3d:0206'
        o = copy.deepcopy(L[cmd])
        o['value']['name'] = 'Henry Jones'
        self.assertEqual(Q19B.list_day_wider([(lst, L[lst]), (cmd, o)]), {})


class Population(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.G = groups()

    def test_no_unwaived_hit_in_the_26_groups(self):
        self.assertEqual(len(self.G), 26)
        bad = []
        for g, lines in self.G.items():
            for lid, o in lines:
                for code, _m in Q.line_findings(o):
                    if code not in (o.get('waive_rules') or {}):
                        bad.append((lid, code))
            for lid in Q19B.list_day_wider(lines):
                if 'LIST_DAY_WIDER' not in (dict(lines)[lid].get('waive_rules') or {}):
                    bad.append((lid, 'LIST_DAY_WIDER'))
        self.assertEqual(bad, [])

    def test_all_derived_badge_lines_carry_a_day(self):
        n = collections.Counter()
        for g, lines in self.G.items():
            for lid, o in lines:
                if o.get('field') == 'dress' and o.get('kit_field') == 'badge' and o.get('basis') == 'derived':
                    n[o.get('as_of') is not None] += 1
        self.assertEqual(n[False], 0)
        self.assertGreaterEqual(n[True], 80)

    def test_late_groups_rows_say_when_the_unit_reached_the_field(self):
        n = 0
        for g in Q.LATE_GROUPS:
            for lid, o in self.G[g]:
                if o.get('field') == 'casualties' and o.get('basis') == 'casualty_return' and o.get('as_of') == Q.UNION_SPAN:
                    n += 1
        self.assertGreaterEqual(n, 120)


if __name__ == '__main__':
    unittest.main()
