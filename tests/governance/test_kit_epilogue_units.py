"""R22 phase B (DEC-R22-EPILOGUE-KIT-1): the units and items of the epilogue kit (kit/epilogue_kit.json, built by tools/bt/build_epilogue_kit.py).
    python3 -I tests/governance/test_kit_epilogue_units.py
Checks: the file is what the builder writes and every quotation is re-found in its held text; the civilian army value is handled (a civilian never carries an item of an army, a soldier never a civilian-only item: planted defects
are caught); every unit validates on both scene days for every rank and is refused on a day of the battle; every item carries a window, a validity tier and a basis; nothing is 'documented'; an item without a source is
plausible-procedural, marked, with a register entry; the scene's dress classes name kit units that exist; the arrival checker's epilogue presence begins at the gather time."""
import copy, json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bt'))
import check_kit as CK  # noqa: E402
import build_epilogue_kit as BK  # noqa: E402
import check_arrivals as CA  # noqa: E402

DAYS = ['1863-11-18', '1863-11-19']
RANKS = ['private', 'corporal', 'sergeant', 'first sergeant', 'lieutenant', 'captain', 'field officer', 'general']
KIT = CK.get_kit()
EPI = sorted(u for u, v in KIT.units.items() if v.get('scope') == 'epilogue')
DOC = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'epilogue_kit.json'), encoding='utf-8'))
SCENE = json.load(open(os.path.join(ROOT, 'docs', 'battle-theatre', 'app', 'data', 'epilogue-scene.json'), encoding='utf-8'))


def fails(m, kit=KIT):
    return {f['code'] for f in CK.validate_manifest(m, kit=kit) if f['severity'] == 'FAIL'}


class Build(unittest.TestCase):
    def test_the_file_is_what_the_builder_writes_and_the_quotations_are_found(self):
        self.assertEqual(open(BK.OUT, encoding='utf-8', newline='').read(), BK.dumps(BK.build()))
        if os.path.isdir(BK.TMP):
            self.assertEqual(BK.locate(DOC), [])

    def test_the_eight_units_exist_and_are_the_scenes_dress_classes(self):
        self.assertEqual(EPI, ['EPI.CIV.BOY', 'EPI.CIV.GENERIC', 'EPI.CIV.MAN', 'EPI.CIV.WIDOW', 'EPI.CIV.WOMAN', 'EPI.MARSHAL', 'EPI.SOLDIER', 'EPI.WOUNDED'])
        self.assertEqual(sorted(d['kit_unit'] for d in SCENE['dress_classes']), EPI)
        for uid in EPI:
            u = KIT.units[uid]
            self.assertEqual(u['presence']['status'], CK.EPILOGUE_PRESENCE); self.assertEqual(u['presence']['dates'], DAYS); self.assertEqual(u['scope'], 'epilogue')
            self.assertIn(u['army'], ('civilian', 'union')); self.assertEqual(u['branch'], 'civilian' if u['army'] == 'civilian' else 'infantry')


class Manifests(unittest.TestCase):
    def test_every_unit_validates_on_both_days_for_every_rank_and_is_refused_on_a_day_of_the_battle(self):
        n = 0
        for uid in EPI:
            for d in DAYS:
                for r in RANKS:
                    for i in range(6):
                        m = CK.manifest_for('T:%d' % i, uid, 1863, date=d, rank=r); n += 1
                        self.assertEqual(fails(m), set(), (uid, d, r))
            for d in ('1863-07-02', '1863-11-17', '1863-11-20'):
                with self.assertRaises(ValueError): CK.manifest_for('T:0', uid, 1863, date=d)
                self.assertIn('PRESENCE_ABSENT_UNIT', fails(CK.mk(KIT, uid, date=d)))
        self.assertEqual(n, 8 * 2 * 8 * 6)

    def test_a_civilian_carries_no_military_item_and_a_soldier_no_civilian_only_item(self):
        m = CK.manifest_for('T:1', 'EPI.CIV.MAN', 1863, date=DAYS[1])
        bad = copy.deepcopy(m); bad['fields']['coat'] = {'items': ['sack_coat_union'], 'tier': 'plausible-procedural', 'source_keys': []}
        self.assertIn('WRONG_ARMY_CIVILIAN_HAS_MILITARY_ITEM', fails(bad))
        s = CK.manifest_for('T:1', 'EPI.SOLDIER', 1863, date=DAYS[1])
        bad = copy.deepcopy(s); bad['fields']['coat'] = {'items': ['civ_frock_coat_dark'], 'tier': 'plausible-procedural', 'source_keys': []}
        self.assertIn('WRONG_ARMY_SOLDIER_HAS_CIVILIAN_ITEM', fails(bad))
        b = CK.manifest_for('T:1', 'EPI.SOLDIER', 1863, date=DAYS[1], rank='private'); b['date'] = DAYS[1]
        bad = copy.deepcopy(b); bad['fields']['coat'] = {'items': ['cs_cartridge_box'], 'tier': 'plausible-procedural', 'source_keys': []}
        self.assertIn('WRONG_ARMY_UNION_HAS_CS_ITEM', fails(bad))

    def test_a_planted_defect_in_the_data_is_caught_by_the_data_checks(self):
        k2 = copy.copy(KIT); k2.units = copy.deepcopy(KIT.units)
        k2.units['EPI.CIV.MAN']['fields']['coat']['allowed'].append({'item': 'sack_coat_union', 'share': 'all', 'weight': {'value': 1.0, 'kind': 'tuning_parameter', 'historical_basis': False}, 'detail': None})
        errs, _w, _i = CK.data_checks(k2)
        self.assertIn('CIVILIAN_UNIT_ALLOWS_MILITARY_ITEM', {c for c, _m in errs})
        errs, _w, _i = CK.data_checks(KIT); self.assertEqual(errs, [])

    def test_the_civilian_unit_has_no_officer_default_and_the_officer_ranks_draw_its_own_fields(self):
        self.assertEqual(KIT.officer_default('civilian')['fields'], {})
        a, b = CK.manifest_for('T:1', 'EPI.CIV.MAN', 1863, date=DAYS[1], rank='private'), CK.manifest_for('T:1', 'EPI.CIV.MAN', 1863, date=DAYS[1], rank='general')
        self.assertEqual(a['fields']['coat']['items'], b['fields']['coat']['items'])


