#!/usr/bin/env python3
"""Applies the staged patch battle-smoke of the Cinema backlog (does the fire of the batteries and the infantry reach the effects pass as smoke: the effect replay after a seek is fed every animator, also the ones the crowd driver builds later; README.md here).  Part of the Phase B freeze (freeze_apply.py step 7.9).

    python3 -I apply_patch.py [--root DIR] [--apply] [--only bsr] [--verify]
      dry run by default (git apply --check of every patch); --apply writes; --verify only compares the files the patches touch with manifest.json (sha256 of each file after the patch).
Idempotent: a patch that applies forward is applied; one whose reverse applies is reported ALREADY; one that does neither is an ERROR (the tree has drifted: the patch is against origin/main-2hmypf at 'base' in manifest.json, with or without step 7.8 below it: the hunks are far from those of 7.8).
After --apply (and on every re-run) the files are checked against manifest.json: a second run changes nothing and says ALREADY for every patch (byte-identical).
The patch is plain `git diff` output (paths a/docs/battle-theatre/..., -p1 from the repository root); it carries its own test (a new file under docs/battle-theatre/app/tests/).  Nothing here is a data file: no key of the
data the layer reads changes (the behaviour-cache key does change: the patch touches docs/battle-theatre/app/src, which is the point of staging it for the one frozen commit).  It does not depend on the patches of visual-d4-d7 (disjoint files) and may run before or after them. It touches two files that step 7.8 (visual-d7-smoke) also touches (fx-host.mjs, docs/FX-HOST-CONTRACT.md) in other hunks: the order of the freeze is 7.8 then 7.9, manifest.json holds the hashes of the files after both (a tree that has this patch alone says `mixed` for those two files and nothing else).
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
