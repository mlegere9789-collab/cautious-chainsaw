#!/usr/bin/env python3
"""Round 15 mutation check of the new code and tests: each mutant is one change in the PRIVATE worktree (never the shared checkout: the behaviour cache is keyed by the content of every source file); the test file that guards it is run, and the file is put back.
   python3 mutate15.py <worktree root> <log>"""
import subprocess, sys, re
S, LOG = sys.argv[1], sys.argv[2]; A = S + '/docs/battle-theatre/app'
M = [
 ('cover refinement never splits (tolerance huge)', A + '/src/ext/vegetation/mesh.mjs', "opts.refineTol ?? 0.25", "opts.refineTol ?? 1e9", 'tests/vegetation-shell.test.mjs'),
 ('cover refinement decides per triangle, not per edge (T-junctions)', A + '/src/ext/vegetation/mesh.mjs', "if ((x2 - x1) ** 2 + (z2 - z1) ** 2 <= MINL2) return false; const k = key(x1, z1, x2, z2);", "if ((x2 - x1) ** 2 + (z2 - z1) ** 2 <= MINL2 || x1 > x2) return false; const k = key(x1, z1, x2, z2);", 'tests/vegetation-shell.test.mjs'),
 ('cover refinement loses the area (drops the last piece of a 3-split)', A + '/src/ext/vegetation/mesh.mjs', "abx, abz, bcx, bcz, cax, caz);\n      else if (n === 1)", "abx, abz, bcx, bcz, ax, az);\n      else if (n === 1)", 'tests/vegetation-shell.test.mjs'),
 ('plate army alpha back to 0.26', A + '/src/overlay.mjs', "from: 300, to: 600, alpha: 0.15,", "from: 300, to: 600, alpha: 0.26,", 'tests/overlay-marks.test.mjs'),
 ('plate army alpha ignores the share scale', A + '/src/overlay.mjs', "alpha: tierAlpha + (A.alpha * scale - tierAlpha) * k", "alpha: tierAlpha + (A.alpha - tierAlpha) * k", 'tests/overlay-marks.test.mjs'),
 ('smoke back to one shadow for the whole cloud (GLSL)', A + '/src/fx3d/shaders.mjs', "float shadow = exp(-min(od * n, 8.0) * tf);", "float shadow = exp(-0.5 * min(od * n, 8.0));", 'tests/cinema15-smoke.test.mjs'),
 ('smoke back to one shadow for the whole cloud (WGSL)', A + '/src/fx3d/shaders.mjs', "let shadow = exp(-min(od * n, 8.0) * tf);", "let shadow = exp(-0.5 * min(od * n, 8.0));", 'tests/cinema15-smoke.test.mjs'),
 ('decal lift gets the layer back as a height (rim)', A + '/src/ext/vegetation/gl.mjs', "float lift = 0.05 + dist * 0.0011 + min(0.3 * lap, 1.2);", "float lift = 0.05 + a.w * 0.045 + dist * 0.0011 + min(0.3 * lap, 1.2);", 'tests/cinema15-decal.test.mjs'),
 ('decal layer margin no longer along the ray', A + '/src/ext/vegetation/gl.mjs', "toEye * (a.w * (0.045 + dist * 0.00055) / max(length(toEye), 1.0))", "toEye * (0.0 / max(length(toEye), 1.0))", 'tests/cinema15-decal.test.mjs'),
 ('vegetation chip says shown on every renderer', A + '/src/ext/vegetation/index.mjs', "s.ctx.host.api === 'webgl2' ? 'Vegetation of 1863 shown' : 'Vegetation of 1863 NOT drawn on this renderer (WebGL2 only)'", "'Vegetation of 1863 shown'", 'tests/cinema15-chip.test.mjs'),
]
out = []
for name, f, a, b, t in M:
    src = open(f).read()
    if a not in src: out.append(f'{name}: NOT APPLIED (pattern absent)'); print(out[-1], flush=True); continue
    open(f, 'w').write(src.replace(a, b, 1))
    try:
        p = subprocess.run(['node', '--test', A + '/' + t], capture_output=True, text=True, timeout=900, cwd=S); fails = re.findall(r'^# fail (\d+)', p.stdout, re.M); killed = bool(fails) and int(fails[0]) > 0
        out.append(f'{name}: {"KILLED" if killed else "SURVIVED"} (fail {fails[0] if fails else "?"}, exit {p.returncode}) by {t}')
    finally:
        open(f, 'w').write(src)
    print(out[-1], flush=True)
open(LOG, 'w').write('\n'.join(out) + '\n'); print(sum('KILLED' in o for o in out), 'of', len(out), 'killed')