class Data(unittest.TestCase):
    def test_every_item_has_a_window_a_tier_and_a_basis_and_nothing_is_documented(self):
        self.assertEqual(len(DOC['items']), 27)
        for iid, it in DOC['items'].items():
            for k in ('valid_from', 'valid_to', 'validity_rule', 'validity_tier', 'validity_basis'): self.assertTrue(it.get(k), (iid, k))
            self.assertIn(it['validity_tier'], ('inferred', 'plausible-procedural'), iid)
            self.assertLessEqual(it['valid_from'], DAYS[0], iid)
            if not it['evidence']:
                self.assertEqual(it['validity_tier'], 'plausible-procedural'); self.assertEqual((it['valid_from'], it['valid_to']), tuple(DAYS)); self.assertTrue(it['gap'])
            else:
                self.assertEqual(it['validity_tier'], 'inferred'); self.assertEqual(it['valid_to'], 'open')
                for e in it['evidence']:
                    self.assertIn(e, DOC['evidence']); self.assertGreaterEqual(DOC['sources'][DOC['evidence'][e]['source']]['issue_date'] or '9', it['valid_from'])
        for uid in EPI:
            for fname, f in KIT.units[uid]['fields'].items():
                self.assertNotEqual(f['tier'], 'documented', (uid, fname))
                for e in f['allowed']: self.assertNotEqual(e['tier'], 'documented')
        for e in DOC['evidence'].values():
            self.assertTrue(e['quote'] and e['shows']); self.assertTrue(e['printed_page'] or 'page' in e['page_status'])

    def test_a_group_without_a_source_is_marked_reconstructed_and_registered(self):
        for uid in EPI:
            u = KIT.units[uid]
            if u['id'] != 'EPI.MARSHAL':
                self.assertEqual(u['marker'], 'RECONSTRUCTED, not documented', uid); self.assertTrue(u['gap'])
            for fname, f in u['fields'].items():
                if f['tier'] == 'plausible-procedural' and fname != 'bayonet': self.assertIn('RECONSTRUCTED, not documented', f['note'], (uid, fname))
        self.assertEqual(KIT.units['EPI.MARSHAL']['fields']['coat']['tier'], 'inferred')
        self.assertTrue(os.path.exists(os.path.join(ROOT, 'docs', 'battle-theatre', 'GOVERNANCE', 'register', BK.EG_KIT + '.md')))

    def test_the_arrival_checker_has_the_epilogue_units_from_the_gather_time_and_never_before(self):
        self.assertEqual(sorted(CA.epilogue_units()), EPI)
        for uid in EPI:
            self.assertFalse(CA.presence_ok(uid, '1863-11-19T08:59')); self.assertTrue(CA.presence_ok(uid, '1863-11-19T09:00')); self.assertTrue(CA.presence_ok(uid, '1863-11-19T23:59'))
            self.assertFalse(CA.presence_ok(uid, '1863-11-18T23:59')); self.assertFalse(CA.presence_ok(uid, '1863-07-02T12:00'))
        self.assertFalse(CA.presence_ok('EPI.NOPE', '1863-11-19T12:00'))


if __name__ == '__main__':
    unittest.main()
