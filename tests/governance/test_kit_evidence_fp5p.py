"""Tests of the FP5 probe lane rules of the kit evidence checker (tools/bt/kit_evidence_fp5p.py, hooked in kit_evidence_check.py): families that the control sample of FP5 found and the probe scripts
tools/bt/fp5_probe_<family>.py ran over the 26 groups. The defect fixtures are lines as origin/main-2hmypf (48b1fc57) held them before the probe fixes (tests/governance/fixtures/fp5p_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp5p.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import fp5_probe_common as PC
import kit_evidence_fp5p as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp5p_defect_lines.json'), encoding='utf-8'))
FIX = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'fp5', 'fix')


def codes(found):
    return sorted({c for c, _m in found})


class Light:
    """the text of a source that the registry does not hold (a source declared by a group): the checker passes the Source of the group; the test needs the raw text only"""
    kind = 'plain'
    P = None

    def __init__(self, raw):
        self.raw = raw


def findings(line):
    if line.get('type') == 'gap':
        return Q.gap_findings(line)
    try:
        src = K.get_source(line.get('source_id'))
    except Exception:
        raw = PC.raw_text(line)
        src = Light(raw) if raw is not None else None
    return Q.line_findings(line, src)


def other_lane_ids():
    """the ids that the fix lanes D1 to D3 own (fp5/fix/IDS-D*.json): their hits are listed in PROBE-HANDOVER.json and fixed there"""
    ids = set()
    for f in glob.glob(os.path.join(FIX, 'IDS-D*.json')):
        d = json.load(open(f, encoding='utf-8'))
        for k in ('confirmed_defect_ids', 'confirmed_borderline_ids', 'unreadable_ids'):
            ids |= set(d.get(k) or [])
    return ids


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, lines in FX['lines'].items():
            for line in lines:
                self.assertIn(code, codes(findings(line)), '%s %s' % (code, line['id']))

    def test_false_sentence_lines(self):
        for line in FX['false_sentences']:
            self.assertIn('FP5P_FALSE_SENTENCE', codes(findings(line)), line['id'])

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP5P_WARNING_CODES else 'error')

    def test_citation_outside_the_report(self):
        base = {'type': 'evidence', 'id': 'us-2c-1d:0900', 'source_id': 'OR27-1', 'value': {}, 'note': 'x'}
        self.assertEqual(codes(Q.line_findings(dict(base, note='the regiment report (Reynolds, OR27-1-R096 p. 417) says'))), ['FP5P_CITE_OUTSIDE_REPORT'])
        self.assertEqual(codes(Q.line_findings(dict(base, note='the regiment report (Reynolds, OR27-1-R096 pp. 413-418) says'))), ['FP5P_CITE_OUTSIDE_REPORT'])
        self.assertEqual(Q.line_findings(dict(base, note='the regiment report (Reynolds, OR27-1-R096 pp. 413-415) says')), [])
        self.assertEqual(Q.line_findings(dict(base, note='the table (OR27-1-R009 p. 157) lists')), [])       # a table of organization has interpolated bounds: no page is tested

    def test_sums(self):
        base = {'type': 'evidence', 'id': 'x:1', 'value': {}, 'note': 'x'}
        self.assertEqual(codes(Q.line_findings(dict(base, checks=['1+4+5+2 = 13 killed enlisted']))), ['FP5P_SUM_FALSE'])
        self.assertEqual(Q.line_findings(dict(base, checks=['1+4+5+2 = 12 killed enlisted'])), [])
        self.assertEqual(codes(Q.line_findings(dict(base, checks=['the figures add to 100 = 7+20+32+40']))), ['FP5P_SUM_FALSE'])
        self.assertEqual(Q.line_findings(dict(base, note='1 of the Staff row + 133 + 28 + 19 + 19 = 200')), [])
        row = {'row': [1, 12, 6, 52, None, 28, 99], 'row_columns': ['killed_officers', 'killed_enlisted', 'wounded_officers', 'wounded_enlisted', 'missing_officers', 'missing_enlisted', 'aggregate']}
        self.assertEqual(codes(Q.line_findings(dict(base, value=row, checks=['1+0+0+1 killed officers']))), ['FP5P_SUM_FALSE'])
        self.assertEqual(Q.line_findings(dict(base, value=row, checks=['1+0+0+0 killed officers'])), [])

    def test_not_held_volume(self):
        base = {'type': 'evidence', 'id': 'x:1', 'value': {}, 'note': 'x'}
        self.assertEqual(codes(Q.line_findings(dict(base, note="Ford's History of the Fifteenth Massachusetts (page heads; no scan of the volume is held) prints p. 283"))), ['FP5P_NOT_HELD_VOLUME_HELD'])
        self.assertEqual(Q.line_findings(dict(base, note="Bates, vol. 2 (no PDF of that volume is held), prints it; Ford's History prints another day")), [])
        self.assertEqual(Q.line_findings(dict(base, note="the figures of Clark vol. V are read on the text layer only (no scan of vol. V is held)")), [])
        self.assertEqual(codes(Q.line_findings(dict(base, note="the 38th North Carolina history is not in the volumes of Clark held"))), ['FP5P_FALSE_SENTENCE', 'FP5P_NOT_HELD_VOLUME_HELD'])

    def test_report_rank_and_division(self):
        line = FX['lines']['FP5P_REPORT_RANK'][0]
        fixed = json.loads(json.dumps(line).replace("Colonel Young's letter", "Captain Young's letter"))
        self.assertIn('FP5P_REPORT_RANK', codes(findings(line)))
        self.assertNotIn('FP5P_REPORT_RANK', codes(findings(fixed)))
        line = FX['lines']['FP5P_BRIGADE_OF_OTHER_DIVISION'][0]
        fixed = json.loads(json.dumps(line).replace('First Brigade of the Second Division', 'First Brigade of the First Division'))
        self.assertNotIn('FP5P_BRIGADE_OF_OTHER_DIVISION', codes(findings(fixed)))
        quoted = json.loads(json.dumps(line).replace('as the OCR prints it', "as the footnote prints it, 'the Third Brigade of the Second Division'"))
        self.assertEqual(codes(findings(quoted)).count('FP5P_BRIGADE_OF_OTHER_DIVISION'), 1)

    def test_row_label_claim_about_the_table_is_not_a_hit(self):
        line = json.loads(json.dumps(FX['lines']['FP5P_ROW_LABEL_PRINTED'][0]).replace('lacks this row label', 'lacks most row labels'))
        self.assertNotIn('FP5P_ROW_LABEL_PRINTED', codes(findings(line)))

    def test_gap_and_source_lines(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': "no scan of Ford is held"}), [])
        self.assertEqual(Q.gap_findings({'type': 'source', 'id': 'x:2', 'note': "no scan of Ford is held"}), [])


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_the_26_groups_outside_the_ids_of_the_other_lanes(self):
        skip = other_lane_ids()
        hits = []
        for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
            if os.path.basename(f).startswith('examples'):
                continue
            with open(f, encoding='utf-8') as fh:
                for l in fh:
                    if not l.strip():
                        continue
                    o = json.loads(l)
                    if o.get('type') not in ('evidence', 'gap') or o['id'] in skip:
                        continue
                    for c, _m in findings(o):
                        hits.append((o['id'], c))
        self.assertEqual(hits, [])


if __name__ == '__main__':
    unittest.main()
