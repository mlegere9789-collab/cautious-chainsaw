#!/usr/bin/env python3
"""Writes the patch and manifest.json of this bundle from a scratch worktree that holds the changes (how they were made; the apply script does not need it).

    python3 -I make_patches.py --tree DIR [--base origin/main-2hmypf]
DIR is a sparse worktree of the base commit (cone: docs/battle-theatre/app at least) with the changes in place.  The patch is `git diff --binary BASE -- <its files>` with the new test file added with `git add -N` first;
manifest.json carries the base commit, the patch's files and the sha256 of each file after the patch (what apply_patch.py --verify compares).
"""
import hashlib, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.abspath(sys.argv[sys.argv.index('--tree') + 1])
BASE = sys.argv[sys.argv.index('--base') + 1] if '--base' in sys.argv else 'origin/main-2hmypf'
A, T = 'docs/battle-theatre/app/', 'docs/battle-theatre/app/tests/'
DEF = [
    ('d7s', 'D7 smoke: the documented fires are drawn at their own places, never at the world origin (the pale blotch of day-mass-ridge) (DEC-CIN16-VISUAL-6)', 'd7-smoke-place.patch',
     [A + 'src/fx-host.mjs', A + 'src/fx3d/fire.mjs', A + 'docs/FX-HOST-CONTRACT.md', T + 'd7-smoke-place.test.mjs']),
]
g = lambda *a: subprocess.run(['git'] + list(a), cwd=TREE, capture_output=True, text=True, check=True).stdout
base = g('rev-parse', BASE).strip(); man = {'base': base, 'branch': 'origin/main-2hmypf', 'patches': []}
for pid, title, fn, files in DEF:
    for f in files:
        if not os.path.exists(os.path.join(TREE, f)): raise SystemExit('missing ' + f)
        subprocess.run(['git', 'add', '-N', f], cwd=TREE, capture_output=True)
    d = subprocess.run(['git', 'diff', '--binary', base, '--'] + files, cwd=TREE, capture_output=True).stdout
    open(os.path.join(HERE, fn), 'wb').write(d)
    after = {f: hashlib.sha256(open(os.path.join(TREE, f), 'rb').read()).hexdigest() for f in files}
    man['patches'].append({'id': pid, 'title': title, 'file': fn, 'files': files, 'after': after, 'bytes': len(d)})
    print(pid, fn, len(d), 'bytes,', len(files), 'files')
json.dump(man, open(os.path.join(HERE, 'manifest.json'), 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print('manifest.json written, base', base[:8])
