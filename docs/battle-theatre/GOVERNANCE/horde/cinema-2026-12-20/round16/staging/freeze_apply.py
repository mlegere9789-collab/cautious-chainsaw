#!/usr/bin/env python3
"""Phase B freeze, applied in the documented order (round16/PLAN.md section 4; rehearsed in round16/FREEZE-REHEARSAL.md).  Runs the five staged bundles on ONE tree, data first, then rules and code, then the derived builders.

    python3 -I freeze_apply.py --root DIR            DRY RUN of every step in order (each step's own dry run; nothing is written)
    python3 -I freeze_apply.py --root DIR --apply    applies step by step; stops at the first step that fails (a step that fails writes nothing itself)
    python3 -I freeze_apply.py --root DIR --apply --from N      resume from step N (every step is idempotent: a second run says ALREADY)
    python3 -I freeze_apply.py --root DIR --apply --from N --to M   only the steps N to M (e.g. --from 7.7 --to 7.95: the visual patches alone on a tree that has the earlier steps, or none of them: they touch files no other step touches)
Never run it on the main checkout without a decision of the integrator: it writes keyed files.  --root defaults to the checkout this file sits in.

Order and why (conflicts found in the rehearsal are in FREEZE-REHEARSAL.md):
  1 hospitals               structures/hospitals.json (CRLF).  Before 5: the schedule-rows apply reads hospitals.json for the ids a row may name.
  2 existence-roads-fences  basemap1863 roads / lanes (.geojson and .mercator.geojson, compact).  Before 8: build-structures3d.mjs hashes them.
  3 tier-statements A,B     datum_classes.json, ephemeris, state_schedule.json (S-003), structures_common.py, weather, terrain, memorials + builders.  Before 4: both edit state_schedule.json; 4 rewrites the whole file from what it reads.
  4 schedule-rows           state_schedule.json, structures.json (CRLF), app_links.diff (build-structures3d.mjs, model.mjs), check_structures.diff.  NOT --d3: the hashes of structures3d.json are written by step 8 after ALL data edits.
  5 routes                  sibling-review.json merge (one row REPLACED), claim-curation.json reason, sibling-rule.mjs (nearest-formation rule, HARDENED in the engine round: two sub-formations, own-route guard) and approach-audit.mjs patches.
  6 road-conflicts          the data of DEC-CIN16-ROADS-1, -2, -3 (engine round, DEC-CIN16-ENGINE-1): the four ledger rows (Pendleton OR27-2-R428 p. 349, Brown OR27-2-R468 pp. 456-458) in positions_D.jsonl, `road_conflicts` and two
                            `approach_exclude` rows in claim-curation.json, `own_route_formations` and `nearest_formation_corroborated` in sibling-review.json, the for_owner row of Jones in approach-review.json.  After 5 (both edit
                            sibling-review.json, each its own key); before 8 (placement-claims.json, claim-dispositions.json and the sibling records are rebuilt from them).
  6.5 procedural-statements  Q02.5 `data.placement_claims` (2026-12-30): the three plausible-procedural readings of the road conflicts carry `procedural` (generator, seed, distribution, documented_context, substitute) and `register` (EG-0947): step 6 writes them into claim-curation.json
                            (its staged data), this step checks that and makes build-claim-placement.mjs pass the two keys through to placement-claims.json.  After 6, before 8 (the builder rewrites placement-claims.json).  KEYED (the builder).
  7 tests                   the literal counts the newly drawn units change (sibling, history, cinema12-reconstruction, scenario-defaults, daypos, ledgerE tests), tests/cinema16-roads.test.mjs and tests/cinema16-road-conflicts-data.test.mjs.
  7.5 register-links        R16-2 (Q23.8) and R16-Q19.3: code.diff (builders, history layer, gate adapter and gate library), the 47 register entries EG-D16-* and EG-VEG-G*, the register links of the open-gap data, the recorded relations of the sources of the new rows
                            (tools/bt/gates/lib/source_relations.json), conflict-defaults.json and kit_specs.json rebuilt.  Before 8: structures3d.json, claim-dispositions.json and placement-claims.json carry hashes of what it writes.
  7.6 routes ledger rows    READ-ONLY check of routes/ledger-sources.json and ledger-rows-r16.jsonl against the held texts (not applied: the rows wait for a second reader; see routes/ledger_rows.py).
  7.7 visual-d4-d7          the four patches of the software-GL review of 2026-12-24 (docs/accept/SOFTWARE-GL-REVIEW-2026-12-24.md, DEC-CIN16-VISUAL-1..5): D4 the seam between two grounds blends toward the neighbour's colour
                            (vegetation ground layer), D5 map labels wrapped, never cut inside a number, painted over the structure outlines, hospital badges moved off labels, D6 the crowd's far dab has the width of a man in three
                            tones, D7 the ground's detail octaves fade with the pixel footprint and the anisotropy asked for is the driver's maximum.  Code and their own tests only (docs/battle-theatre/app/src, render/prototype/src,
                            app/tests): no data file, so no derived file depends on them; they change the behaviour-cache key like every src edit of the freeze.  Before 8 only by convention (the builders do not read them).
  7.8 visual-d7-smoke       the fifth visual patch (DEC-CIN16-VISUAL-6..8): the pale blotch of day-mass-ridge was the plume smoke of the three documented fires (Sherfy barn, Bliss barn and house) PLACED AT THE WORLD ORIGIN because the RenderHost has no `geo`;
                            `fx-host.mjs` takes the terrain's own longitude/latitude conversion, `fx3d/fire.mjs` draws no fire that has no place.  Code, one doc line and its own test only (app/src, app/docs, app/tests); disjoint from 7.7; changes the
                            behaviour-cache key like every src edit of the freeze.  Before 8 only by convention (the builders do not read it).
  7.9 visual-battle-smoke   the sixth visual patch (DEC-CIN16-VISUAL-10 to 13): does the fire of the batteries and the infantry reach the effects pass as smoke?  Every link of the chain (fire windows and rounds of the record, the crowd driver's
                            fire plans, anim.advance, the bus 'fire' event, fx3d onFire, the store) was wired but one: the seek's replay of the effects fed only the animators that existed at that frame (the crowd driver builds them a few at a
                            time, the batteries' crews last), so the smoke of a minute depended on the speed of the machine.  `anim3d/index.mjs` advance(t0, t1, only), `fx-host.mjs` catches up an animator the frame it appears.  Code, one
                            doc paragraph and its own test only (app/src, app/docs, app/tests); after 7.8 (two files are shared with it, in other hunks); changes the behaviour-cache key like every src edit of the freeze.
  7.95 visual-cannonade     the seventh visual patch (DEC-CIN16-VISUAL-14; "7.95" so that it sorts after 7.9 in the numeric order of this script): the Great Cannonade of 3 July played from the words of the reports (26 windows for 13 batteries, the pieces a report names,
                            the signal one_pm / two_pm and the Union end own / hunt selectable, none the default).  Touches a KEYED data file (app/data/gun-fire-record.json, rebuilt by tools/bt/build_gun_record.py from tools/bt/gun_fire_windows.py) and app/src (history/real.mjs,
                            fire-windows.mjs, stage.mjs, crowd/anim.mjs, crowd/gun-scene.mjs, ui/gun-cue.mjs (new), ui/card.mjs) and tests; after 7.9, no file shared with 7.7 to 7.9; changes the behaviour-cache key like every src and data edit of the freeze.  Before 8 (the derived builders read the record).
  7.96 gate-q23-marks       Q23.8 `units-map-marker` (2026-12-30, PROPOSALS-GATE.md proposal 1): the item tests the marks of the open-gap units that have no place (gap tray and holding strip), not the source text of overlay.mjs; the literal rule is kept as its own item.
                            tools/bt/gates (q23_marking.py, q23_app.mjs) and their tests only: no app code, no data, not keyed.  CHANGES A GATE'S TEST: staged for the integrator's or the owner's call; apply last of the code steps, nothing reads it.
    (not in this script, not ready: R16-5 reconstructions, the Q05.5 register entries: FREEZE-REHEARSAL.md section 5; the R16-2 links are step 7.5 since 2026-12-24, the road conflicts step 6)
  8 derived                 the node builders of DERIVED, in that order (see the comment above it), then the checks of section 3 of FREEZE-REHEARSAL.md.
"""
import argparse, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


