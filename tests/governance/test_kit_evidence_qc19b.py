"""Tests of the QC-19 mechanical rules of the kit evidence checker, part B (tools/bt/kit_evidence_qc19b.py, hooked in kit_evidence_check.py):
SUPERSEDE_DAY, RETURN_SPAN_NARROWED, LIST_DAY_WIDER, and the reading of two commander lines whose dated windows share no day as two moments.
The defect fixtures are the lines as the kit held them at the QC-19 snapshot 21c4f8ee (tests/governance/fixtures/qc19b_defect_lines.json).
The population tests read the committed evidence files: the three rules have no unwaived hit in the 26 groups, and the documented rows of the return of casualties (OR27-1-R013) carry one span.
Run: python3 -I tests/governance/test_kit_evidence_qc19b.py"""
import collections, copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc19b as Q
import kit_evidence_qc18b as Q18B

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc19b_defect_lines.json'), encoding='utf-8'))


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


class SupersedeDay(unittest.TestCase):
    def test_snapshot_pairs(self):
        for s, t in (('us-2c-2d3d:0207', 'us-2c-2d3d:0056'), ('us-2c-1d:0413', 'us-2c-1d:0026'), ('cs-art-3c:0107', 'cs-art-3c:0027')):
            self.assertIn(s, Q.supersede_day([(s, L[s]), (t, L[t])]), s)

    def test_overlap_is_not_flagged(self):
        t = {'type': 'evidence', 'tier': 'documented', 'as_of': '1863-07-01/1863-07-03'}
        s = {'type': 'evidence', 'tier': 'inferred', 'supersedes': 'g:0001', 'as_of': '1863-07-01/1863-07-04'}
        self.assertEqual(Q.supersede_day([('g:0001', t), ('g:0002', s)]), {})
        s['as_of'] = '1863-07-03'
        self.assertEqual(Q.supersede_day([('g:0001', t), ('g:0002', s)]), {})
        s['as_of'] = '1863-07-04'
        self.assertIn('g:0002', Q.supersede_day([('g:0001', t), ('g:0002', s)]))
        t['tier'] = 'inferred'                                                          # only a documented line is protected
        self.assertEqual(Q.supersede_day([('g:0001', t), ('g:0002', s)]), {})

    def test_disjoint_parts(self):
        a = ('g:0001', {'field': 'commander', 'as_of': '1863-07-01/1863-07-03'})
        b = ('g:0002', {'field': 'commander', 'as_of': '1863-08-06'})
        c = ('g:0003', {'field': 'commander', 'as_of': '1863-07-02'})
        self.assertEqual(len(Q.disjoint_parts('commander', [a, b])), 2)
        self.assertEqual(len(Q.disjoint_parts('commander', [a, c])), 1)
        self.assertEqual(len(Q.disjoint_parts('commander', [a, b, c])), 2)
        self.assertEqual(len(Q.disjoint_parts('officer', [a, b])), 1)                    # only a commander is read as a succession in time
        self.assertEqual(len(Q.disjoint_parts('commander', [a, ('g:0004', {'field': 'commander'})])), 1)   # a line with no day is a rival of every other


class ReturnSpanNarrowed(unittest.TestCase):
    def test_snapshot_rows(self):
        for i in ('us-3c-1d:0089', 'us-3c-2d:0094'):
            self.assertIn('RETURN_SPAN_NARROWED', [c for c, _m in Q.line_findings(L[i])], i)

    def test_printed_span_is_not_flagged(self):
        o = copy.deepcopy(L['us-3c-1d:0089'])
        o['as_of'] = '1863-07-01/1863-07-04'
        o['note'] = 'as_of and period are the span the return prints. The unit was not engaged on 1 July: the reports begin on 2 July.'
        self.assertEqual(Q.line_findings(o), [])
        self.assertEqual(Q18B.day1_findings(o), [])                                      # a row of a return is dated by its heading (DEC-QC19-HEADING)

    def test_a_report_line_that_starts_on_1_july_is_still_read(self):
        o = {'type': 'evidence', 'basis': 'report_text', 'as_of': '1863-07-01/1863-07-03', 'note': 'The unit was not engaged on 1 July: its reports begin on 2 July.'}
        self.assertIn('NOTE_DAY1_ARRIVAL', [c for c, _m in Q18B.day1_findings(o)])


class ListDayWider(unittest.TestCase):
    def test_snapshot_lines(self):
        for a, b in (('us-2c-2d3d:0252', 'us-2c-2d3d:0548'), ('us-1c:0383', 'us-1c:0821'), ('us-3c-1d:0170', 'us-3c-1d:0182')):
            self.assertIn(a, Q.list_day_wider([(a, L[a]), (b, L[b])]), a)

    def test_the_narrow_line_is_not_flagged(self):
        a, b = 'us-2c-2d3d:0252', 'us-2c-2d3d:0548'
        o = copy.deepcopy(L[a])
        o['as_of'] = '1863-07-02'
        self.assertEqual(Q.list_day_wider([(a, o), (b, L[b])]), {})


class Population(unittest.TestCase):
    def test_no_hit_in_the_26_groups(self):
        for g, lines in groups().items():
            live = [(i, o) for i, o in lines if i not in {x.get('supersedes') for _j, x in lines if x.get('supersedes')}]
            for i, o in live:
                self.assertEqual(Q.line_findings(o), [], i)
            self.assertEqual(Q.supersede_day(lines), {}, g)
            self.assertEqual(Q.list_day_wider(live), {}, g)

    def test_the_documented_rows_of_the_return_carry_one_span(self):
        spans = collections.defaultdict(list)
        for g, lines in groups().items():
            for i, o in lines:
                if o.get('basis') == 'casualty_return' and o.get('report_id') == 'OR27-1-R013' and o.get('tier') == 'documented' and o.get('field') == 'casualties':
                    spans[o.get('as_of')].append(i)
        self.assertEqual(sorted(spans), ['1863-07-01/1863-07-04', '1863-07-02/1863-07-04'], sorted(spans))
        self.assertEqual(spans['1863-07-02/1863-07-04'], ['us-1c:0198'])                  # the one row whose scope says it is the losses after 1 July of a regiment that joined another brigade that afternoon


if __name__ == '__main__':
    unittest.main()
