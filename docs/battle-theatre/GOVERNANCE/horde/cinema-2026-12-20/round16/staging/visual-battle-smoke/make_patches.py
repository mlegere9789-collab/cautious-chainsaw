#!/usr/bin/env python3
"""Writes the patch and manifest.json of this bundle from a scratch worktree that holds the changes (how they were made; the apply script does not need it).

    python3 -I make_patches.py --tree DIR --since REV [--base origin/main-2hmypf]
DIR is a sparse worktree (cone: docs/battle-theatre/app at least) in which REV is a scratch commit of `base + step 7.8` and the working tree holds this bundle's changes on top of it.  The patch is `git diff --binary REV -- <its files>`
(the new test file added with `git add -N` first; -U1: one line of context, so that the hunks stay clear of the ones of 7.8 in the two files they share); a second scratch tree of the pure base checks that it applies there as well (the hunks of this bundle and of 7.8
are far apart in fx-host.mjs and in the contract).  manifest.json carries the base commit, the patch's files and, per file, the sha256 after the patch with 7.8 under it and after the patch alone on the base (what apply_patch.py --verify compares).
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.abspath(sys.argv[sys.argv.index('--tree') + 1]); SINCE = sys.argv[sys.argv.index('--since') + 1]
BASE = sys.argv[sys.argv.index('--base') + 1] if '--base' in sys.argv else 'origin/main-2hmypf'
A, T = 'docs/battle-theatre/app/', 'docs/battle-theatre/app/tests/'
DEF = [
    ('bsr', 'battle smoke reach: the effects are fed the shots of every animator, also those the crowd driver builds after the seek\'s replay (the guns come last); the smoke of a minute no longer depends on the speed of the machine (DEC-CIN16-VISUAL-10)', 'battle-smoke-reach.patch',
     [A + 'src/anim3d/index.mjs', A + 'src/fx-host.mjs', A + 'docs/FX-HOST-CONTRACT.md', T + 'battle-smoke-reach.test.mjs']),
]
g = lambda *a, cwd=TREE: subprocess.run(['git'] + list(a), cwd=cwd, capture_output=True, text=True, check=True).stdout
base = g('rev-parse', BASE).strip(); man = {'base': base, 'branch': 'origin/main-2hmypf', 'order': 'after step 7.8 (visual-d7-smoke): the two files shared with it are patched in other hunks, so the patch also applies to the base alone', 'patches': []}
for pid, title, fn, files in DEF:
    for f in files:
        if not os.path.exists(os.path.join(TREE, f)): raise SystemExit('missing ' + f)
        subprocess.run(['git', 'add', '-N', f], cwd=TREE, capture_output=True)
    d = subprocess.run(['git', 'diff', '--binary', '-U1', SINCE, '--'] + files, cwd=TREE, capture_output=True).stdout
    open(os.path.join(HERE, fn), 'wb').write(d)
    after7 = {f: hashlib.sha256(open(os.path.join(TREE, f), 'rb').read()).hexdigest() for f in files}
    # the patch alone on the pure base: the base files from git, the patch applied with git apply
    tmp = tempfile.mkdtemp(prefix='bsr-alone-'); alone = {}
    try:
        subprocess.run(['git', 'init', '-q', tmp], check=True)
        for f in files:
            blob = subprocess.run(['git', 'show', base + ':' + f], cwd=TREE, capture_output=True)
            if blob.returncode == 0:
                os.makedirs(os.path.dirname(os.path.join(tmp, f)), exist_ok=True); open(os.path.join(tmp, f), 'wb').write(blob.stdout)
        r = subprocess.run(['git', 'apply', '--whitespace=nowarn', '-p1', os.path.join(HERE, fn)], cwd=tmp, capture_output=True, text=True)
        if r.returncode: raise SystemExit('the patch does not apply to the pure base: ' + r.stderr[:300])
        alone = {f: hashlib.sha256(open(os.path.join(tmp, f), 'rb').read()).hexdigest() for f in files}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    after = {f: ([after7[f]] if after7[f] == alone[f] else [after7[f], alone[f]]) for f in files}
    man['patches'].append({'id': pid, 'title': title, 'file': fn, 'files': files, 'after': after, 'bytes': len(d)})
    print(pid, fn, len(d), 'bytes,', len(files), 'files')
# step 7.8 (visual-d7-smoke) checks its files against its own manifest after every run, and two of them are patched again here: its manifest also accepts the hashes of the files after this patch, so that its second run
# says ALREADY (a patch whose reverse applies) and not `mixed` once 7.9 has run
D7 = os.path.join(HERE, '..', 'visual-d7-smoke', 'manifest.json')
if os.path.exists(D7):
    m7 = json.load(open(D7, encoding='utf8'))
    for q in m7['patches']:
        for f in list(q['after']):
            if f in after7:
                one = q['after'][f] if isinstance(q['after'][f], list) else [q['after'][f]]
                q['after'][f] = one[:1] + ([after7[f]] if after7[f] != one[0] else [])
    json.dump(m7, open(D7, 'w', encoding='utf8'), indent=1, ensure_ascii=False); print('visual-d7-smoke/manifest.json: the hashes after 7.9 added for the files both patch')
json.dump(man, open(os.path.join(HERE, 'manifest.json'), 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print('manifest.json written, base', base[:8])