# the derived builders, in the order that is right after every data edit (each one reads what the one before wrote):
#   build-gazetteer.mjs          its `sources` hold the hash of roads.geojson (one value changes with step 2)
#   scan_record_roads.py         data/approach-record-scan.json: the road words around every usable arrival_road, march or movement claim (the four ledger rows of step 6 are three of those kinds: tests/claims.test.mjs re-runs it); reads tmp/library/or27
#   build-claim-placement.mjs    claim-dispositions.json carries the curation reason rewritten by step 5; placement-claims.json carries the four ledger rows' claims and `road_conflicts` (step 6)
#   build-sibling-approach.mjs   the Johnson records AP-52..54 (rule patch of step 5 and the review rows); `own_route_formations` (step 6)
#   build-reconstructions.mjs    numbers its approach records after the highest sibling id (Pickett's: AP-55..57)
#   approach-audit.mjs, history-notes.mjs   APPROACH-AUDIT.md, HISTORY-LAYER-NOTES.md (tests/sibling.test.mjs and history.test.mjs compare them byte for byte)
#   build-structures3d.mjs       structures3d.json and structures3d-inventory.json hold the hashes of every structures file and basemap layer changed by steps 1 to 4
DERIVED = ['build-gazetteer.mjs', 'scan_record_roads.py', 'build-claim-placement.mjs', 'build-sibling-approach.mjs', 'build-reconstructions.mjs', 'approach-audit.mjs', 'history-notes.mjs', 'build-structures3d.mjs']


