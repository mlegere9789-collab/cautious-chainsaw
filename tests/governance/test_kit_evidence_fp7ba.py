"""Tests of the FP7b fix lane A rules of the kit evidence checker (tools/bt/kit_evidence_fp7ba.py, hooked in kit_evidence_check.py): families that the second readers of FP7b confirmed in us-11c, army-hq,
us-12c, us-1c and us-5c. The defect fixtures are lines as origin/main-2hmypf (c6c4ef9b) held them before the fixes (tests/governance/fixtures/fp7ba_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp7ba.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp7ba as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp7ba_defect_lines.json'), encoding='utf-8'))
MINE = ('us-11c', 'army-hq', 'us-12c', 'us-1c', 'us-5c')
# the lines of groups of other lanes that hold a hit of a warning rule (fp7b/fix/FAMILIES-OTHER-A.json)
OTHER_HITS = {('cs-art-1c:0125', 'FP7BA_LAYER_DASH_HYPHEN'), ('us-6c:0166', 'FP7BA_LAYER_DASH_HYPHEN'), ('us-2c-1d:0090', 'FP7BA_ONLY_HEADING_FIRST_SENTENCE')}


def codes(found):
    return sorted({c for c, _m in found})


class Src:
    def __init__(self, raw):
        self.raw = raw


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_false_sentence_line_is_a_hit(self):
        for line in FX['false_sentences']:
            self.assertIn('FP7BA_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        for rx, _why in Q.FALSE_SENTENCES:
            self.assertTrue(any(rx.search(' '.join(Q._texts(line))) for line in FX['false_sentences']), rx.pattern)

    def test_only_heading_lines_are_hits(self):
        for line in FX['only_heading']:
            self.assertIn('FP7BA_ONLY_HEADING_FIRST_SENTENCE', codes(Q.line_findings(line)), line['id'])

    def test_a_heading_anchor_is_no_hit(self):
        line = json.loads(json.dumps(FX['only_heading'][0]))
        line['anchor'] = [a for a in line['anchor'] if 'this regiment (' not in a['text']]
        self.assertNotIn('FP7BA_ONLY_HEADING_FIRST_SENTENCE', codes(Q.line_findings(line)))

    def test_dash_line_is_a_hit_with_the_layer_and_none_without_it(self):
        d = FX['dash']
        self.assertEqual(codes(Q.line_findings(d['line'], Src(d['raw']), d['start'], d['end'])), ['FP7BA_LAYER_DASH_HYPHEN'])
        self.assertEqual(codes(Q.line_findings(d['line'])), [])
        self.assertIn('\u2014', d['raw'])

    def test_a_layer_hyphen_is_no_hit(self):
        d = FX['dash']
        raw = d['raw'].replace('\u2014', '-')
        self.assertEqual(codes(Q.line_findings(d['line'], Src(raw), d['start'], d['end'])), [])

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP7BA_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'the history names no later change of dress.'}), [])


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_the_five_groups_and_none_of_the_error_rule_anywhere(self):
        hits = []
        for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
            if os.path.basename(f).startswith('examples'):
                continue
            group = os.path.basename(f)[:-6]
            with open(f, encoding='utf-8') as fh:
                for l in fh:
                    if l.startswith('{"type":"evidence"') or l.startswith('{"type": "evidence"'):
                        o = json.loads(l)
                        for c, _m in Q.line_findings(o):
                            if group in MINE or c not in Q.FP7BA_WARNING_CODES or (o['id'], c) not in OTHER_HITS:
                                hits.append((o['id'], c))
        self.assertEqual(hits, [])


if __name__ == '__main__':
    unittest.main()
