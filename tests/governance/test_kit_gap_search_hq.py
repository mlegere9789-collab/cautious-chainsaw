"""Gap search of the army-hq group (gaps 0055-0068, 0046) and of the own-population rules of us-2c-2d3d: what the record and the gap lines hold.
Run: python3 -I tests/governance/test_kit_gap_search_hq.py"""
import gzip, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_gap_precision as GP
import kit_gap_search2 as S

EV = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'evidence')


def gaps(group):
    out = {}
    with open(os.path.join(EV, group + '.jsonl'), encoding='utf-8') as f:
        for raw in f:
            if raw.strip():
                o = json.loads(raw)
                if o.get('type') == 'gap':
                    out[o['id']] = o
    return out


def record():
    with gzip.open(S.RECORD, 'rt', encoding='utf-8') as f:
        return json.load(f)


class ArmyHq(unittest.TestCase):
    def test_every_gap_carries_a_valid_precision_record_and_is_strict(self):
        rec = record()
        self.assertIn('army-hq', GP.STRICT_GROUPS)
        for gid, g in gaps('army-hq').items():
            self.assertTrue(GP.has_precision(g), gid)
            self.assertEqual(GP.precision_findings(g, rec), [], gid)
            self.assertTrue(GP.error_level('army-hq', g), gid)

    def test_dress_gaps_of_units_with_lines_are_per_field_and_carry_records(self):
        gs = gaps('army-hq')
        per = [g for gid, g in gs.items() if '0155' <= gid.split(':')[1] <= '0164']
        self.assertEqual(len(per), 10)
        rec = record()
        for g in per:
            self.assertNotEqual(g['kit_field'], '*')
            self.assertTrue(GP.has_precision(g), g['id'])
            self.assertEqual(GP.precision_findings(g, rec), [], g['id'])
            self.assertTrue(set(g['scope']['precision']['set_aside']) <= {'X3_ENTRY_HQ3', 'X2_FAR_HQ3'}, g['id'])
            self.assertNotIn('carries no search record of its own', g['note'])

    def test_the_rules_of_the_three_bodies_are_accepted_with_samples_of_400(self):
        rules = record()['precision']['rules']
        for rid in ('X3_ENTRY_HQ3', 'X2_FAR_HQ3'):
            self.assertEqual(GP.rule_findings(rid, rules.get(rid)), [], rid)
            self.assertGreaterEqual(rules[rid]['sample'], 400)
            self.assertIn(rid, S.RULES)

    def test_the_sash_gap_no_longer_lists_the_bodies_with_a_sash_line(self):
        g = gaps('army-hq')['army-hq:0161']
        self.assertEqual(g['unit_ids'], ['US.SUP.TEAMSTER'])

    def test_the_roster_gap_carries_a_record_and_its_musician_rules_are_accepted(self):
        g = gaps('army-hq')['army-hq:0046']
        self.assertTrue(GP.has_precision(g))
        self.assertEqual(sorted(g['unit_ids']), ['US.SUP.MUSICIAN', 'cs-anv-others-generic'])      # DEC-RECON-ROSTER-1: the kit record CS.OTHERS is the placeholder unit cs-anv-others-generic of the roster
        self.assertNotIn('were not read', g['note'])
        rec = record()
        self.assertEqual(GP.precision_findings(g, rec), [])
        rules = rec['precision']['rules']
        used = set(g['scope']['precision']['set_aside'])
        self.assertEqual(used, {'X3_ENTRY_MUS', 'X2_NOUNIT_MUS', 'X2_NOORG_MUS', 'X2_NOANCHOR_MUS'})
        for rid in used:
            self.assertEqual(GP.rule_findings(rid, rules.get(rid)), [], rid)
            self.assertGreaterEqual(rules[rid]['sample'], 400)
            self.assertIn(rid, S.RULES)
        self.assertGreaterEqual(g['scope']['precision']['read'], 2800)

    def test_the_phrase_rules_are_accepted(self):
        rules = record()['precision']['rules']
        for rid in ('X2_PHRASE', 'X6_SELF'):
            self.assertEqual(GP.rule_findings(rid, rules.get(rid)), [], rid)
            self.assertIn(rid, S.RULES)


class Own2c2d3d(unittest.TestCase):
    def test_the_own_population_rules_are_accepted_and_used(self):
        rec = record()
        rules = rec['precision']['rules']
        for rid in ('X1_ARM_2C', 'X2_SCOPE_2C', 'X2_ITEM_2C'):
            self.assertEqual(GP.rule_findings(rid, rules.get(rid)), [], rid)
            self.assertGreaterEqual(rules[rid]['sample'], 369)
        for gid, g in gaps('us-2c-2d3d').items():
            if GP.has_precision(g):
                self.assertEqual(GP.precision_findings(g, rec), [], gid)
                self.assertTrue(set(g['scope']['precision']['set_aside']) <= {'X1_ARM_2C', 'X2_SCOPE_2C', 'X2_ITEM_2C'}, gid)


if __name__ == '__main__':
    unittest.main()
