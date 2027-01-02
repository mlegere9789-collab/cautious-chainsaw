"""R22: the presence status of the units of the epilogue (tools/bt/check_kit.py presence_allows). A unit whose presence status is present_at_dedication_1863_11 lists the days it is present on;
the generator refuses it on every other day and the validator fails a manifest of it on every other day; the units of the battle and the absent units behave as before.
    python3 -I tests/governance/test_kit_epilogue_presence.py
The kit data holds no such unit yet (its units are all of the two armies): the tests build one in a copy of the loaded kit, and plant the defects that must be caught."""
import copy, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import check_kit as CK  # noqa: E402

DAYS = ['1863-11-18', '1863-11-19']


def kit_with_epilogue_unit(status=None, dates=None):
    kit = CK.get_kit(); k2 = copy.copy(kit); k2.units = dict(kit.units)
    u = copy.deepcopy(kit.units['US.2WI']); u['id'] = 'EPI.TEST'; u['name'] = 'a unit of the epilogue (test fixture)'; u['presence'] = {'status': status or CK.EPILOGUE_PRESENCE, 'dates': DAYS if dates is None else dates, 'note': 'fixture'}
    k2.units['EPI.TEST'] = u
    return k2, u


class Presence(unittest.TestCase):
    def test_the_status_is_named_and_the_helper_is_exact(self):
        self.assertEqual(CK.EPILOGUE_PRESENCE, 'present_at_dedication_1863_11')
        k, u = kit_with_epilogue_unit()
        self.assertTrue(CK.presence_allows(u, '1863-11-19')); self.assertTrue(CK.presence_allows(u, '1863-11-18'))
        for d in ('1863-07-02', '1863-11-17', '1863-11-20', ''): self.assertFalse(CK.presence_allows(u, d), d)
        self.assertTrue(CK.presence_allows(k.units['US.2WI'], '1863-07-02')); self.assertFalse(CK.presence_allows(k.units['US.5NY_INF'], '1863-07-02'))

    def test_the_generator_refuses_the_epilogue_unit_on_a_day_of_the_battle_and_accepts_it_on_the_days_it_lists(self):
        k, _ = kit_with_epilogue_unit()
        with self.assertRaises(ValueError): CK.manifest_for('S-1', 'EPI.TEST', 1863, kit=k)                 # the default day is 2 July
        with self.assertRaises(ValueError): CK.manifest_for('S-1', 'EPI.TEST', 1863, date='1863-07-03', kit=k)
        for d in DAYS: self.assertEqual(CK.manifest_for('S-1', 'EPI.TEST', 1863, date=d, kit=k)['date'], d)

    def test_the_validator_fails_a_manifest_of_it_on_a_day_of_the_battle_and_not_on_the_days_it_lists_for_presence(self):
        k, _ = kit_with_epilogue_unit()
        codes = lambda date: {f['code'] for f in CK.validate_manifest(CK.mk(k, 'EPI.TEST', date=date), kit=k) if f['severity'] == 'FAIL'}
        self.assertIn('PRESENCE_ABSENT_UNIT', codes('1863-07-02')); self.assertIn('PRESENCE_ABSENT_UNIT', codes('1863-11-20'))
        for d in DAYS: self.assertNotIn('PRESENCE_ABSENT_UNIT', codes(d))

    def test_a_unit_that_lists_no_day_is_present_on_none(self):
        k, u = kit_with_epilogue_unit(dates=[])
        for d in DAYS + ['1863-07-02']: self.assertFalse(CK.presence_allows(u, d))

    def test_an_absent_unit_is_still_refused_on_the_days_of_the_epilogue(self):
        k = CK.get_kit()
        for d in DAYS + ['1863-07-02']:
            with self.assertRaises(ValueError): CK.manifest_for('S-1', 'US.5NY_INF', 1863, date=d, kit=k)
            self.assertIn('PRESENCE_ABSENT_UNIT', {f['code'] for f in CK.validate_manifest(CK.mk(k, 'US.5NY_INF', date=d), kit=k)})

    def test_the_units_of_the_battle_are_unchanged(self):
        k = CK.get_kit(); a = CK.manifest_for('S-0001', 'US.2WI', 1863); b = CK.manifest_for('S-0001', 'US.2WI', 1863, date='1863-07-02')
        self.assertEqual(a, b); self.assertFalse([f for f in CK.validate_manifest(a, kit=k) if f['severity'] == 'FAIL'])

    def test_a_unit_of_a_status_nobody_knows_is_refused(self):
        k, u = kit_with_epilogue_unit(status='present_at_dedication_1863_12')
        for d in DAYS: self.assertFalse(CK.presence_allows(u, d))

    def test_the_battle_date_scans_skip_it(self):   # the loops of the population test and the date scan keep `status == present_at_gettysburg`
        import inspect; src = inspect.getsource(CK.population_test); self.assertIn('present_at_gettysburg', src)


if __name__ == '__main__':
    unittest.main(verbosity=2)
