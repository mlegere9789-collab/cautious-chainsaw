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
        self.assertIn('1 work ', oo['tray_text'])
        self.assertNotIn('1 works', oo['tray_text'])      # one work: the singular, not "1 works"

    def test_a_work_with_no_place_is_a_problem_when_the_overlay_draws_no_tray(self):
        # DEC-REGRESS-5 (2026-12-24): since the software-GL review the overlay also keeps the gaps it drew (`_trayGaps`) so the caller can repaint the tray last; the mutation removes the whole call
        self.edit('overlay.mjs', 'if (this.show && opts.gaps && (opts.gaps.units > 0 || opts.gaps.works > 0)) { this.drawGapTray(c, opts.gaps); this._trayGaps = opts.gaps; }', '')
        nop = dict(OBJECTS[0], id='W-NOPLACE', at=None, line=None)
        oo = self.with_objects([nop])['overlay_objects']
        self.assertTrue(any('W-NOPLACE' in p and 'neither a mapped line nor a place' in p for p in oo['problems']), oo['problems'])

    # ---- Q23 review: the works overlay is drawn at several of the times a work is present, and the gap tray is read through the product's own caller
    def test_a_mark_that_goes_missing_after_the_first_time_is_a_problem(self):
        # a work that is present all along (a wall that pre-exists) used to be drawn at minute 0 only: a mark lost on 2 July (minute 44280 on) was never seen
        self.edit('overlay.mjs', 'const prog = progress(o, this.tMin); if (prog <= 0) continue;', 'const prog = progress(o, this.tMin); if (prog <= 0 || this.tMin > 44000) continue;')
        oo = self.run_child()['overlay_objects']
        self.assertTrue(any(p.startswith('O-1: nothing drawn at') for p in oo['problems']), oo['problems'])

    def test_a_colour_that_changes_after_the_first_time_is_a_problem(self):
        self.edit('overlay.mjs', "const prog = progress(o, this.tMin); if (prog <= 0) continue; const S = TIER_STYLE[o.tier] || TIER_STYLE['plausible-procedural'];",
                  "const prog = progress(o, this.tMin); if (prog <= 0) continue; const S = this.tMin > 44000 ? TIER_STYLE['documented'] : (TIER_STYLE[o.tier] || TIER_STYLE['plausible-procedural']);")
        oo = self.run_child()['overlay_objects']
        self.assertTrue(any(p.startswith('O-2: outline colour') and 'at minute' in p for p in oo['problems']), oo['problems'])

    def test_a_clean_overlay_checks_each_work_at_several_times(self):
        oo = self.run_child()['overlay_objects']
        self.assertEqual(oo['problems'], [])
        self.assertTrue(all(r['times_checked'] >= 3 and r['times_undrawn'] == 0 for r in oo['per']), [(r['id'], r.get('times_checked')) for r in oo['per']])

    def test_a_mark_lost_only_at_the_last_time_a_work_is_present_is_a_problem(self):
        self.edit('overlay.mjs', 'const prog = progress(o, this.tMin); if (prog <= 0) continue;', 'const prog = progress(o, this.tMin); if (prog <= 0 || this.tMin >= 100800) continue;')
        oo = self.run_child()['overlay_objects']
        self.assertTrue(any(p.startswith('O-1: nothing drawn at 1 of') for p in oo['problems']), oo['problems'])

    def test_a_mark_lost_only_at_noon_on_2_july_is_a_problem(self):
        # minute 45360 is 2 July 12:00 (the battle is minutes 43200 to 48960): every sixth hour of the battle is drawn
        self.edit('overlay.mjs', 'const prog = progress(o, this.tMin); if (prog <= 0) continue;', 'const prog = progress(o, this.tMin); if (prog <= 0 || this.tMin === 45360) continue;')
        oo = self.run_child()['overlay_objects']
        self.assertTrue(any(p.startswith('O-1: nothing drawn at 1 of') for p in oo['problems']), oo['problems'])

    def test_a_mark_lost_at_one_of_the_evenly_spaced_times_is_a_problem(self):
        self.edit('overlay.mjs', 'const prog = progress(o, this.tMin); if (prog <= 0) continue;', 'const prog = progress(o, this.tMin); if (prog <= 0 || this.tMin === 11190) continue;')
        oo = self.run_child()['overlay_objects']
        self.assertTrue(any(p.startswith('O-1: nothing drawn at 1 of') for p in oo['problems']), oo['problems'])

    def test_a_work_present_only_late_in_the_span_is_found_by_the_grid(self):
        # no build window, so no edge: only the 70-day grid can find it (60 days after 1 June); a grid of 20 days reports it as never present
        w = dict(OBJECTS[1], id='W-LATE', built=None, present_between=[86400, 90000])
        oo = self.with_objects([w])['overlay_objects']
        self.assertEqual(oo['problems'], [], oo['problems'])
        self.assertTrue(oo['per'][0]['paths'])

    def test_the_tray_is_not_credited_when_the_caller_cannot_be_read(self):
        os.unlink(os.path.join(self.app, 'src', 'theatre.mjs'))
        nop = dict(OBJECTS[0], id='W-NOPLACE', at=None, line=None)
        oo = self.with_objects([nop])['overlay_objects']
        self.assertTrue(any('W-NOPLACE' in p and 'cannot be read' in p for p in oo['problems']), oo['problems'])

    def test_the_tray_is_not_credited_when_the_overlay_does_not_record_that_it_drew_one(self):
        self.edit('overlay.mjs', 'this.gapTray = { units: g.units, works: g.works };', '', every=True)      # the compact and the full tray both record it
        nop = dict(OBJECTS[0], id='W-NOPLACE', at=None, line=None)
        oo = self.with_objects([nop])['overlay_objects']
        self.assertTrue(any('W-NOPLACE' in p and 'draws no gap tray' in p for p in oo['problems']), oo['problems'])

    def test_the_tray_is_not_credited_when_the_product_never_passes_it_to_the_overlay(self):
        self.edit('theatre.mjs', ', gaps: gp });', ' });')
        nop = dict(OBJECTS[0], id='W-NOPLACE', at=None, line=None)
        oo = self.with_objects([nop])['overlay_objects']
        self.assertTrue(any('W-NOPLACE' in p and 'does not pass `gaps`' in p for p in oo['problems']), oo['problems'])
        self.assertEqual(oo['no_place_marked_by_tray'], [])

    def test_the_tray_is_not_credited_when_the_product_counts_no_works_for_it(self):
        self.edit('theatre.mjs', 'works: this.layer.objects.filter(o => !(o.line || o.at)).length', 'works: 0')
        nop = dict(OBJECTS[0], id='W-NOPLACE', at=None, line=None)
        oo = self.with_objects([nop])['overlay_objects']
        self.assertTrue(any('W-NOPLACE' in p and 'does not count the works' in p for p in oo['problems']), oo['problems'])

    def test_the_tray_must_state_the_exact_count(self):
        # "11 work" is not "1 work": the count is matched as a whole number
        self.edit('overlay.mjs', "if (g.works > 0) parts.push(`${g.works} ${g.works === 1 ? 'work' : 'works'}`);", "if (g.works > 0) parts.push(`1${g.works} ${g.works === 1 ? 'work' : 'works'}`);")
        nop = dict(OBJECTS[0], id='W-NOPLACE', at=None, line=None)
        oo = self.with_objects([nop])['overlay_objects']
        self.assertTrue(any('W-NOPLACE' in p and 'does not state the count of works' in p for p in oo['problems']), oo['problems'])

    def test_the_tray_must_use_the_open_gap_outline_pattern(self):
        self.edit('overlay.mjs', "c.strokeStyle = S.color; c.lineWidth = 1.2; c.setLineDash(S.dash); c.strokeRect(bx, by2, bw, bh); c.setLineDash([]);", "c.strokeStyle = S.color; c.lineWidth = 1.2; c.strokeRect(bx, by2, bw, bh);")
        self.edit('overlay.mjs', "GLYPH.square(c, bx + 16, by2 + bh / 2, 7); c.fillStyle = S.color + '55'; c.fill(); c.strokeStyle = S.color; c.setLineDash(S.dash); c.stroke(); c.setLineDash([]);", "GLYPH.square(c, bx + 16, by2 + bh / 2, 7); c.fillStyle = S.color + '55'; c.fill(); c.strokeStyle = S.color; c.stroke();")
        nop = dict(OBJECTS[0], id='W-NOPLACE', at=None, line=None)
        oo = self.with_objects([nop])['overlay_objects']
        self.assertTrue(any('W-NOPLACE' in p and 'outline pattern' in p for p in oo['problems']), oo['problems'])

    def test_a_work_with_an_at_that_has_no_coordinates_is_not_covered_by_the_tray(self):
        # the product counts it as placed (`!(o.line || o.at)` is false), so the tray does not count it, and the ring cannot be drawn: it stays a problem
        bad = dict(OBJECTS[0], id='W-NOLNG', at={'sigma_m': 40, 'place': 'z'}, line=None)
        oo = self.with_objects([bad])['overlay_objects']
        self.assertTrue(any('W-NOLNG' in p and 'no coordinates' in p for p in oo['problems']), oo['problems'])
        self.assertEqual(oo['no_place_marked_by_tray'], [])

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
        # the footprint outline of a unit (near view; the film view's plate width FP is applied between the dash and the stroke) loses its dash pattern
        self.edit('overlay.mjs', 'c.strokeStyle = S.color; c.setLineDash(S.dash); if (FP) c.lineWidth = FP.lineW; c.stroke();', 'c.strokeStyle = S.color; if (FP) c.lineWidth = FP.lineW; c.stroke();')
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
