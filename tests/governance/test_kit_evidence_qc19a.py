"""Tests of the QC-19 mechanical rules, part A, of the kit evidence checker (tools/bt/kit_evidence_qc19a.py, hooked in kit_evidence_check.py):
PAGE_LINEID_FUSED, NOTE_STATEMENT_POINTER, NOTE_EDITOR_AS_AUTHOR, ADDENDA_PREFACE_UNCONDITIONAL, NOTE_TABLE_NO_DATE, BADGE_ORDER_MONTH, SHARE_ALL_HEDGED, VALUE_FACT_OUTSIDE_QUOTE, NOTE_NOT_PRINTED_PRINTED, TOTAL_NOT_CARRIED.
The defect fixtures are the lines as the kit held them at the QC-19 snapshot 21c4f8ee (tests/governance/fixtures/qc19a_defect_lines.json).
The population test reads the committed evidence files: the ten rules have no unwaived hit in the 26 groups.
Run: python3 -I tests/governance/test_kit_evidence_qc19a.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_qc19a as Q
import kit_evidence_rules as RU

L = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'qc19a_defect_lines.json'), encoding='utf-8'))


def codes(o):
    return sorted({c for c, _m in Q.line_findings(o)})


class SnapshotLines(unittest.TestCase):
    CASES = {'PAGE_LINEID_FUSED': ['us-2c-1d:0396', 'us-2c-2d3d:0544'], 'NOTE_STATEMENT_POINTER': ['cs-hood:0089', 'us-art-corps:0110', 'us-11c:0285', 'cs-anderson:0160'],
             'NOTE_EDITOR_AS_AUTHOR': ['cs-heth:0126', 'cs-heth:0124', 'cs-heth:0136'], 'ADDENDA_PREFACE_UNCONDITIONAL': ['cs-anderson:0094', 'cs-mclaws:0097'], 'NOTE_TABLE_NO_DATE': ['cs-cav:0018'],
             'BADGE_ORDER_MONTH': ['us-6c:0216', 'us-6c:0209'], 'SHARE_ALL_HEDGED': ['army-hq:0086', 'army-hq:0099'], 'VALUE_FACT_OUTSIDE_QUOTE': ['us-2c-1d:0329', 'us-2c-1d:0333', 'cs-heth:0149'],
             'NOTE_NOT_PRINTED_PRINTED': ['cs-art-1c:0040', 'cs-cav:0096', 'us-2c-2d3d:0266'], 'TOTAL_NOT_CARRIED': ['us-3c-2d:0138', 'us-11c:0211']}

    def test_each_defect_line_is_found(self):
        for code, ids in self.CASES.items():
            for i in ids:
                self.assertIn(code, codes(L[i]), '%s on %s' % (code, i))

    def test_the_ten_rules_are_registered(self):
        for c in Q.CODES:
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'error')


class Negatives(unittest.TestCase):
    base = {'type': 'evidence', 'id': 't:0001', 'field': 'dress', 'quote': 'First Company, Capt. C. W. Squires.'}

    def test_page_range(self):
        self.assertEqual(codes(dict(self.base, note='the list of OR27-1 pp. 188-190, p. 157, p. 449')), [])

    def test_plain_citation_of_a_page(self):
        self.assertEqual(codes(dict(self.base, distinct_basis='This line and the statement on OR27-2 p. 333 count different things (period 1863-06-09 against 1863-07-01).')), [])

    def test_chapter_with_its_author(self):
        self.assertEqual(codes(dict(self.base, note="Clark's North Carolina Troops, the Fifty-second North Carolina chapter by Adjutant John H. Robinson (1901).")), [])

    def test_conditional_preface(self):
        self.assertEqual(codes(dict(self.base, note="Its preface says that where the sum of the regimental losses does not tally with the brigade totals, the difference is due to Guild's statement.")), [])

    def test_name_not_in_the_quote(self):
        self.assertEqual(codes(dict(self.base, note='The quote does not print Charles W. Squires; it is read from the report heading.')), [])

    def test_hedged_share_most(self):
        self.assertEqual(codes(dict(self.base, value={'weapons': [{'printed': 'excellent rifles, mostly Enfields', 'share': 'most'}]})), [])

    def test_value_note_with_anchors(self):
        self.assertEqual(codes(dict(self.base, value={'weapons': [{'printed': 'x', 'note': 'the men were assured that some day (the anchors)'}]})), [])


class Population(unittest.TestCase):
    def test_no_unwaived_hit_in_the_26_groups(self):
        bad = []
        for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence', '*.jsonl'))):
            if os.path.basename(f) == 'examples.jsonl':
                continue
            for line in open(f, encoding='utf-8'):
                if not line.strip():
                    continue
                o = json.loads(line)
                if o.get('type') != 'evidence':
                    continue
                good, _bad = RU.waivers(o)
                for c, m in Q.line_findings(o):
                    if c not in good:
                        bad.append((o['id'], c, m[:80]))
        self.assertEqual(bad, [], bad[:5])


if __name__ == '__main__':
    unittest.main()
