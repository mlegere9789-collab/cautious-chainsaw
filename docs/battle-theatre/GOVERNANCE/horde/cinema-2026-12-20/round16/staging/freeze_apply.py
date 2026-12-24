#!/usr/bin/env python3
"""Phase B freeze, applied in the documented order (round16/PLAN.md section 4; rehearsed in round16/FREEZE-REHEARSAL.md).  Runs the five staged bundles on ONE tree, data first, then rules and code, then the derived builders.

    python3 -I freeze_apply.py --root DIR            DRY RUN of every step in order (each step's own dry run; nothing is written)
    python3 -I freeze_apply.py --root DIR --apply    applies step by step; stops at the first step that fails (a step that fails writes nothing itself)
    python3 -I freeze_apply.py --root DIR --apply --from N      resume from step N (every step is idempotent: a second run says ALREADY)
Never run it on the main checkout without a decision of the integrator: it writes keyed files.  --root defaults to the checkout this file sits in.

Order and why (conflicts found in the rehearsal are in FREEZE-REHEARSAL.md):
  1 hospitals               structures/hospitals.json (CRLF).  Before 5: the schedule-rows apply reads hospitals.json for the ids a row may name.
  2 existence-roads-fences  basemap1863 roads / lanes (.geojson and .mercator.geojson, compact).  Before 7: build-structures3d.mjs hashes them.
  3 tier-statements A,B     datum_classes.json, ephemeris, state_schedule.json (S-003), structures_common.py, weather, terrain, memorials + builders.  Before 4: both edit state_schedule.json; 4 rewrites the whole file from what it reads.
  4 schedule-rows           state_schedule.json, structures.json (CRLF), app_links.diff (build-structures3d.mjs, model.mjs), check_structures.diff.  NOT --d3: the hashes of structures3d.json are written by step 7 after ALL data edits.
  5 routes                  sibling-review.json merge (one row REPLACED), claim-curation.json reason, sibling-rule.mjs and approach-audit.mjs patches.
  6 tests                   the literal counts the 17 newly drawn units change (sibling, history, cinema12-reconstruction tests) and tests/cinema16-roads.test.mjs.
  6.5 register-links        R16-2 (Q23.8) and R16-Q19.3: code.diff (builders, history layer, gate adapter and gate library), the 47 register entries EG-D16-* and EG-VEG-G*, the register links of the open-gap data, the recorded relations of the sources of the new rows
                            (tools/bt/gates/lib/source_relations.json), conflict-defaults.json and kit_specs.json rebuilt.  Before 7: structures3d.json, claim-dispositions.json and placement-claims.json carry hashes of what it writes.
  6.6 routes ledger rows    READ-ONLY check of routes/ledger-sources.json and ledger-rows-r16.jsonl against the held texts (not applied: the rows wait for a second reader; see routes/ledger_rows.py).
    (not in this script, not ready: the keyed data the staged bundles do not hold: the Pendleton rows, conflicts and unitDeps, R16-5 reconstructions: FREEZE-REHEARSAL.md section 5; the R16-2 links are step 6.5 since 2026-12-24)
  7 derived                 the node builders of DERIVED, in that order (see the comment above it), then the checks of section 3 of FREEZE-REHEARSAL.md.
"""
import argparse, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


# the derived builders, in the order that is right after every data edit (each one reads what the one before wrote):
#   build-gazetteer.mjs          its `sources` hold the hash of roads.geojson (one value changes with step 2)
#   build-claim-placement.mjs    claim-dispositions.json carries the curation reason rewritten by step 5
#   build-sibling-approach.mjs   the Johnson records AP-52..54 (rule patch of step 5 and the review rows)
#   build-reconstructions.mjs    numbers its approach records after the highest sibling id (Pickett's: AP-55..57)
#   approach-audit.mjs, history-notes.mjs   APPROACH-AUDIT.md, HISTORY-LAYER-NOTES.md (tests/sibling.test.mjs and history.test.mjs compare them byte for byte)
#   build-structures3d.mjs       structures3d.json and structures3d-inventory.json hold the hashes of every structures file and basemap layer changed by steps 1 to 4
DERIVED = ['build-gazetteer.mjs', 'build-claim-placement.mjs', 'build-sibling-approach.mjs', 'build-reconstructions.mjs', 'approach-audit.mjs', 'history-notes.mjs', 'build-structures3d.mjs']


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
        (6, 'tests (literal counts, cinema16-roads)', py + [b('tests', 'apply_tests.py'), '--root', root], [], HERE),
        (6.5, 'register-links (R16-2 register links, Q19.3 relations; code.diff, entries, data)', py + [b('register-links', 'apply_links.py'), '--root', root], [], HERE),
        (6.6, 'routes ledger rows: read-only check against the held texts', py + [b('routes', 'ledger_rows.py'), '--root', root, '--check'], 'readonly', HERE),
    ] + [(7, 'derived: ' + t, ['node', os.path.join(root, 'docs', 'battle-theatre', 'app', 'tools', t)], None, root) for t in DERIVED]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', default=default_root())
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--from', dest='start', type=float, default=1)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    for n, name, cmd, extra, cwd in steps(root):
        if n < a.start:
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
