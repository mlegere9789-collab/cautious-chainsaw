#!/usr/bin/env python3
"""Mutation check of the Round 7 code: each mutant changes one thing in a source file, the named test file must then FAIL; the file is restored afterwards (also on error).
   Run it only while no browser or gate job reads the app (it edits the sources in place).
   python3 -I docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round7/mutate7.py"""
import subprocess, sys
ROOT = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip(); APP = ROOT + '/docs/battle-theatre/app/'
T = lambda n: APP + 'tests/' + n
OV, DI, GL = APP + 'src/overlay.mjs', APP + 'src/director.mjs', APP + 'src/ext/vegetation/gl.mjs'
M = [  # (label, file, old, new, test)
 ('film mark used in the normal view', OV, 'const F = this.cinema && this.filmMark !== false ?', 'const F = this.filmMark !== false ?', 'overlay-marks.test.mjs'),
 ('M key ignored (the toggle never gives the full mark)', OV, 'const F = this.cinema && this.filmMark !== false ?', 'const F = this.cinema ?', 'overlay-marks.test.mjs'),
 ('film mark at full opacity', OV, 'c.globalAlpha = F.alpha; c.fillStyle', 'c.globalAlpha = 1; c.fillStyle', 'overlay-marks.test.mjs'),
 ('film fill as strong as the normal fill', OV, 'fill: 0x14,', 'fill: 0x66,', 'overlay-marks.test.mjs'),
 ('film opacity 0.85 -> 0.5 (under the night floor)', OV, 'alpha: 0.85,', 'alpha: 0.5,', 'overlay-marks.test.mjs'),
 ('film outline drops the tier pattern', OV, 'c.strokeStyle = S.color; c.lineWidth = F.lineW; c.setLineDash(S.dash);', 'c.strokeStyle = S.color; c.lineWidth = F.lineW; c.setLineDash([]);', 'overlay-marks.test.mjs'),
 ('film outline not in the tier colour', OV, 'c.strokeStyle = S.color; c.lineWidth = F.lineW;', "c.strokeStyle = '#ffffff'; c.lineWidth = F.lineW;", 'overlay-marks.test.mjs'),
 ('film mark thins the men (every second one)', OV, 'for (let a = 0; a < w.count; a++) {\n      st.individualPlace', 'for (let a = 0; a < w.count; a += 2) {\n      st.individualPlace', 'overlay-marks.test.mjs'),
 ('film triangle 3 -> 1.5 (under the size floor)', OV, 'r: 3, fill: 0x14', 'r: 1.5, fill: 0x14', 'overlay-marks.test.mjs'),
 ('film underlay narrower than the floor', OV, 'haloW: 1.8, haloA: 0.55', 'haloW: 0.8, haloA: 0.55', 'overlay-marks.test.mjs'),
 ('director: a beat counts as its own chapter', DI, 'while (j > 0 && shots[j].beat) j--;', '', 'director.test.mjs'),
 ('director: the next chapter lands on a beat', DI, 'while (j < shots.length && shots[j].beat) j++;', '', 'director.test.mjs'),
 ('director: rack focus eased from the wrong end', DI, 'smootherstep((u - r.u0) / Math.max(1e-6, r.u1 - r.u0))', 'smootherstep((u - r.u1) / Math.max(1e-6, r.u1 - r.u0))', 'director.test.mjs'),
 ('director: the low beat loses its eye height', DI, 'h(x, z) + Math.max(clear, shot.eye)', 'h(x, z) + clear', 'director.test.mjs'),
 ('director: a beat takes the whole framing scale', DI, '1 + (k0 - 1) * (shot.kw ?? 1)', 'k0', 'director.test.mjs'),
 ('director: the cannonade cut-in leaves the printed window', DI, "t: day(7, 3, 13, 2), place: 'Cemetery Ridge'", "t: day(7, 3, 12, 0), place: 'Cemetery Ridge'", 'director.test.mjs'),
 ('director: the rack beat has no rack', DI, 'rack: { from: 0.36, to: 1, u0: 0.18, u1: 0.62 }, ', '', 'director.test.mjs'),
 ('trees: an oak with a lobe amplitude out of range', GL, 'oak: [0.32, 0.9, 0.16]', 'oak: [0.9, 0.9, 0.16]', 'cinema-trees.test.mjs'),
 ('trees: a species of the data with no look', GL, 'butternut: [0.28, 1.1, 0.22], ', '', 'cinema-trees.test.mjs'),
 ('trees: the near mesh loses a ring', GL, 'NEAR_MESH = [16, 11]', 'NEAR_MESH = [16, 10]', 'cinema-trees.test.mjs'),
 ('trees: the shadow pass no longer reads the look table', GL, 'gl.uniform1f(U.uTrunk, 0); gl.uniform3fv(U.uSpC, this.spC);', 'gl.uniform1f(U.uTrunk, 0);', 'cinema-trees.test.mjs'),
 ('trees: the shadow caster is another crown', GL, 'const TREE_SHADOW_VS = `${TREE_VS_BODY}', 'const TREE_SHADOW_VS = `${TREE_VS_BODY.replace("crownP(m.x, v,", "crownP(m.x, v,")}', 'cinema-trees.test.mjs'),
]
# the last mutant above replaces a string by itself in the body, so the caster text changes shape (the template is no longer the plain body): the test reads the declaration, so it must fail.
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
