"""Tests of the FP6 probe lane rules of the kit evidence checker (tools/bt/kit_evidence_fp6p.py, hooked in kit_evidence_check.py): families that the control sample of FP6 found (G1 to G6) and the probe scripts
tools/bt/fp6_probe_<family>.py ran over the 26 groups. The defect fixtures are lines as origin/main-2hmypf (c024faa3) held them before the probe fixes (tests/governance/fixtures/fp6p_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp6p.py"""
import gc, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import fp5_probe_common as PC
import kit_evidence_fp6p as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp6p_defect_lines.json'), encoding='utf-8'))
FIX = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'fp6', 'fix')


def codes(found):
    return sorted({c for c, _m in found})


def findings(line, lines=None):
    try:
        src = K.get_source(line.get('source_id'), PC.declared())
    except Exception:
        src = None
    return Q.line_findings(line, src, None, None, lines if lines is not None else FX['group_rows'])


def other_lane_ids():
    """the ids that the fix lanes E1 to E3 own (fp6/fix/IDS-E*.json): their hits are listed in PROBE-HANDOVER.json and fixed there"""
    ids = set()
    for f in glob.glob(os.path.join(FIX, 'IDS-E*.json')):
        d = json.load(open(f, encoding='utf-8'))
        for k in ('confirmed_defect_ids', 'confirmed_borderline_ids', 'unreadable_ids'):
            ids |= set(d.get(k) or [])
    return ids


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, lines in FX['lines'].items():
            for line in lines:
                self.assertIn(code, codes(findings(line)), '%s %s' % (code, line['id']))

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP6P_WARNING_CODES else 'error')

    def test_total_label_claim_that_the_layer_prints_the_label_is_not_a_hit(self):
        line = json.loads(json.dumps(FX['lines']['FP6P_TOTAL_LABEL_PRINTED'][0]).replace('The OCR of this page lacks this row label;', 'The text layer prints the label Total for this row, apart from its figures, which it scrambles or drops;'))
        self.assertNotIn('FP6P_TOTAL_LABEL_PRINTED', codes(findings(line)))

    def test_most_labels_on_another_page_is_not_a_hit(self):
        line = dict(FX['lines']['FP6P_MOST_LABELS_PRINTED'][0], printed_page=345)
        self.assertNotIn('FP6P_MOST_LABELS_PRINTED', codes(findings(line)))

    def test_named_correction_is_not_a_hit(self):
        line = dict(FX['lines']['FP6P_CORRECTION_UNNAMED'][0])
        line['note'] = line['note'] + ' The text layer prints "Cajjtain" for "Captain" in the quote (scan p. 679).'
        self.assertNotIn('FP6P_CORRECTION_UNNAMED', codes(findings(line)))

    def test_sum_named_is_not_a_hit(self):
        line = dict(FX['lines']['FP6P_PRINTED_TOTAL_NOT_SUM'][0])
        row = line['value']['row']
        line['note'] = line['note'] + ' Where the print does not add: the printed total (%s) is not the sum of the regiment rows.' % ', '.join(str(x) for x in row if x is not None)
        self.assertNotIn('FP6P_PRINTED_TOTAL_NOT_SUM', codes(findings(line)))

    def test_ordinal_and_misprint_named_are_not_hits(self):
        line = json.loads(json.dumps(FX['lines']['FP6P_ORDINAL_DAMAGED_SILENT'][0]))
        first = line['quote'].split()[0]
        line['note'] = line['note'] + ' The text layer prints the ordinal as "%s".' % first
        self.assertNotIn('FP6P_ORDINAL_DAMAGED_SILENT', codes(findings(line)))
        line = json.loads(json.dumps(FX['lines']['FP6P_MISPRINT_TOKEN_SILENT'][1]))
        line['note'] = (line.get('note') or '') + ' The text layer prints "Lonffstreet" for "Longstreet" in the quote (read on the scan).'
        self.assertNotIn('FP6P_MISPRINT_TOKEN_SILENT', codes(findings(line)))

    def test_false_sentence_rewritten_is_not_a_hit(self):
        line = json.loads(json.dumps(FX['lines']['FP6P_FALSE_SENTENCE'][0]).replace('The succession is the evening of the final assault.', 'The succession is that of the final assault of 3 July.'))
        self.assertNotIn('FP6P_FALSE_SENTENCE', codes(findings(line)))


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_the_26_groups_outside_the_ids_of_the_other_lanes(self):
        skip = other_lane_ids()
        hits = []
        for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
            if os.path.basename(f).startswith('examples'):
                continue
            lines = {}
            with open(f, encoding='utf-8') as fh:
                for l in fh:
                    if l.strip():
                        o = json.loads(l)
                        lines[o['id']] = o
            for lid, o in lines.items():
                if o.get('type') != 'evidence' or lid in skip:
                    continue
                for c, _m in findings(o, lines):
                    hits.append((lid, c))
            K._SRC.clear()                              # one group at a time: the maps of the large volumes are gigabytes
            PC._SRC.clear()
            PC._RAW.clear()
            gc.collect()
        self.assertEqual(hits, [])


if __name__ == '__main__':
    unittest.main()
