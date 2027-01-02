"""Tests of the FP7 probe lane P rules of the kit evidence checker (tools/bt/kit_evidence_fp7p.py, hooked in kit_evidence_check.py): the tier overclaims of FP7a (a unit named by an officer's name or by a
heading that no anchor carries) and the waiver texts that say what the plan calls a unit. The defect fixtures are lines as origin/main-2hmypf (de641a7e) held them before the lane P fixes
(tests/governance/fixtures/fp7p_defect_lines.json); the controls are lines the rules must not flag.
Run: python3 -I tests/governance/test_kit_evidence_fp7p.py"""
import gc, glob, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_evidence_fp7p as Q
import kit_evidence_lib as K
import kit_evidence_rules as RU

FX = json.load(open(os.path.join(ROOT, 'tests', 'governance', 'fixtures', 'fp7p_defect_lines.json'), encoding='utf-8'))
FIX = os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'horde', 'ws-kit', 'fp7', 'fix')

# The fixture lines are kept as they were before the fixes, with the unit ids of that day. The roster merge (DEC-RECON-ROSTER-1) re-keyed the kit records that are units of the roster
# (tools/bt/roster_rekey_evidence.py); the rule reads the plan's record of the unit through the id, so each fixture line names the unit by its id today. Only the unit id token is mapped.
import roster_rekey_evidence as _RK
_REKEY = _RK.mapping()
for _grp in ('lines', 'controls'):
    for _ls in FX.get(_grp, {}).values():
        for _l in _ls:
            if _l.get('unit_id') in _REKEY:
                _l['unit_id'] = _REKEY[_l['unit_id']]


def codes(found):
    return sorted({c for c, _m in found})


def lane_f_ids():
    """the ids that the fix lanes F1 to F3 own (fp7/fix/IDS-F*.json): their hits are listed in PROBE-TIER-HANDOVER.json and fixed there"""
    ids = set()
    for f in glob.glob(os.path.join(FIX, 'IDS-F*.json')):
        d = json.load(open(f, encoding='utf-8'))
        for k in ('confirmed_defect_ids', 'confirmed_borderline_ids', 'unreadable_ids'):
            ids |= set(d.get(k) or [])
    return ids


class FixtureHits(unittest.TestCase):
    def test_each_pre_fix_line_is_a_hit_of_its_rule(self):
        for code, lines in FX['lines'].items():
            for line in lines:
                self.assertIn(code, codes(Q.line_findings(line)), '%s %s' % (code, line['id']))

    def test_contract_and_levels(self):
        for c in Q.CODES:
            self.assertIn(c, dict(K.ERRORS))
            self.assertIn(c, RU.RULE_CODES)
            self.assertEqual(RU.level(c), 'warning' if c in Q.FP7P_WARNING_CODES else 'error')

    def test_controls_are_no_hit(self):
        for group, lines in FX['controls'].items():
            for line in lines:
                got = [c for c in codes(Q.line_findings(line)) if c in Q.CODES]
                self.assertEqual(got, [], '%s %s' % (group, line['id']))

    def test_inferred_line_is_no_hit(self):
        for code in ('FP7P_REPORT_UNIT_UNDESIGNATED', 'FP7P_ORGROW_MAN_ONLY'):
            for line in FX['lines'][code]:
                self.assertEqual(codes(Q.line_findings(dict(line, tier='inferred'))), [], line['id'])

    def test_heading_anchor_makes_a_report_line_no_hit(self):
        line = json.loads(json.dumps([x for x in FX['lines']['FP7P_REPORT_UNIT_UNDESIGNATED'] if x['id'] == 'us-art-corps:0204'][0]))
        line['anchor'] = line['anchor'] + [{'text': 'Beport of Lieut. Benjam,in Freeborn, Battery E, First Rhode island Light Artillery.', 'offset': 2067218}]
        self.assertNotIn('FP7P_REPORT_UNIT_UNDESIGNATED', codes(Q.line_findings(line)))

    def test_designation_in_the_quote_makes_an_org_row_no_hit(self):
        line = json.loads(json.dumps(FX['lines']['FP7P_ORGROW_MAN_ONLY'][2]))
        line['quote'] = '6th United States: ' + line['quote']
        self.assertNotIn('FP7P_ORGROW_MAN_ONLY', codes(Q.line_findings(line)))

    def test_true_waiver_text_is_no_hit(self):
        line = json.loads(json.dumps(FX['lines']['FP7P_WAIVER_PLAN_NAME'][0]))
        line['waive_rules']['TIER_UNIT'] = "the quote prints the unit's own heading; the plan's name of the unit is 'Pioneers and engineers'"
        self.assertNotIn('FP7P_WAIVER_PLAN_NAME', codes(Q.line_findings(line)))
        line['waive_rules']['TIER_UNIT'] = "the plan's short name 'Engineer Brigade' has no further token to match"
        self.assertIn('FP7P_WAIVER_PLAN_NAME', codes(Q.line_findings(line)))


class LiveGroups(unittest.TestCase):
    def test_no_hit_in_the_26_groups_outside_the_ids_of_lane_f(self):
        skip = lane_f_ids()
        hits = []
        for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
            if os.path.basename(f).startswith('examples'):
                continue
            with open(f, encoding='utf-8') as fh:
                for l in fh:
                    if l.strip():
                        o = json.loads(l)
                        if o.get('type') == 'evidence' and o['id'] not in skip:
                            hits += [(o['id'], c) for c, _m in Q.line_findings(o)]
            gc.collect()
        self.assertEqual(hits, [])

    def test_the_two_ids_of_lane_f1_are_the_only_hits(self):
        hits = []
        for f in sorted(glob.glob(os.path.join(K.EV, '*.jsonl'))):
            if os.path.basename(f).startswith('examples'):
                continue
            with open(f, encoding='utf-8') as fh:
                for l in fh:
                    if l.strip():
                        o = json.loads(l)
                        if o.get('type') == 'evidence':
                            hits += [(o['id'], c) for c, _m in Q.line_findings(o)]
        allowed = {('us-art-corps:0151', 'FP7P_REPORT_UNIT_UNDESIGNATED'), ('us-art-corps:0205', 'FP7P_REPORT_UNIT_UNDESIGNATED')}
        self.assertTrue(set(hits) <= allowed, hits)


if __name__ == '__main__':
    unittest.main()
