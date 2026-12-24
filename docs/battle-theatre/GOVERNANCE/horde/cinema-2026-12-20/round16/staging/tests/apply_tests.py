#!/usr/bin/env python3
"""Applies the test changes of the freeze (written in the rehearsal): freeze-tests.patch (the literal counts of tests/sibling.test.mjs, history.test.mjs, cinema12-reconstruction.test.mjs that the
17 newly drawn units of Johnson's division change, with the reason beside each) and adds app/tests/cinema16-roads.test.mjs (the decisions of DEC-CIN16-ROUTES-1, -3 and DEC-CIN16-ROADS-1 as tests) and app/tests/cinema16-road-conflicts-data.test.mjs (the data of the two road conflicts, DEC-CIN16-ENGINE-1).
    python3 -I apply_tests.py [--root DIR] [--apply]      dry run by default; idempotent (the patch is skipped when its reverse applies cleanly; the test file is compared byte for byte)"""
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 8)))
if '--root' in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index('--root') + 1])
APPLY = '--apply' in sys.argv
rc = 0
patch = os.path.join(HERE, 'freeze-tests.patch')
fwd = subprocess.run(['git', 'apply', '--check', '-p1', patch], cwd=ROOT, capture_output=True, text=True)
if fwd.returncode == 0:
    print('APPLY    freeze-tests.patch')
    if APPLY:
        r = subprocess.run(['git', 'apply', '-p1', patch], cwd=ROOT, capture_output=True, text=True)
        rc = rc or r.returncode
        print('APPLIED  freeze-tests.patch' if r.returncode == 0 else 'ERROR ' + r.stderr[:200])
elif subprocess.run(['git', 'apply', '--check', '-R', '-p1', patch], cwd=ROOT, capture_output=True, text=True).returncode == 0:
    print('ALREADY  freeze-tests.patch')
else:
    print('ERROR    freeze-tests.patch applies neither forward nor in reverse: ' + fwd.stderr[:200].replace('\n', ' '))
    rc = 1
for name in ('cinema16-roads.test.mjs', 'cinema16-road-conflicts-data.test.mjs'):
    src, dst = os.path.join(HERE, name), os.path.join(ROOT, 'docs', 'battle-theatre', 'app', 'tests', name)
    if os.path.exists(dst) and open(dst, 'rb').read() == open(src, 'rb').read():
        print('ALREADY  ' + name)
    else:
        print(('ADD      ' + name) if not os.path.exists(dst) else 'ERROR    ' + name + ' exists and differs')
        rc = rc or (1 if os.path.exists(dst) else 0)
        if APPLY and not os.path.exists(dst):
            shutil.copyfile(src, dst)
            print('WROTE    ' + name)
if not APPLY and rc == 0:
    print('DRY RUN (use --apply)')
sys.exit(rc)
