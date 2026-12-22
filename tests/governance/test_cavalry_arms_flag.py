"""Every cavalry kit unit without a regimental arms assignment carries a flagged, empty weapon field (EG-CAV-11) that falls back to the army default; units with an assignment are untouched."""
import json
import os
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
KIT = os.path.join(ROOT, 'docs', 'battle-theatre', 'kit', 'cavalry_units.json')


class CavalryArmsFlag(unittest.TestCase):
    def setUp(self):
        self.units = json.load(open(KIT, encoding='utf-8'))['units']

    def test_unassigned_units_flagged(self):
        no_ua = {k: v for k, v in self.units.items() if not v.get('weapon_assignment_ids')}
        self.assertGreaterEqual(len(no_ua), 40)
        for k, v in no_ua.items():
            w = v['fields'].get('weapon')
            self.assertIsNotNone(w, k)
            self.assertTrue(w.get('flagged'), k)
            self.assertEqual(w.get('gap_id'), 'EG-CAV-11', k)
            self.assertEqual(w.get('tier'), 'plausible-procedural', k)
            self.assertEqual(w.get('allowed'), [], k)
            self.assertEqual(w.get('date_fallback'), 'inherit_default', k)

    def test_assigned_units_keep_their_source_field(self):
        for k, v in self.units.items():
            if v.get('weapon_assignment_ids'):
                w = v['fields'].get('weapon')
                if w:
                    self.assertNotEqual(w.get('gap_id'), 'EG-CAV-11', k)

    def test_no_spencer_or_henry_in_flag_fields(self):
        for k, v in self.units.items():
            w = v['fields'].get('weapon') or {}
            if w.get('gap_id') == 'EG-CAV-11':
                self.assertFalse(w['allowed'], k)


if __name__ == '__main__':
    unittest.main()
