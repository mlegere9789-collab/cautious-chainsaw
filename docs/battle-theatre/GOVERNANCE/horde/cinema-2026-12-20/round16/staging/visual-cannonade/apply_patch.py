#!/usr/bin/env python3
"""Applies the staged patch cannonade (DEC-CIN16-VISUAL-14: the Great Cannonade of 3 July is played from the words of the reports: windows for the batteries whose reports put them in action with a clock, the pieces a report names, the alternatives of the signal and of the Union end selectable; README.md here).  Part of the Phase B freeze (freeze_apply.py step 7.95, after 7.9).

    python3 -I apply_patch.py [--root DIR] [--apply] [--only cnn] [--verify]
      dry run by default (git apply --check of every patch); --apply writes; --verify only compares the files the patches touch with manifest.json (sha256 of each file after the patch).
Idempotent: a patch that applies forward is applied; one whose reverse applies is reported ALREADY; one that does neither is an ERROR (the tree has drifted: the patch is against origin/main-2hmypf at 'base' in manifest.json with steps 7.7 to 7.9 under it).
After --apply (and on every re-run) the files are checked against manifest.json: a second run changes nothing and says ALREADY for every patch (byte-identical).
The patch is plain `git diff` output (paths a/docs/battle-theatre/..., a/tools/bt/..., -p1 from the repository root); it carries its own test (docs/battle-theatre/app/tests/cannonade-play.test.mjs) and the updated expectations of three existing tests (gun-detachment, gun-fire-basis, gun-fire-windows).
It DOES touch a keyed data file (app/data/gun-fire-record.json) and app/src: the behaviour-cache key changes, which is the point of staging it for the one frozen commit (one fill costs about 3.5 h). It touches tools/bt (the window builder) so that `python3 -I tools/bt/build_gun_record.py --check` is true on the patched tree.
"""
import hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 8)))
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
APPLY, VERIFY = '--apply' in sys.argv, '--verify' in sys.argv
ONLY = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None
MAN = json.load(open(os.path.join(HERE, 'manifest.json'), encoding='utf8'))
PATCHES = [p for p in MAN['patches'] if ONLY is None or p['id'] in ONLY]


def git_apply(args, patch):
    return subprocess.run(['git', 'apply', '--whitespace=nowarn', '-p1'] + args + [patch], cwd=ROOT, capture_output=True, text=True)


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        h.update(f.read())
    return h.hexdigest()


def state(p):
    """'done' when every file the patch touches has the recorded hash, 'todo' when none has, else 'mixed'"""
    got = [os.path.exists(os.path.join(ROOT, f)) and sha(os.path.join(ROOT, f)) in (h if isinstance(h, list) else [h]) for f, h in p['after'].items()]      # a list: the hash with step 7.8 under it (freeze order), then the hash with this patch alone on the base
    return 'done' if all(got) else 'todo' if not any(got) else 'mixed'


rc = 0
for p in PATCHES:
    patch = os.path.join(HERE, p['file'])
    if VERIFY:
        s = state(p)
        print(('OK       ' if s == 'done' else 'DIFFERS  ') + p['id'] + ' ' + p['title'] + ('' if s == 'done' else ' (' + s + ')'))
        rc = rc or (0 if s == 'done' else 1)
        continue
    fwd = git_apply(['--check'], patch)
    if fwd.returncode == 0:
        print('APPLY    ' + p['id'] + ' ' + p['title'])
        if APPLY:
            r = git_apply([], patch)
            if r.returncode:
                print('ERROR    ' + p['id'] + ': ' + r.stderr[:240].replace('\n', ' '))
                rc = 1
                break
            s = state(p)
            print('APPLIED  ' + p['id'] + (' (files match manifest.json)' if s == 'done' else ' (WARNING: files differ from manifest.json: ' + s + ')'))
            rc = rc or (0 if s == 'done' else 1)
    elif git_apply(['--check', '-R'], patch).returncode == 0:
        s = state(p)
        print('ALREADY  ' + p['id'] + ' ' + p['title'] + ('' if s == 'done' else '   (WARNING: the files differ from manifest.json: ' + s + ')'))
        rc = rc or (0 if s == 'done' else 1)
    else:
        print('ERROR    ' + p['id'] + ' applies neither forward nor in reverse: ' + fwd.stderr[:240].replace('\n', ' '))
        rc = 1
        break
if not APPLY and not VERIFY and rc == 0:
    print('DRY RUN (use --apply)')
sys.exit(rc)
