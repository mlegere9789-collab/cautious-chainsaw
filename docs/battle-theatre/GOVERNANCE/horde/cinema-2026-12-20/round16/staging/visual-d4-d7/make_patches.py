#!/usr/bin/env python3
"""Writes the four patches and manifest.json of this bundle from a scratch worktree that holds the changes (how they were made; the apply script does not need it).

    python3 -I make_patches.py --tree DIR [--base origin/main-2hmypf]
DIR is a sparse worktree of the base commit (cone: docs/battle-theatre/app and docs/battle-theatre/render at least) with the changes in place.  Each patch is `git diff --binary BASE -- <its files>` with the new test files added
with `git add -N` first; manifest.json carries the base commit, every patch's files and the sha256 of each file after the patch (what apply_patch.py --verify compares).
"""
import hashlib, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.abspath(sys.argv[sys.argv.index('--tree') + 1])
BASE = sys.argv[sys.argv.index('--base') + 1] if '--base' in sys.argv else 'origin/main-2hmypf'
A, R, T = 'docs/battle-theatre/app/', 'docs/battle-theatre/render/prototype/src/', 'docs/battle-theatre/app/tests/'
DEF = [
    ('d4', 'D4 vegetation ground layer: the seam between two grounds blends toward the neighbour\'s colour (DEC-CIN16-VISUAL-1)', 'd4-seam.patch',
     [A + 'src/ext/vegetation/coverage.mjs', A + 'src/ext/vegetation/gl.mjs', A + 'src/ext/vegetation/index.mjs', T + 'd4-seam.test.mjs', T + 'cinema10-feather.test.mjs', T + 'vegetation-glsl-dump.mjs', T + 'vegetation-glsl.py']),
    ('d5', 'D5 map labels: wrapped and never cut inside a number, painted over the structure outlines, badges moved off labels (DEC-CIN16-VISUAL-2)', 'd5-labels.patch',
     [A + 'src/label-placer.mjs', A + 'src/overlay.mjs', A + 'src/theatre.mjs', A + 'src/structures/overlay.mjs', A + 'src/ext/site-places.mjs', A + 'src/ext/monuments.mjs', T + 'd5-labels.test.mjs', T + 'cinema10-cue-plan.test.mjs']),
    ('d6', 'D6 crowd far level of detail: the dab keeps the width of a man, in three tones (DEC-CIN16-VISUAL-3)', 'd6-far-dab.patch',
     [A + 'src/crowd/lod.mjs', A + 'src/crowd/shaders-gl.mjs', A + 'src/crowd/shaders-wgsl.mjs', T + 'd6-far-dab.test.mjs']),
    ('d7', 'D7 ground shader: detail octaves fade with the pixel footprint, anisotropy to the driver maximum (DEC-CIN16-VISUAL-4)', 'd7-ground.patch',
     [R + 'webgl2.mjs', R + 'shaders.mjs', R + 'webgpu.mjs', T + 'd7-ground.test.mjs', T + 'd6-d7-wgsl.mjs']),
]
g = lambda *a: subprocess.run(['git'] + list(a), cwd=TREE, capture_output=True, text=True, check=True).stdout
base = g('rev-parse', BASE).strip(); man = {'base': base, 'branch': BASE, 'patches': []}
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
