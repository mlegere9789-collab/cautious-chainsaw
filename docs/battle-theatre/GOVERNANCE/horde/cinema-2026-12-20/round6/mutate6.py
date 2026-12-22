#!/usr/bin/env python3
"""Mutation check of the Round 6 code: each mutant changes one thing in a source file, the named test file must then FAIL; the file is restored afterwards (also on error).
   python3 -I docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round6/mutate6.py"""
import subprocess, sys, os
ROOT = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip(); APP = ROOT + '/docs/battle-theatre/app/'; PROTO = ROOT + '/docs/battle-theatre/render/prototype/src/'
T = lambda n: APP + 'tests/' + n
M = [  # (label, file, old, new, test)
 ('ramp 25 -> 20 (plan.mjs)', APP + 'src/ext/vegetation/plan.mjs', 'ramp: 25,', 'ramp: 20,', 'vegetation-visit-soft.test.mjs'),
 ('bend 9 -> 6 (plan.mjs)', APP + 'src/ext/vegetation/plan.mjs', 'bendM: 9,', 'bendM: 6,', 'vegetation-visit-soft.test.mjs'),
 ('GLSL ramp 25 -> 20', APP + 'src/ext/vegetation/gl.mjs', 'smoothstep(v, v + 25.0, t)', 'smoothstep(v, v + 20.0, t)', 'vegetation-visit-soft.test.mjs'),
 ('GLSL bend 9 -> 6', APP + 'src/ext/vegetation/gl.mjs', '- 0.5) * 9.0;', '- 0.5) * 6.0;', 'vegetation-visit-soft.test.mjs'),
 ('GLSL no cubic', APP + 'src/ext/vegetation/gl.mjs', 'f = f * f * (3.0 - 2.0 * f);', 'f = f;', 'vegetation-visit-soft.test.mjs'),
 ('GLSL lattice centre (-0.5 dropped)', APP + 'src/ext/vegetation/gl.mjs', '* vec2(sz) - 0.5;', '* vec2(sz);', 'vegetation-visit-soft.test.mjs'),
 ('GLSL fourth cell dropped', APP + 'src/ext/vegetation/gl.mjs', 'visitCell(tex, i0 + ivec2(1, 1), sz, t)', 'visitCell(tex, i0, sz, t)', 'vegetation-visit-soft.test.mjs'),
 ('shell reads the table unfiltered again', APP + 'src/ext/vegetation/shell.mjs', 'float trV = (uVisitOn > 0.5) ? visitSoft(uVisit, uGrid, uT, xz) : 0.0;', 'float trV = (uVisitOn > 0.5) ? textureLod(uVisit, (xz - uGrid.xy) * uGrid.zw, 0.0).r : 0.0;', 'vegetation-visit-soft.test.mjs'),
 ('JS: no clamp at the table edge', APP + 'src/ext/vegetation/plan.mjs', 'Math.min(nz - 1, Math.max(0, j)) * nx + Math.min(nx - 1, Math.max(0, i))', 'j * nx + i', 'vegetation-visit-soft.test.mjs'),
 ('overlay: claims used outside the film view', APP + 'src/overlay.mjs', 'if (this.cinema && this.claims)', 'if (this.claims)', 'overlay-marks.test.mjs'),
 ('overlay: claims ignored', APP + 'src/overlay.mjs', 'for (const b of this.claims) this.placer.boxes.push(b)', 'void b0', 'overlay-marks.test.mjs'),
 ('overlay: compact tray drops the statement', APP + 'src/overlay.mjs', "const t3 = t1 + ' ' +", "const t3 = ' ' +", 'overlay-marks.test.mjs'),
 ('overlay: compact tray drops the pointer', APP + 'src/overlay.mjs', "'Listed in Views, Units.'", "''", 'overlay-marks.test.mjs'),
 ('overlay: compact tray not flagged', APP + 'src/overlay.mjs', 'this.gapTrayCompact = true;', 'this.gapTrayCompact = false;', 'overlay-marks.test.mjs'),
 ('director: Angle back to 130 m', APP + 'src/director.mjs', 'to: { dist: 190, height: 30, yaw: -Math.PI * .5 }', 'to: { dist: 90, height: 30, yaw: -Math.PI * .5 }', 'director.test.mjs'),
 ('director: Devil\'s Den still at 300 m', APP + 'src/director.mjs', 'to: { dist: 120, height: 12, yaw: Math.PI * .86 }', 'to: { dist: 300, height: 12, yaw: Math.PI * .86 }', 'director.test.mjs'),
 ('GLSL DOF: reach test 0.8 -> 0.9', PROTO + 'webgl2.mjs', 'c >= ring * 0.8', 'c >= ring * 0.9', 'cinema-dof.test.mjs'),
 ('GLSL DOF: behind-tap not held to the pixel', PROTO + 'webgl2.mjs', 'if (l > lc) c = min(c, coc);', 'if (l > lc) c = c;', 'cinema-dof.test.mjs'),
 ('GLSL DOF: no area normalisation', PROTO + 'webgl2.mjs', 'float w = cover / max(c * c, 1.0);', 'float w = cover;', 'cinema-dof.test.mjs'),
 ('WGSL DOF: behind-tap not held', PROTO + 'shaders.mjs', 'if (l > lc) { c = min(c, coc); }', 'if (l > lc) { c = c; }', 'cinema-dof.test.mjs'),
 ('WGSL DOF: nearer test 0.98 -> 1.0', PROTO + 'shaders.mjs', 'l < lc * 0.98', 'l < lc * 1.0', 'cinema-dof.test.mjs'),
 ('WGSL DOF: probes 12 -> 8', PROTO + 'shaders.mjs', 'for (var k = 0; k < 12; k++)', 'for (var k = 0; k < 8; k++)', 'cinema-dof.test.mjs'),
]
# not listed: 'v < 1e8' -> 'v < 1e12' is an equivalent mutant (an unwalked cell is 1e9, the ramp then gives 0 for every clock under 1e9 minutes); it was run once and survived for that reason.
killed = 0; survived = []
for label, f, old, new, test in M:
    src = open(f, encoding='utf8', newline='').read()
    if old not in src: print('NO MATCH', label); survived.append(label + ' (no match)'); continue
    open(f, 'w', encoding='utf8', newline='').write(src.replace(old, new, 1))
    try:
        r = subprocess.run(['node', '--test', T(test)], capture_output=True, text=True, timeout=300)
    finally:
        open(f, 'w', encoding='utf8', newline='').write(src)
    dead = r.returncode != 0; killed += dead; print(('KILLED  ' if dead else 'SURVIVED'), label)
    if not dead: survived.append(label)
print(f'{killed} of {len(M)} mutants killed'); [print('survivor:', s) for s in survived]
sys.exit(0 if not survived else 1)
