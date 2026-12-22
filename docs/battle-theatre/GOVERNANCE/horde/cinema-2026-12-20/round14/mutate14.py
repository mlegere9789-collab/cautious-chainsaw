#!/usr/bin/env python3
"""Round 14 mutation check of the new code and tests: each mutant is one change in a COPY of the tree (the frozen snapshot, never the shared checkout: the behaviour cache is keyed by the content of every source file), the test file that guards it is run, and the mutant must be KILLED (the test fails).
   python3 mutate14.py <snapshot root> <log>"""
import subprocess, sys, shutil, os, re
S, LOG = sys.argv[1], sys.argv[2]; A = S + '/docs/battle-theatre/app'
M = [
 ('unitDeps without the fire-window conflicts', S + '/tools/bt/gates/q456_lib.mjs', "for (const c of fireConf.get(u.id) || []) s.add(c); ", "", 'tests/q456-deps14.test.mjs'),
 ('film per-man mark to 160 m', A + '/src/overlay.mjs', "export const FILM_INDIVIDUAL_MARK_DIST = 100;", "export const FILM_INDIVIDUAL_MARK_DIST = 160;", 'tests/overlay-marks.test.mjs'),
 ('film mark does not fade out', A + '/src/overlay.mjs', "alpha: mixN(N.alpha, Fa.alpha, t) * (1 - out * out * (3 - 2 * out))", "alpha: mixN(N.alpha, Fa.alpha, t)", 'tests/overlay-marks.test.mjs'),
 ('plate fill stays the tier colour', A + '/src/overlay.mjs', "if (!army || dist <= A.from) return", "if (true) return", 'tests/overlay-marks.test.mjs'),
 ('plate army colour: wrong side', A + '/src/overlay.mjs', "army = A[side]", "army = A[side === 'union' ? 'confederate' : 'union']", 'tests/overlay-marks.test.mjs'),
 ('ground cover squares back to 40 m', A + '/src/ext/vegetation/mesh.mjs', "const C = opts.cell || 12,", "const C = opts.cell || 40,", 'tests/vegetation-shell.test.mjs'),
 ('star width back to a fixed blob (GLSL)', A + '/src/weather3d/shaders.mjs', "float sig = clamp(pxa * uStars.y * (0.62 + 0.38 * mag), 0.02, 0.4);", "float sig = 0.22 + 0.18 * mag;", 'tests/weather3d-stars14.test.mjs'),
 ('star width back to a fixed blob (WGSL)', A + '/src/weather3d/shaders-wgsl.mjs', "let sig = clamp(pxa * W.stars.y * (0.62 + 0.38 * mag), 0.02, 0.4);", "let sig = 0.22 + 0.18 * mag;", 'tests/weather3d-stars14.test.mjs'),
 ('pixel angle taken inside the branch (WGSL)', A + '/src/weather3d/shaders-wgsl.mjs', "let pxa = max(length(dpdx(d)), length(dpdy(d)));", "let pxa = 0.0005;", 'tests/weather3d-stars14.test.mjs'),
]
out = []
for name, f, a, b, t in M:
    src = open(f).read()
    if a not in src: out.append(f'{name}: NOT APPLIED (pattern absent)'); continue
    open(f, 'w').write(src.replace(a, b, 1))
    try:
        p = subprocess.run(['node', '--test', A + '/' + t], capture_output=True, text=True, timeout=900, cwd=S); fails = re.findall(r'^# fail (\d+)', p.stdout, re.M); killed = bool(fails) and int(fails[0]) > 0
        out.append(f'{name}: {"KILLED" if killed else "SURVIVED"} (fail {fails[0] if fails else "?"}, exit {p.returncode}) by {t}')
    finally:
        open(f, 'w').write(src)
    print(out[-1], flush=True)
open(LOG, 'w').write('\n'.join(out) + '\n'); print(sum('KILLED' in o for o in out), 'of', len(out), 'killed')
