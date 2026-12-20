"""Negative controls of the node child of the Q23 runner (tools/bt/gates/q23_app.mjs): it runs the app's own marking code, and each defect injected into a COPY of app/src must show up in
what it reports (GATE-SPEC U-25). The real code is never touched: the tests copy docs/battle-theatre/app/src into a scratch folder and edit the copy.

    python3 tests/governance/gates/test_q23_app.py        (needs node; runs the child with --no-layer and small stand-in lists of units and works, a few seconds)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
GATES = os.environ.get('GATES_DIR') or os.path.join(REPO, 'tools', 'bt', 'gates')
APP_SRC = os.path.join(REPO, 'docs', 'battle-theatre', 'app', 'src')
APP_ROOT = os.path.join(REPO, 'docs', 'battle-theatre')
SCENE_DATA = [('app/data/fx3d/TIERS.json', 'app/data/fx3d/TIERS.json'), ('app/data/fx3d/GAPS.json', 'app/data/fx3d/GAPS.json'), ('app/data/anim3d/clips.json', 'app/data/anim3d/clips.json'), ('structures/hospitals.json', 'structures/hospitals.json')]

UNITS = [{'id': 'u-doc', 'short': 'D', 'tier': 'documented'}, {'id': 'u-inf', 'short': 'I', 'tier': 'inferred'}, {'id': 'u-pp', 'short': 'P', 'tier': 'plausible-procedural'}, {'id': 'u-gap', 'short': 'G', 'tier': 'open gap'}]
OBJECTS = [{'id': 'O-1', 'tier': 'documented', 'pre_existing': True, 'line': None, 'at': {'lng': -77.25, 'lat': 39.8, 'sigma_m': 40, 'place': 'x'}, 'name': 'wall'},
           {'id': 'O-2', 'tier': 'inferred', 'pre_existing': False, 'line': None, 'at': {'lng': -77.26, 'lat': 39.81, 'sigma_m': 40, 'place': 'y'}, 'name': 'work'}]


class Q23App(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='q23app-')
        cls.app = os.path.join(cls.tmp, 'app')
        shutil.copytree(APP_SRC, os.path.join(cls.app, 'src'))          # the code, and the four small data files that the child reads for the About panel's marks (scene_marks)
        for rel, dst in SCENE_DATA:
            os.makedirs(os.path.dirname(os.path.join(cls.tmp, dst)), exist_ok=True)
            shutil.copy(os.path.join(APP_ROOT, rel), os.path.join(cls.tmp, dst))
        cls.units = os.path.join(cls.tmp, 'units.json')
        cls.objects = os.path.join(cls.tmp, 'objects.json')
        with open(cls.units, 'w') as f:
            json.dump(UNITS, f)
        with open(cls.objects, 'w') as f:
            json.dump(OBJECTS, f)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def reset(self):
        shutil.rmtree(os.path.join(self.app, 'src'))
        shutil.copytree(APP_SRC, os.path.join(self.app, 'src'))

    def edit(self, rel, old, new, every=False):
        p = os.path.join(self.app, 'src', rel)
        with open(p, encoding='utf-8') as f:
            t = f.read()
        self.assertIn(old, t, 'the code to mutate is not where the test expects it: %s in %s' % (old, rel))
        with open(p, 'w', encoding='utf-8') as f:
            f.write(t.replace(old, new) if every else t.replace(old, new, 1))

    def run_child(self, tiers=None):
        out = os.path.join(self.tmp, 'out.json')
        if os.path.exists(out):
            os.unlink(out)
        args = ['node', os.path.join(GATES, 'q23_app.mjs'), '--out', out, '--app', self.app, '--no-layer', '--units', self.units, '--objects', self.objects]
        if tiers is not None:
            tin = os.path.join(self.tmp, 'tiers.json')
            with open(tin, 'w') as f:
                json.dump(tiers, f)
            args += ['--tiers', tin]
        p = subprocess.run(args, capture_output=True, text=True, timeout=300)
        self.assertEqual(p.returncode, 0, p.stderr[-600:])
        with open(out) as f:
            return json.load(f)

    def setUp(self):
        self.reset()

    # ------------------------------------------------------------------------------------------ the real code
    def test_real_code_has_distinct_styles_and_draws_every_unit_in_its_tier(self):
        r = self.run_child(['documented', 'documented (secondary)', 'not documented', 'computed (not measured)'])
        self.assertEqual(r['errors'], [], r['errors'])
        self.assertEqual(r['style']['problems'], [])
        self.assertEqual(r['hooks']['problems'], [])
        for mode in ('glyph', 'footprint'):
            m = r['overlay_units']['modes'][mode]
            self.assertEqual(m['drawn'], 4)
            self.assertEqual(m['problems'], [], m['problems'])
        self.assertEqual(r['tier_names']['documented (secondary)'], 'documented')
        self.assertIsNone(r['tier_names']['not documented'])
        self.assertIsNone(r['tier_names']['computed (not measured)'])

    def test_real_works_overlay_no_longer_marks_tier_by_colour_alone(self):
        # the finding that this test pinned (two works of different tiers differing only in the colour of the outline) is closed in the real code: the overlay now gives each tier its own outline pattern.
        # The test pins the fix: it fails again if the real overlay goes back to colour alone (the injected-defect tests below show the child reports that case).
        objs = [dict(OBJECTS[0], id='A', tier='documented', pre_existing=False), dict(OBJECTS[1], id='B', tier='inferred', pre_existing=False)]
        with open(self.objects, 'w') as f:
            json.dump(objs, f)
        try:
            r = self.run_child()
        finally:
            with open(self.objects, 'w') as f:
                json.dump(OBJECTS, f)
        oo = r['overlay_objects']
        self.assertEqual(oo['colour_only_count'], 0, oo)
        self.assertEqual(oo['problems'], [], oo)
        per = {p['id']: p for p in oo['per']}
        a, b = per['A']['paths'][0], per['B']['paths'][0]
        self.assertNotEqual(a['stroke'], b['stroke'], 'the two tiers still differ in colour')
        self.assertNotEqual(a['dash'], b['dash'], 'and now also in the outline pattern: ' + json.dumps([a, b]))

    def with_objects(self, objs):
        with open(self.objects, 'w') as f:
            json.dump(objs, f)
        try:
            return self.run_child()
        finally:
            with open(self.objects, 'w') as f:
                json.dump(OBJECTS, f)

    def test_a_work_built_inside_the_battle_is_sampled_not_missed(self):
        # Q23 triage (OBJ-E-01, E-05, E-06): the minute scale starts on 1 June and the battle is minutes 43200 to 48960; a grid that stops at 20 days (28800) never saw a work built on 1 to 3 July and
        # reported it as "never present". A work built in 30 minutes at minute 44160 (1 July 16:00) must be drawn and marked like any other.
        w = dict(OBJECTS[1], id='W-BATTLE', built={'from': 44160, 'to': 44190, 'start_known': True, 'mode': 'partial'})
        oo = self.with_objects([w])['overlay_objects']
        self.assertEqual(oo['problems'], [], oo['problems'])
        self.assertTrue(oo['per'][0]['paths'], 'the work built on 1 July was not drawn')

    def test_a_work_with_no_place_is_marked_by_the_gap_tray_and_the_tray_is_read_back(self):
        # OBJ-P-11 (James Warfield's stone walls) has neither a line nor a place in the record: nothing can be drawn on the map, so its mark is the gap tray, which the child draws with the real count and reads back.
        nop = dict(OBJECTS[0], id='W-NOPLACE', at=None, line=None)
        oo = self.with_objects([nop])['overlay_objects']
        self.assertEqual(oo['problems'], [], oo['problems'])
        self.assertEqual(oo['no_place_marked_by_tray'], ['W-NOPLACE'])
        self.assertIn('1 works', oo['tray_text'])

    def test_a_work_with_no_place_is_a_problem_when_the_overlay_draws_no_tray(self):
        self.edit('overlay.mjs', 'if (this.show && opts.gaps && (opts.gaps.units > 0 || opts.gaps.works > 0)) this.drawGapTray(c, opts.gaps);', '')
        nop = dict(OBJECTS[0], id='W-NOPLACE', at=None, line=None)
        oo = self.with_objects([nop])['overlay_objects']
        self.assertTrue(any('W-NOPLACE' in p and 'neither a mapped line nor a place' in p for p in oo['problems']), oo['problems'])

    def test_a_work_that_is_never_present_is_still_reported(self):
        w = dict(OBJECTS[1], id='W-NEVER', built={'never': True})
        oo = self.with_objects([w])['overlay_objects']
        self.assertTrue(any('W-NEVER' in p and 'never present' in p for p in oo['problems']), oo['problems'])

    # ------------------------------------------------------------------------------------------ injected defects
    def test_two_tiers_that_differ_by_colour_alone_are_reported(self):
        self.edit('config.mjs', "'inferred':             { color: '#e0b250', dash: [7, 4],  glyph: 'diamond',  label: 'Inferred' }", "'inferred':             { color: '#e0b250', dash: [2, 4],  glyph: 'triangle',  label: 'Inferred' }")
        r = self.run_child()
        self.assertTrue(any('colour alone' in p for p in r['style']['problems']), r['style']['problems'])

    def test_documented_tier_with_a_broken_outline_is_reported(self):
        self.edit('config.mjs', "'documented':           { color: '#6fcf97', dash: [],      glyph: 'circle',", "'documented':           { color: '#6fcf97', dash: [5, 5],  glyph: 'circle',")
        r = self.run_child()
        self.assertTrue(any('documented tier has a broken outline' in p for p in r['style']['problems']), r['style']['problems'])

    def test_missing_style_for_a_tier_is_reported(self):
        self.edit('config.mjs', "  'open gap':             { color: '#ef7d6b', dash: [10, 3, 2, 3], glyph: 'square', label: 'Open gap' },\n", '')
        r = self.run_child()
        self.assertTrue(any('no entry for the tier open gap' in p for p in r['style']['problems']), r['style']['problems'])

    def test_overlay_that_draws_every_unit_as_a_circle_is_reported(self):
        self.edit('overlay.mjs', 'GLYPH[S.glyph](c, p[0], p[1], r);', 'GLYPH.circle(c, p[0], p[1], r);')
        r = self.run_child()
        m = r['overlay_units']['modes']['glyph']
        self.assertGreater(m['problem_count'], 0)
        self.assertTrue(any('drawn as circle' in p for p in m['problems']), m['problems'])

    def test_overlay_that_draws_every_unit_in_the_documented_colour_is_reported(self):
        self.edit('overlay.mjs', 'const tier = units[i].tier, S = TIER_STYLE[tier]', "const tier = units[i].tier, S = TIER_STYLE['documented']")
        r = self.run_child()
        self.assertGreater(r['overlay_units']['modes']['glyph']['problem_count'], 0)

    def test_overlay_that_loses_the_outline_pattern_in_footprint_mode_is_reported(self):
        self.edit('overlay.mjs', 'c.strokeStyle = S.color; c.setLineDash(S.dash); c.stroke(); c.setLineDash([]); drawn = true;', 'c.strokeStyle = S.color; c.stroke(); drawn = true;')
        r = self.run_child()
        self.assertGreater(r['overlay_units']['modes']['footprint']['problem_count'], 0)

    def test_tier_mark_hook_that_names_no_glyph_is_reported(self):
        self.edit('ui/extensions.mjs', 'const pill = `<span class="pill" data-tier="${n}">${glyphSVG(n, 12)}${esc(TIER_STYLE[n].label)}</span>`;', 'const pill = `<span class="pill" data-tier="${n}">${esc(TIER_STYLE[n].label)}</span>`;')
        r = self.run_child()
        self.assertTrue(any('draws no glyph' in p for p in r['hooks']['problems']), r['hooks']['problems'])

    def test_statement_without_a_tier_that_is_not_marked_is_reported(self):
        self.edit('ui/extensions.mjs', 'Tier not stated', 'Tier', every=True)
        r = self.run_child()
        self.assertTrue(any('Tier not stated' in p for p in r['hooks']['problems']), r['hooks']['problems'])

    def test_sound_panel_that_drops_its_disclosure_is_reported(self):
        self.edit('audio3d/provenance.mjs', 'No recording of the 1863 battle exists.', 'Sounds are listed below.')
        r = self.run_child()
        self.assertTrue(any('no recording of 1863 exists' in p for p in r['audio']['problems']), r['audio']['problems'])

    def test_sound_panel_row_without_a_kind_label_is_reported(self):
        self.edit('audio3d/provenance.mjs', "kindLabel: PROVENANCE_KINDS[f.kind]?.label || f.kind,", "kindLabel: '',")
        r = self.run_child()
        self.assertTrue(any('lacks its provenance kind label' in p for p in r['audio']['problems']), r['audio']['problems'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
