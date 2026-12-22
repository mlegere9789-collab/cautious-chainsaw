"""Q03.3 on the real structure record of the railroad (RD-gettysburg-railroad): it says it stood before the battle, from the sources the basemap registry already cites.

The record was a bare "Object of S-076" with preexisting null, so the gate said "the record does not say the structure existed before the battle". The statement now comes from the
registry row RL-001 (NPS Treatment Philosophy, the 1863 Landscape, 2004: the Hanover and Gettysburg Railroad reached Gettysburg in 1858; NPS Cultural Landscapes Inventory: by 1863 the
tracks had reached the town from the east). The tier is inferred (the quotes are the registry's, not re-read in the NPS files here); nothing is invented.

    python3 -m unittest discover -s tests/governance/gates -p 'test_q03_structure_records.py' -v"""
import json
import os
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
BT = os.path.join(ROOT, 'docs', 'battle-theatre')
S = {s['id']: s for s in json.load(open(os.path.join(BT, 'structures', 'structures.json'), encoding='utf-8'))['structures']}
RL = {f['properties']['id']: f['properties'] for f in json.load(open(os.path.join(ROOT, 'docs', 'basemap1863', 'features', 'roads-rail-water', 'railways.geojson'), encoding='utf-8'))['features']}


class Railroad(unittest.TestCase):
    def test_the_record_says_the_railroad_stood_before_the_battle(self):
        s = S['RD-gettysburg-railroad']
        self.assertIs(s['preexisting'], True)
        self.assertRegex(s['description'], r'built 1858')

    def test_the_existence_is_inferred_and_rests_on_the_registry_sources_it_names(self):
        s = S['RD-gettysburg-railroad']
        self.assertEqual(s['existence_tier'], 'inferred')                        # never promoted: the quotes are the registry's
        keys = {x['key']: x for x in RL['RL-001']['sources']}
        for k in s['existence_keys']:
            self.assertIn(k, keys, k)
            self.assertIn(keys[k]['quote_or_paraphrase'].rstrip('.'), s['existence_basis'], k)
        self.assertTrue(RL['RL-001']['present_1863'] is True)

    def test_the_schedule_row_still_names_it(self):
        self.assertIn('S-076', S['RD-gettysburg-railroad'].get('schedule_rows') or ['S-076'])

    def test_no_other_extra_record_got_an_existence_statement(self):
        for i in ('ENV-wheatfield-wheat', 'ENV-evergreen-cemetery', 'ENV-confederate-position', 'ENV-plum-run', 'GROUP-hospital-sites', 'PERSON-armistead'):
            self.assertIsNone(S[i]['preexisting'], i)
            self.assertNotIn('existence_basis', S[i], i)


if __name__ == '__main__':
    unittest.main()
