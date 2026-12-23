"""Tests of the FP3 fix lane W rules of the kit evidence checker (tools/bt/kit_evidence_fp2w.py, hooked in kit_evidence_check.py): families that the second readers of FP3 confirmed in us-2c-1d and us-3c-1d.
The defect fixtures are lines as origin/main-2hmypf (bce5329c) held them before the fixes (tests/governance/fixtures/fp2w_defect_lines.json). Run: python3 -I tests/governance/test_kit_evidence_fp2w.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2w as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2w_defect_lines.json'), encoding='utf-8'))
MINE = ('us-2c-1d', 'us-3c-1d')


def codes(found):
    return sorted({c for c, _m in found})


def evidence_lines(group):
    out = {}
    for l in open(os.path.join(K.EV, group + '.jsonl'), encoding='utf-8'):
        if l.startswith('{"type":"evidence"') or l.startswith('{"type": "evidence"'):
            o = json.loads(l)
            out[o['id']] = o
    return out


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, line in FX['lines'].items():
            self.assertIn(code, codes(Q.line_findings(line)), code)

    def test_pre_fix_supersession_is_a_hit(self):
        old, new = FX['supersede']['old'], FX['supersede']['new']
        self.assertEqual(codes(Q.line_findings(new, {old['id']: old, new['id']: new})), ['FP3W_SUPERSEDE_OTHER_EVENT'])

    def test_each_false_sentence_of_the_table_has_a_pre_fix_line(self):
        for line in FX['false_sentences']:
            self.assertIn('FP3W_FALSE_SENTENCE', codes(Q.line_findings(line)), line['id'])
        hit = set()
        for line in FX['false_sentences']:
            t = ' '.join(Q._texts(line))
            hit |= {i for i, (rx, _w) in enumerate(Q.FALSE_SENTENCES) if rx.search(t)}
        self.assertEqual(hit, set(range(len(Q.FALSE_SENTENCES))))

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP3W_WARNING_CODES else 'error')

    def test_gap_and_source_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': '(a 1900 volume)'}), [])
        self.assertEqual(Q.line_findings({'type': 'source', 'id': 'x:2', 'note': '(a 1900 volume)'}), [])


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_the_two_groups(self):
        hits = []
        for g in MINE:
            lines = evidence_lines(g)
            for o in lines.values():
                for c, _m in Q.line_findings(o, lines):
                    hits.append((o['id'], c))
        self.assertEqual(hits, [])

    def test_hits_outside_are_only_the_warning_codes(self):
        for f in glob.glob(os.path.join(K.EV, '*.jsonl')):
            g = os.path.basename(f)[:-6]
            if g in MINE:
                continue
            lines = evidence_lines(g)
            for o in lines.values():
                for c, _m in Q.line_findings(o, lines):
                    self.assertIn(c, Q.FP3W_WARNING_CODES, o['id'])


if __name__ == '__main__':
    unittest.main()
