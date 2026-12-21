"""Tests of the QC-23 mechanical rule of the kit evidence checker, part C (tools/bt/kit_evidence_qc23c.py, hooked in kit_evidence_check.py): NOLOSS_DAY_IN_SPAN.
The defect fixtures are the lines as the kit held them at the QC-23 part C snapshot (tests/governance/fixtures/qc23c_defect_lines.json: the lines of HEAD before the fixes, with four lines kept as they were for the negative
tests); the population tests read the committed evidence files: the rule has no unwaived hit in the 26 groups, and the one line decided and not applied (KNOWN_PENDING) still hits.
Run: python3 -I tests/governance/test_kit_evidence_qc23c.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc23c as Q
import kit_evidence_lib as K

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc23c_defect_lines.json'), encoding='utf-8'))
HITS = ('us-2c-1d:0155', 'us-2c-1d:0187', 'us-2c-2d3d:0175', 'us-2c-2d3d:0316', 'us-3c-1d:0282', 'us-3c-1d:0283', 'us-3c-2d:0146')


def groups():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
        if os.path.basename(f).startswith('examples'):
            continue
        lines = {}
        with open(f, encoding='utf-8') as fh:
            for ln in fh:
                if ln.strip():
                    o = json.loads(ln)
                    if o.get('type') == 'evidence':
                        lines[o['id']] = o
        out[os.path.basename(f)[:-6]] = lines
    return out


def codes(o):
    return [c for c, _m in Q.line_findings(o)]


class NolossDayInSpan(unittest.TestCase):
    def test_snapshot_lines(self):
        for i in HITS:
            self.assertIn('NOLOSS_DAY_IN_SPAN', codes(L[i]), i)

    def test_the_message_names_the_day_of_the_fight_and_the_phrase(self):
        m = Q.line_findings(L['us-2c-2d3d:0175'])[0][1]
        self.assertIn('1863-07-03', m)
        self.assertIn('met with no loss', m)
        m = Q.line_findings(L['us-3c-2d:0146'])[0][1]
        self.assertIn('sustained no further casualties', m)

    def test_the_day_of_the_fight_alone_is_not_a_hit(self):
        for i, day in (('us-2c-1d:0155', '1863-07-02'), ('us-2c-2d3d:0175', '1863-07-03'), ('us-3c-1d:0282', '1863-07-02'), ('us-3c-2d:0146', '1863-07-02')):
            o = copy.deepcopy(L[i])
            o['as_of'] = day
            self.assertNotIn('NOLOSS_DAY_IN_SPAN', codes(o), i)

    def test_the_other_day_of_the_report_is_a_hit_for_the_day_without_loss_only_with_the_fight_day(self):
        o = copy.deepcopy(L['us-2c-2d3d:0175'])
        o['as_of'] = '1863-07-02'                       # the day of 'met with no loss' alone: no day of fight in the span, the rule does not read it
        self.assertNotIn('NOLOSS_DAY_IN_SPAN', codes(o))

    def test_table_rows_are_not_read(self):
        o = copy.deepcopy(L['us-2c-2d3d:0316'])
        o['basis'] = 'casualty_return'
        self.assertNotIn('NOLOSS_DAY_IN_SPAN', codes(o))

    def test_other_fields_are_not_read(self):
        o = copy.deepcopy(L['us-2c-2d3d:0316'])
        o['field'] = 'dress'
        self.assertNotIn('NOLOSS_DAY_IN_SPAN', codes(o))

    def test_an_officer_line_of_an_event_that_is_no_person_event_is_not_read(self):
        o = copy.deepcopy(L['us-2c-1d:0187'])
        o['value']['event'] = 'other'
        self.assertNotIn('NOLOSS_DAY_IN_SPAN', codes(o))
        o['value']['event'] = 'wounded'
        self.assertIn('NOLOSS_DAY_IN_SPAN', codes(o))

    def test_a_regiment_whose_report_prints_a_loss_on_both_days_is_not_a_hit(self):
        for i in ('us-2c-2d3d:0309', 'us-3c-2d:0126', 'us-2c-1d:0151'):      # the 82d New York (the cannonade and the charge of the 3d), the 26th Pennsylvania ('not so much engaged'), the 5th New Hampshire
            self.assertNotIn('NOLOSS_DAY_IN_SPAN', codes(L[i]), i)

    def test_sixth_is_no_twenty_sixth(self):
        # us-1c:0455 is the 6th Wisconsin; the report of the 26th Wisconsin (Jacobs, 'suffered no loss' on 2 and 3 July) is not its report
        self.assertNotIn('NOLOSS_DAY_IN_SPAN', codes(L['us-1c:0455']))
        P = Q._probe()['P']
        self.assertFalse(Q._strict_match(P, '', 'Col. William H. Jacobs, Twenty-sixth Wisconsin Infantry.', 'report', {6}, 'wi'))
        self.assertTrue(Q._strict_match(P, '', 'Col. William H. Jacobs, Twenty-sixth Wisconsin Infantry.', 'report', {26}, 'wi'))

    def test_the_pending_line_is_decided_and_not_applied(self):
        o = L['us-11c:0199']
        self.assertEqual(codes(o), [])                                          # listed in KNOWN_PENDING
        saved = dict(Q.KNOWN_PENDING)
        try:
            Q.KNOWN_PENDING.clear()
            self.assertIn('NOLOSS_DAY_IN_SPAN', codes(o))                       # and a hit without the entry
        finally:
            Q.KNOWN_PENDING.update(saved)

    def test_phrases(self):
        for t in ("but met with no loss", "the regiment sustained no further casualties", "the regiment suffered no loss", "without any loss to our number", "The movements of the regiment on the 3d were unimportant",
                  "was not actively engaged"):
            self.assertTrue(Q.NOLOSS.search(t), t)
        for t in ("were not so much engaged or losses so heavy", "we lost no time", "the regiment lost heavily"):
            self.assertFalse(Q.NOLOSS.search(t), t)


class Population(unittest.TestCase):
    G = groups()

    def test_no_unwaived_hit(self):
        bad = []
        for g, lines in self.G.items():
            for i, o in lines.items():
                for c, _m in Q.line_findings(o):
                    if not (isinstance(o.get('waive_rules'), dict) and c in o['waive_rules']):
                        bad.append((i, c))
        self.assertEqual(bad, [])

    def test_the_pending_entries_still_hit_in_the_committed_file(self):
        """a KNOWN_PENDING entry is deleted when the line is fixed: the line, read without the entry, must still hit (else the entry is stale)"""
        saved = dict(Q.KNOWN_PENDING)
        try:
            Q.KNOWN_PENDING.clear()
            for i in saved:
                o = self.G[i.split(':')[0]][i]
                self.assertIn('NOLOSS_DAY_IN_SPAN', codes(o), 'the line %s no longer hits: delete it from KNOWN_PENDING' % i)
        finally:
            Q.KNOWN_PENDING.update(saved)

    def test_the_rule_is_registered(self):
        import kit_evidence_rules as RU
        self.assertIn('NOLOSS_DAY_IN_SPAN', RU.RULE_CODES)
        self.assertIn('NOLOSS_DAY_IN_SPAN', dict(K.ERRORS))


if __name__ == '__main__':
    unittest.main()
