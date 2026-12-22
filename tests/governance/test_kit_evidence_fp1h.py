"""Tests of the FP1 fix lane H rules of the kit evidence checker (tools/bt/kit_evidence_fp1h.py, hooked in kit_evidence_check.py): seven families that the full-population read of FP1 confirmed in
cs-heth, cs-hood, cs-johnson, cs-mclaws, cs-pender, cs-pickett and cs-rodes. The defect fixtures are lines as origin/main-2hmypf (4359b932) held them before the fixes
(tests/governance/fixtures/fp1h_defect_lines.json). Run: python3 -I tests/governance/test_kit_evidence_fp1h.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp1h as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp1h_defect_lines.json'), encoding='utf-8'))['lines']
MINE = ('cs-heth', 'cs-hood', 'cs-johnson', 'cs-mclaws', 'cs-pender', 'cs-pickett', 'cs-rodes')


def codes(found):
    return sorted({c for c, _m in found})


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, line in F.items():
            self.assertIn(code, codes(Q.line_findings(line)), code)

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP1H_WARNING_CODES else 'error')

    def test_gap_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'Willoughby Run'}), [])


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_the_seven_groups(self):
        hits = []
        for g in MINE:
            for l in open(os.path.join(K.EV, g + '.jsonl'), encoding='utf-8'):
                if l.startswith('{"type":"evidence"'):
                    o = json.loads(l)
                    for c, _m in Q.line_findings(o):
                        hits.append((o['id'], c))
        self.assertEqual(hits, [])

    def test_hits_outside_are_only_the_warning_codes(self):
        for f in glob.glob(os.path.join(K.EV, '*.jsonl')):
            if os.path.basename(f)[:-6] in MINE:
                continue
            for l in open(f, encoding='utf-8'):
                if l.startswith('{"type":"evidence"'):
                    for c, _m in Q.line_findings(json.loads(l)):
                        self.assertIn(c, Q.FP1H_WARNING_CODES)


if __name__ == '__main__':
    unittest.main()