def default_root():
    p = HERE
    for _ in range(12):
        if os.path.isdir(os.path.join(p, 'docs', 'battle-theatre')) and os.path.isdir(os.path.join(p, 'tools', 'bt')):
            return p
        p = os.path.dirname(p)
    return os.getcwd()


def steps(root):
    py = [sys.executable, '-I']
    b = lambda *p: os.path.join(HERE, *p)
    return [
        (1, 'hospitals', py + [b('hospitals', 'apply_patch.py'), '--root', root], [], HERE),
        (2, 'existence-roads-fences', py + [b('existence-roads-fences', 'apply_patch.py'), '--root', root], [], HERE),
        (3, 'tier-statements A,B', py + [b('tier-statements', 'apply_tier_statements.py'), '--root', root, '--groups', 'A,B'], [], HERE),
        (4, 'schedule-rows (data, code, checker)', py + [b('schedule-rows', 'apply_patch.py'), '--root', root, '--code', '--checker'], [], HERE),
        (5, 'routes (review rows, curation reason, rule and audit-text patches)', py + [b('routes', 'apply_patch.py'), '--root', root], [], HERE),
        (6, 'road-conflicts (ledger rows, road_conflicts, own_route_formations)', py + [b('road-conflicts', 'apply_patch.py'), '--root', root], [], HERE),
        (6.5, 'procedural-statements (Q02.5: the procedural block and the register id of the three plausible-procedural road readings; the builder passes them through)', py + [b('procedural-statements', 'apply_patch.py'), '--root', root], [], HERE),
        (7, 'tests (literal counts, cinema16-roads, cinema16-road-conflicts-data)', py + [b('tests', 'apply_tests.py'), '--root', root], [], HERE),
        (7.5, 'register-links (R16-2 register links, Q19.3 relations; code.diff, entries, data)', py + [b('register-links', 'apply_links.py'), '--root', root], [], HERE),
        (7.6, 'routes ledger rows: read-only check against the held texts', py + [b('routes', 'ledger_rows.py'), '--root', root, '--check'], 'readonly', HERE),
        (7.7, 'visual-d4-d7 (D4 seam blend, D5 labels, D6 far dab, D7 ground detail: code and tests)', py + [b('visual-d4-d7', 'apply_patch.py'), '--root', root], [], HERE),
        (7.8, 'visual-d7-smoke (the documented fires at their own places, not at the world origin: code, one doc line, test)', py + [b('visual-d7-smoke', 'apply_patch.py'), '--root', root], [], HERE),
        (7.9, 'visual-battle-smoke (the effects are fed the fire of every animator, also those built after the seek replay: code, contract text, test)', py + [b('visual-battle-smoke', 'apply_patch.py'), '--root', root], [], HERE),
        (7.95, 'visual-cannonade (the Great Cannonade of 3 July from the words of the reports: the record\'s windows and conflicts, the pieces a window names, the window builder, tests)', py + [b('visual-cannonade', 'apply_patch.py'), '--root', root], [], HERE),
        (7.96, 'gate-q23-marks (Q23.8 units-map-marker tests the marks: gap tray and holding strip; gate code and tests only)', py + [b('gate-q23-marks', 'apply_patch.py'), '--root', root], [], HERE),
    ] + [(8, 'derived: ' + t, ([sys.executable, '-I'] if t.endswith('.py') else ['node']) + [os.path.join(root, 'docs', 'battle-theatre', 'app', 'tools', t)], None, root) for t in DERIVED]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default=default_root())
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--from', dest='start', type=float, default=1)
    ap.add_argument('--to', dest='stop', type=float, default=99)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    for n, name, cmd, extra, cwd in steps(root):
        if n < a.start or n > a.stop:
            continue
        if extra == 'readonly':           # a check that writes nothing, run in the dry run and in the apply; a failure is reported and does not stop the run (the held texts may be absent from a scratch tree)
            r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
            print('== step %s %s: %s' % (n, name, 'ok' if r.returncode == 0 else 'NOT OK (not fatal): ' + (r.stdout + r.stderr).strip()[-200:]), flush=True)
            continue
        if extra is None:                 # a derived builder: no dry run of its own
            if not a.apply:
                print('== step %s %s: (derived builder) would run: %s' % (n, name, ' '.join(cmd[-1:])))
                continue
            full = cmd
        else:
            full = cmd + (['--apply'] + extra if a.apply else [])
        print('== step %s %s: %s' % (n, name, ' '.join(os.path.relpath(c, root) if c.startswith(root) else c for c in full[2:] if not c.startswith('--root'))), flush=True)
        r = subprocess.run(full, cwd=cwd, capture_output=True, text=True)
        out = (r.stdout + r.stderr).rstrip().split('\n')
        for line in out[-14:]:
            print('   ' + line[:230])
        if r.returncode:
            print('STOPPED at step %s (exit %d); steps before it are written when --apply was given; resume with --from %s after the fix' % (n, r.returncode, n))
            return 1
    print('done (%s)' % ('applied' if a.apply else 'dry run'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
