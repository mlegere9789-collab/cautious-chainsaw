"""Tests of the precision search for the Confederate gap groups (tools/bt/kit_gap_search_cs.py) and of the error level of GAP_SEARCH_ALL_SOURCES for the cs-* groups (tools/bt/kit_gap_precision.py).
Run: python3 -I tests/governance/test_kit_gap_search_cs.py"""
import os, re, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import kit_gap_search_cs as C
import kit_gap_search2 as S
import kit_gap_precision as GP


def setUpModule():
    C.install()


def tearDownModule():
    C.uninstall()


class Designations(unittest.TestCase):
    def test_printed_forms_of_the_confederate_states(self):
        for tx, want in [('the Twenty-sixth North Carolina', (26, 'north carolina')), ('26th N. C. Troops', (26, 'north carolina')), ('the 18th Va.', (18, 'virginia')), ('3d S. C. Battalion', (3, 'south carolina')),
                         ('Fifteenth Alabama', (15, 'alabama')), ('1st Texas', (1, 'texas')), ('the 17th Miss.', (17, 'mississippi')), ('Twenty-first Georgia', (21, 'georgia')),
                         ('2d La.', (2, 'louisiana')), ('14th Tenn.', (14, 'tennessee')), ('1st Fla.', (1, 'florida')), ('3rd Ark.', (3, 'arkansas'))]:
            got = S.scan_designations(tx)
            self.assertTrue(got, tx)
            self.assertEqual((got[0][0], got[0][1]), want, tx)

    def test_the_union_states_are_still_read(self):
        got = S.scan_designations('the 20th Maine and the 1st West Virginia')
        self.assertEqual([(g[0], g[1]) for g in got], [(20, 'maine'), (1, 'west virginia')])

    def test_designations_of_the_units(self):
        units = C.G1.all_units()
        self.assertEqual(C.entry_designations(units['cs-1c-pickett-garnett-8va']), [(8, 'virginia')])
        self.assertIn((12, 'virginia'), C.entry_designations(units['cs-cav-jones-12va']))
        self.assertIn((2, 'georgia'), C.entry_designations(units['cs-3c-anderson-wright-2gabn']))
        self.assertIn((1, 'maryland'), C.entry_designations(units['cs-2c-johnson-andrews-1mdbattery']))      # DEC-RECON-ROSTER-2: the 1st Maryland Battery is a unit of the roster (kit record CS.ART.1st_Md)


class Battalions(unittest.TestCase):
    def setUp(self):
        self.specs, self.units = S.specs_for(['cs-mclaws'])

    def test_a_battalion_and_a_regiment_of_the_number_are_two_bodies(self):
        bn = self.specs['cs-1c-mclaws-kershaw-3scbn']
        reg = self.specs['cs-1c-mclaws-kershaw-3sc'] if 'cs-1c-mclaws-kershaw-3sc' in self.specs else None
        t = 'The 3rd South Carolina Battalion was in line; the 3rd South Carolina was behind.'
        res = [S.classify_designation(bn, t, n, st, s, e)[0] for n, st, s, e in S.scan_designations(t)]
        self.assertEqual(res, ['accept', 'X1_ARM'])
        if reg is not None:
            res = [S.classify_designation(reg, t, n, st, s, e)[0] for n, st, s, e in S.scan_designations(t)]
            self.assertEqual(res, ['X1_ARM', 'accept'])


class Gaps(unittest.TestCase):
    def test_the_gaps_of_the_confederate_groups_hold_only_confederate_units(self):
        units = C.G1.all_units()
        gaps = C.cs_gaps()
        self.assertTrue(gaps)
        for g in gaps:
            for u in g['units']:
                self.assertTrue(C.is_cs_unit(u, units), (g['id'], u))
            self.assertTrue(g['group'].startswith('cs-') or g['group'] == 'army-hq')

    def test_the_mixed_gaps_of_army_hq_keep_their_confederate_units(self):
        gaps = {g['id']: g for g in C.cs_gaps(['army-hq'])}
        self.assertIn('army-hq:0059', gaps)
        self.assertTrue(all(u.startswith('default.confederate') or u.startswith('CS.') or u.startswith('cs-') for u in gaps['army-hq:0059']['units']))


class Forms(unittest.TestCase):
    def test_batteries_are_found_by_nickname_and_by_commander(self):
        rx = re.compile('|'.join(C.EXTRA_CS['CS.ART.Troup_GA']), re.I)
        self.assertTrue(rx.search('the Troup Artillery'))
        self.assertTrue(rx.search('Troup (Ga.) Battery'))
        self.assertFalse(rx.search('the Troup of horse'))
        self.assertEqual(C.BATTERY_SURS['CS.ART.Troup_GA'], ['Carlton'])          # the commander is read through the name path, which asks for the unit's context
        self.assertEqual(S.scan_names("Carlton's (Georgia) battery", S.name_regex({'Carlton'})), [('Carlton', 0, 7, 'battery')])
        self.assertEqual(S.scan_names('Woolfolk"s  battery', S.name_regex({'Woolfolk'})), [('Woolfolk', 0, 8, 'battery')])

    def test_every_battery_of_the_gaps_has_a_printed_form(self):
        specs, _units = S.specs_for(None)
        for uid, sp in specs.items():
            if sp['kind'] == 'battery':
                self.assertTrue(uid in C.EXTRA_CS or C.BATTERY_SURS.get(uid), uid)


class ErrorLevel(unittest.TestCase):
    def test_a_dispositioned_gap_of_a_confederate_group_is_an_error_level_gap(self):
        gap = {'type': 'gap', 'result': 'not_found', 'scope': {'precision': {'engine': 'precision-1'}}}
        self.assertTrue(GP.error_level('cs-zz', gap))                 # a Confederate group that is not in STRICT_GROUPS: an error only for a gap with a precision record
        self.assertTrue(GP.error_level('us-1c', gap))
        plain = {'type': 'gap', 'result': 'not_found', 'scope': {}}
        self.assertFalse(GP.error_level('cs-zz', plain))
        self.assertFalse(GP.error_level('cs-zz', {'type': 'gap', 'result': 'ocr_unreadable', 'scope': {}}))
        for g in ('cs-art-3c', 'cs-art-2c', 'cs-pickett', 'cs-hood', 'cs-pender', 'cs-early', 'cs-heth', 'cs-anderson', 'cs-mclaws'):
            self.assertTrue(GP.error_level(g, plain), g)
        before = GP.STRICT_GROUPS
        GP.STRICT_GROUPS = ('cs-zz',)
        try:
            self.assertTrue(GP.error_level('cs-zz', plain))
            self.assertFalse(GP.error_level('cs-zz', {'type': 'gap', 'result': 'ocr_unreadable', 'scope': {}}))
            self.assertFalse(GP.error_level('cs-hood', plain))
        finally:
            GP.STRICT_GROUPS = before


if __name__ == '__main__':
    unittest.main()
