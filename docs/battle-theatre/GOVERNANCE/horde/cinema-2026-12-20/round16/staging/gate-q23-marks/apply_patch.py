#!/usr/bin/env python3
"""Q23.8 `units-map-marker` (freeze step 7.96): the item tests the MARKS of the open-gap units that have no place (the gap tray and the holding strip), as PROPOSALS-GATE.md proposal 1 says, instead of the source text of overlay.mjs.

    python3 -I apply_patch.py [--root DIR]            DRY RUN (default)
    python3 -I apply_patch.py [--root DIR] --apply    writes
gate.diff (unified, `patch -p1`): tools/bt/gates/q23_marking.py (the item and a second item `units-no-coordinate-in-overlay` that keeps the literal rule of the old test), tools/bt/gates/q23_app.mjs (a guard `holding_strip` that
builds the strip's own list and markup from the layer and reports what is there), tests/governance/gates/test_q23.py and test_q23_app.py (the item passes with its marks, and fails: tray not drawn, tray count differs, strip empty,
markup without the unit, another unit, a unit with no mark, no register entry, a closed entry, a coordinate in a mark, no strip reported, the overlay that draws absent units). No app code (overlay.mjs, holding-strip.mjs) is changed.
THIS CHANGES A GATE'S TEST: it is staged for the integrator (the proposal says so); the FAIL condition of the item is unchanged (a gap unit with no visible mark is a FAIL) and no threshold is touched.  Idempotent: ALREADY when in place."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 8)))
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
APPLY = '--apply' in sys.argv


def manifest_note():
    """After a run: do the files the step touches equal the hashes of manifest.json (the files as the full freeze leaves them)?  Informative, never fatal."""
    import hashlib
    man = json.load(open(os.path.join(HERE, 'manifest.json'), encoding='utf-8'))['sha256']
    off = [f for f, h in man.items() if not os.path.exists(os.path.join(ROOT, f)) or hashlib.sha256(open(os.path.join(ROOT, f), 'rb').read()).hexdigest() != h]
    print('files match manifest.json' if not off else 'WARNING: files differ from manifest.json: %s (expected before the later steps of the freeze have run, or after a hand edit)' % ', '.join(off))


def main():
    diff = os.path.join(HERE, 'gate.diff')
    base = ['patch', '-p1', '-N', '-s', '--no-backup-if-mismatch', '-r', os.devnull, '-d', ROOT, '-i', diff]
    f = subprocess.run(base + ['--dry-run'], capture_output=True, text=True)
    if f.returncode == 0:
        if APPLY:
            r = subprocess.run(base, capture_output=True, text=True)
            if r.returncode:
                print('FAILED patch: ' + (r.stdout + r.stderr)[-300:])
                return 1
            print('APPLIED gate.diff')
            manifest_note()
        else:
            print('would apply gate.diff')
        return 0
    rev = subprocess.run(['patch', '-p1', '-R', '-s', '--dry-run', '-d', ROOT, '-i', diff], capture_output=True, text=True)
    if rev.returncode == 0:
        print('ALREADY gate.diff')
        manifest_note()
        return 0
    print('FAILED gate.diff neither applies nor is in place: ' + (f.stdout + f.stderr)[-300:])
    return 1


if __name__ == '__main__':
    sys.exit(main())
