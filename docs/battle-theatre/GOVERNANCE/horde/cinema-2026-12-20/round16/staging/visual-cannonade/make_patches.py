#!/usr/bin/env python3
"""Writes cannonade.patch and manifest.json of this bundle from a scratch worktree (how they were made; the apply script does not need it).

    python3 -I make_patches.py --tree DIR --since REV [--base origin/main-2hmypf]
DIR is a sparse worktree in which REV is a scratch commit of `base + steps 7.7 to 7.9` and the working tree holds this bundle's changes on top of it.  The patch is `git diff --binary -U1 REV -- <its files>` (the new test file added with
`git add -N` first).  manifest.json carries the base commit, the files and, per file, the sha256 after the patch."""
import hashlib, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.abspath(sys.argv[sys.argv.index('--tree') + 1]); SINCE = sys.argv[sys.argv.index('--since') + 1]
BASE = sys.argv[sys.argv.index('--base') + 1] if '--base' in sys.argv else 'origin/main-2hmypf'
A, T = 'docs/battle-theatre/app/', 'docs/battle-theatre/app/tests/'
FILES = ['tools/bt/gun_fire_windows.py', 'tools/bt/build_gun_record.py', A + 'data/gun-fire-record.json', A + 'src/history/real.mjs', A + 'src/history/fire-windows.mjs', A + 'src/stage.mjs', A + 'src/crowd/anim.mjs', A + 'src/crowd/gun-scene.mjs',
         A + 'src/ui/gun-cue.mjs', A + 'src/ui/card.mjs', A + 'data-contract.md', A + 'src/crowd/round-spread.mjs', T + 'cannonade-play.test.mjs', T + 'cannonade-window-cap.test.mjs', T + 'gun-fire-windows.test.mjs', T + 'gun-detachment.test.mjs', T + 'gun-fire-basis.test.mjs']
TITLE = 'the Great Cannonade of 3 July played from the words of the reports: 26 windows for 13 batteries, the pieces a report names (Washington\'s eight Napoleons, stand-ins marked), the signal (one_pm / two_pm) and the Union end (own / hunt) selectable, none the default (DEC-CIN16-VISUAL-14)'
g = lambda *a: subprocess.run(['git'] + list(a), cwd=TREE, capture_output=True, text=True, check=True).stdout
base = g('rev-parse', BASE).strip()
for f in FILES:
    if not os.path.exists(os.path.join(TREE, f)): raise SystemExit('missing ' + f)
    subprocess.run(['git', 'add', '-N', f], cwd=TREE, capture_output=True)
d = subprocess.run(['git', 'diff', '--binary', '-U1', SINCE, '--'] + FILES, cwd=TREE, capture_output=True).stdout
open(os.path.join(HERE, 'cannonade.patch'), 'wb').write(d)
after = {f: [hashlib.sha256(open(os.path.join(TREE, f), 'rb').read()).hexdigest()] for f in FILES}
# DEC-CIN16-VISUAL-16: history/real.mjs is also edited by freeze steps 1 to 7.6 (the full freeze order), so the file differs from the 7.7-to-7.9-only tree this bundle was first made on: the hash of that tree stays a valid state (the patch applies to both; the hunk is the same).
OLD = os.path.join(HERE, 'manifest.json')
if os.path.exists(OLD):
    old = json.load(open(OLD, encoding='utf8'))['patches'][0]['after']
    for f in FILES:
        if f.endswith('src/history/real.mjs') and f in old:
            after[f] = sorted(set(after[f] + (old[f] if isinstance(old[f], list) else [old[f]])))
man = {'base': base, 'branch': 'origin/main-2hmypf', 'order': 'after step 7.9 (visual-battle-smoke); no file is shared with 7.7 to 7.9, so it also applies to the base alone',
       'patches': [{'id': 'cnn', 'title': TITLE, 'file': 'cannonade.patch', 'files': FILES, 'after': after, 'bytes': len(d)}]}

json.dump(man, open(os.path.join(HERE, 'manifest.json'), 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print('cannonade.patch', len(d), 'bytes,', len(FILES), 'files; manifest.json written, base', base[:8])
