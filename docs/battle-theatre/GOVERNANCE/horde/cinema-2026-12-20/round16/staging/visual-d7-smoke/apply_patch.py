#!/usr/bin/env python3
"""Applies the staged patch D7-smoke of the software-GL review of 2026-12-24 (the blotch of day-mass-ridge: the documented fires were placed at the world origin; docs/accept/SOFTWARE-GL-REVIEW-2026-12-24.md; README.md here).  Part of the Phase B freeze (freeze_apply.py step 7.8).

    python3 -I apply_patch.py [--root DIR] [--apply] [--only d7s] [--verify]
      dry run by default (git apply --check of every patch); --apply writes; --verify only compares the files the patches touch with manifest.json (sha256 of each file after the patch).
Idempotent: a patch that applies forward is applied; one whose reverse applies is reported ALREADY; one that does neither is an ERROR (the tree has drifted: the patch is against origin/main-2hmypf at 'base' in manifest.json).
After --apply (and on every re-run) the files are checked against manifest.json: a second run changes nothing and says ALREADY for every patch (byte-identical).
The patch is plain `git diff` output (paths a/docs/battle-theatre/..., -p1 from the repository root); it carries its own test (a new file under docs/battle-theatre/app/tests/).  Nothing here is a data file: no key of the
data the layer reads changes (the behaviour-cache key does change: the patch touches docs/battle-theatre/app/src, which is the point of staging it for the one frozen commit).  It does not depend on the patches of visual-d4-d7 (disjoint files) and may run before or after them.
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
    got = [os.path.exists(os.path.join(ROOT, f)) and sha(os.path.join(ROOT, f)) in (h if isinstance(h, list) else [h]) for f, h in p['after'].items()]      # a list: the hash after this patch, then the hash after step 7.9 (visual-battle-smoke) has patched the same file too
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
