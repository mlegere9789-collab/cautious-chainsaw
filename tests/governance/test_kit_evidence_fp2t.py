"""Tests of the FP3 lane T rules of the kit evidence checker (tools/bt/kit_evidence_fp2t.py, hooked in kit_evidence_check.py): FP3T_FALSE_SENTENCE, FP3T_NEG_DAY_CLAIM, FP3T_NO_DAY_BUT_PRINTED,
FP3T_ENGAGED_FROM_ROLLS, FP3T_SCOPE_NAMES_DAY, FP3T_MARKER_NOT_MONUMENT and FP3T_DATELINE_LAYER_13. The defect fixtures are lines of us-1c as the snapshot held them before the fixes
(tests/governance/fixtures/fp2t_defect_lines.json). Run: python3 -I tests/governance/test_kit_evidence_fp2t.py"""
import copy, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_lib as K
import kit_evidence_fp2t as Q
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2t_defect_lines.json'), encoding='utf-8'))
MINE = os.path.join(K.EV, 'us-1c.jsonl')


def codes(found):
    return sorted({c for c, _m in found})


def held():
    try:
        K.get_source('OR27-1')
        return True
    except Exception:
        return False


class Rules(unittest.TestCase):
    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.ADVISORY_CODES else 'error')

    def test_false_sentences_each_have_a_pre_fix_line(self):
        seen = set()
        for o in FX['false_sentences']:
            for rx, _why in Q.FALSE_SENTENCES:
                if rx.search(' '.join(Q._texts(o))):
                    seen.add(rx.pattern)
            self.assertIn('FP3T_FALSE_SENTENCE', codes(Q.line_findings(o)), o['id'])
        self.assertEqual(len(seen), len(Q.FALSE_SENTENCES))

    def test_one_sentence_fix_removes_the_hit(self):
        o = copy.deepcopy(FX['false_sentences'][2])                                   # us-1c:0272
        o['value']['note'] = o['value']['note'].replace('after the battle.', 'on Cemetery Hill after the retreat of 1 July.')
        self.assertNotIn('FP3T_FALSE_SENTENCE', codes(Q.line_findings(o)))

    def test_no_day_printed_and_scope_and_rolls_and_marker_and_dateline(self):
        self.assertEqual(codes(Q.line_findings(FX['no_day_printed'])), ['FP3T_NO_DAY_BUT_PRINTED'])
        self.assertEqual(codes(Q.line_findings(FX['engaged_rolls'])), ['FP3T_ENGAGED_FROM_ROLLS'])
        self.assertEqual(codes(Q.line_findings(FX['scope_day'])), ['FP3T_SCOPE_NAMES_DAY'])
        self.assertEqual(codes(Q.line_findings(FX['marker'])), ['FP3T_MARKER_NOT_MONUMENT'])
        for o in FX['dateline']:
            self.assertIn('FP3T_DATELINE_LAYER_13', codes(Q.line_findings(o)), o['id'])
        f = copy.deepcopy(FX['dateline'][0])
        f['as_of_basis'][0]['context'] = {'offset': 1143920, 'text': '1863. Colonel: I have the honor'}
        self.assertNotIn('FP3T_DATELINE_LAYER_13', codes(Q.line_findings(f)))

    @unittest.skipUnless(held(), 'OR27-1 text not held')
    def test_negative_day_claims_against_the_held_report(self):
        src = K.get_source('OR27-1')
        for o in FX['neg_day']:
            self.assertEqual(codes(Q.line_findings(o, src, o['offset'])).count('FP3T_NEG_DAY_CLAIM'), 1, o['id'])
        o = copy.deepcopy(FX['neg_day'][0])
        o['note'] = o['note'].replace('(the report names July 1 and June 30 earlier and no later day before the quote)', "(the opening sentence gives the scope as July 1, 2, and 3; no later day before the quote)")
        self.assertNotIn('FP3T_NEG_DAY_CLAIM', codes(Q.line_findings(o, src, o['offset'])))

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'the scope of this line names the day'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': 'a compilation from the rolls'}), [])


class LiveGroups(unittest.TestCase):
    def test_no_hit_of_an_error_code_in_the_lines_of_lane_t(self):
        hits = []
        for l in open(MINE, encoding='utf-8'):
            o = json.loads(l)
            if o.get('type') != 'evidence' or int(o['id'].split(':')[1]) >= 400:
                continue
            for c, _m in Q.line_findings(o):
                hits.append((o['id'], c))
        self.assertEqual([h for h in hits if h[1] not in Q.ADVISORY_CODES], [])
        self.assertEqual(hits, [])

    def test_hits_elsewhere_are_only_the_warning_codes(self):
        for f in glob.glob(os.path.join(K.EV, '*.jsonl')):
            for l in open(f, encoding='utf-8'):
                if not l.startswith('{"type":"evidence"') and not l.startswith('{"type": "evidence"'):
                    continue
                o = json.loads(l)
                if os.path.basename(f) == 'us-1c.jsonl' and int(o['id'].split(':')[1]) < 400:
                    continue
                for c, _m in Q.line_findings(o):
                    self.assertIn(c, Q.ADVISORY_CODES, o['id'])


if __name__ == '__main__':
    unittest.main()
