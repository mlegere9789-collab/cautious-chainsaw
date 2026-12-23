"""Tests of the FP2 fix lane Q rules of the kit evidence checker (tools/bt/kit_evidence_fp2q.py, hooked in kit_evidence_check.py): four families that the FP2 re-read confirmed in
us-2c-1d, us-2c-2d3d, us-3c-1d and us-3c-2d. The defect fixtures are lines as origin/main-2hmypf (50236b68) held them before the fixes (tests/governance/fixtures/fp2q_defect_lines.json).
Run: python3 -I tests/governance/test_kit_evidence_fp2q.py"""
import glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp2q as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

F = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp2q_defect_lines.json'), encoding='utf-8'))['lines']
MINE = ('us-2c-1d', 'us-2c-2d3d', 'us-3c-1d', 'us-3c-2d')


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
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP2Q_WARNING_CODES else 'error')

    def test_gap_lines_are_not_read(self):
        self.assertEqual(Q.line_findings({'type': 'gap', 'id': 'x:1', 'note': 'a double dagger captured or missing'}), [])


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_any_group(self):
        hits = []
        for f in glob.glob(os.path.join(K.EV, '*.jsonl')):
            if os.path.basename(f).startswith('examples'):
                continue
            for l in open(f, encoding='utf-8'):
                if l.startswith('{"type":"evidence"') or l.startswith('{"type": "evidence"'):
                    o = json.loads(l)
                    for c, _m in Q.line_findings(o):
                        hits.append((o['id'], c))
        self.assertEqual(hits, [])


if __name__ == '__main__':
    unittest.main()
