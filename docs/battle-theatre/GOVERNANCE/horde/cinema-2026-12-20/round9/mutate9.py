#!/usr/bin/env python3
"""Mutation check of the Round 9 code: each mutant changes one thing in a source file, the named test must then FAIL; the file is restored afterwards (also on error).
   Run it only while no browser or gate job reads the app (it edits the sources in place).
   python3 -I docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round9/mutate9.py"""
import subprocess, sys
ROOT = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip(); APP = ROOT + '/docs/battle-theatre/app/'
S = lambda p: APP + 'src/' + p; T = lambda n: ('node', '--test', APP + 'tests/' + n); PY = lambda n: ('python3', '-I', APP + 'tests/' + n)
PLC, SEP, REL, DIR = S('history/placement.mjs'), S('history/separate.mjs'), S('history/real.mjs'), S('director.mjs')
FS, FW, MS, OV, RV, GL, FP, MU, RC, TH = S('crowd/flag-shader.mjs'), S('flag-wind.mjs'), S('crowd/meshes.mjs'), S('overlay.mjs'), S('ext/vegetation/reveal.mjs'), S('ext/vegetation/gl.mjs'), S('anim3d/fire-plan.mjs'), S('anim3d/musketry.mjs'), S('anim3d/recoil.mjs'), S('theatre.mjs')
PT, ST, FT, FG, RT, CT, TT, OT, RVT, BT = T('cinema9-placement.test.mjs'), T('cinema9-separate.test.mjs'), T('cinema9-flags.test.mjs'), PY('cinema9-flags-glsl.py'), T('cinema9-recoil.test.mjs'), T('cinema9-cue.test.mjs'), T('cinema9-trees.test.mjs'), T('overlay-marks.test.mjs'), T('cinema8-reveal.test.mjs'), T('cinema8-beats.test.mjs')
M = [  # (label, file, old, new, test)
 ('placement: a unit stands with the heading of its last leg again', REL, "heading_deg: it.headingDeg ? it.headingDeg : (lastHead ?? it.headingDeg)", "heading_deg: lastHead ?? it.headingDeg", PT),
 ('placement: a group with a short approach faces north again', PLC, "return distM(line[i], line[i + 1]) > 0.5 ? bearingDegLL(line[i], line[i + 1]) : 0; };", "return 0; };", ST),
 ('placement: the ledger places are not separated', PLC, "const res = separateGroups(list);", "const res = separateGroups(list.filter(g => g.ref.poId == null));", PT),
 ('placement: a position stands only to the end of its own day', PLC, "to: Math.max(w.to, ...g.leaves.map(l => endOf(l.id, w.from, g.id)))", "to: w.to", PT),
 ('placement: a ledger group may be moved off the loaded ground', PLC, "allow: insideOf(g.ls, g.pack), strips: stripsOf(g.ls, g.pack, g.hd)", "allow: () => true, strips: stripsOf(g.ls, g.pack, g.hd)", PT),
 ('placement: the stops of the ledgers are packed with the heading 0', PLC, "hd = distM(from, target) > 30 ? bearingDegLL(from, target) : (prevHd || tangentDeg(p0.line, target))", "hd = distM(from, target) > 30 ? bearingDegLL(from, target) : 0", PT),
 ('separate: the ring search is gone', SEP, "if (!g.fixed && near.length && cap > 0 && hits()) {", "if (false) {", ST),
 ('separate: windows are not read', SEP, "(a.from != null && b.from != null && a.from < b.to && b.from < a.to)", "false", ST),
 ('separate: a fixed group moves', SEP, [("if (!g.fixed && near.length) for (let it = 0;", "if (near.length) for (let it = 0;"), ("const cap = g.fixed ? 0 : capOfSigma", "const cap = capOfSigma")], None, ST),       # both guards: the cap alone or the loop alone changes nothing
 ('separate: the ground is not asked', SEP, "if (!allow(dx, dy)) break;", "", ST),
 ('separate: the ring search ignores the ground', SEP, "if (!allow(cx, cy)) continue;", "", ST),
 ('separate: far groups are not looked at', SEP, "Math.hypot(o.c.x - cg.x, o.c.y - cg.y) <= o.c.r + cg.r + cap + clearM + 2 * SEPARATE.eps", "false", ST),
 ('flags (GLSL): a calm flag does not hang', FS, "float psi = (1.0 - k) * 1.25, L", "float psi = 0.0 * (1.0 - k) * 1.25, L", FG),
 ('flags (GLSL): the fly does not turn downwind', FS, "float c = dot(fx, th), s = fx.x * th.y - fx.y * th.x; r.xz", "float c = 1.0, s = 0.0; r.xz", FG),
 ('flags (GLSL): the wind of the bearer is read in the wrong frame', FS, "vec3 wl = rotY(-yaw, vec3(uFlagA.x, 0.0, uFlagA.y));", "vec3 wl = rotY(yaw, vec3(uFlagA.x, 0.0, uFlagA.y));", FG),
 ('flags (GLSL): no ripple with the clock', FS, "- uFlagA.w * (2.2 + 3.6 * k) + ax.y * 2.3", "+ ax.y * 2.3", FG),
 ('flags (GLSL): 12 stripes', FS, "int(floor(uv.y * 13.0)) & 1) == 0 ? FL_RED", "int(floor(uv.y * 12.0)) & 1) == 0 ? FL_RED", FG),
 ('flags (GLSL): the canton is a half of the fly', FS, "float cw = 0.42 * fly, ch = hoist * 7.0 / 13.0;", "float cw = 0.5 * fly, ch = hoist * 7.0 / 13.0;", FG),
 ('flags (GLSL): 35 stars always', FS, "bool s35 = uFlagB.x > 34.5;", "bool s35 = true;", FG),
 ('flags (GLSL): the battle flag has no centre star', FS, "if (uFlagB.y > 12.5 && flagStar", "if (false && flagStar", FG),
 ('flags (GLSL): the gap flags are not hatched', FS, "bool hatch = (((int(floor(px.x + px.y)) >> 3) & 1) == 0) && (kind != 3 || edge < 10.0);", "bool hatch = false;", FG),
 ('flags (GLSL): the Union regimental colour is red', FS, "vec3 base = kind == 3 ? FL_GREEN : FL_GAP;", "vec3 base = kind == 3 ? FL_GREEN : FL_RED;", FG),
 ('flags: the star count changes on 5 July', FW, "STARS35_FROM = (30 + 4 - 1) * 1440", "STARS35_FROM = (30 + 5 - 1) * 1440", FT),
 ('flags: the wind direction of the plan changes', FW, "FROM_DEG = 191.25", "FROM_DEG = 90", FT),
 ('flags: the cloth carries no marker byte', MS, "this.vb[o + 19] = cloth ? 255 : 0;", "this.vb[o + 19] = 0;", FT),
 ('flags: the cloth carries no v', MS, "Math.round(m.uv[i * 2 + 1] * 255)", "0", FT),
 ('flags (WGSL): the cloth is not displaced', S('crowd/shaders-wgsl.mjs'), "if (cl) { let c2 = flagCloth(sp0, ax, fd,", "if (false) { let c2 = flagCloth(sp0, ax, fd,", FT),
 ('recoil: the stop time doubles the displacement', RC, "dx = V * I.stopS / 2", "dx = V * I.stopS", RT),
 ('recoil: the gas is forgotten', RC, "J = I.ballKg * v + I.gasFactor * I.chargeKg * v", "J = I.ballKg * v", RT),
 ('recoil: the torso does not move in the fire clip', MU, "spE: [1 - lean, -23, 0], pel: pelK }", "spE: [1 - lean, -23, 0], pel: pel0 }", RT),
 ('recoil: the torso stays back', MU, "hdE: [5, -34, 8], pel: pel0 }, 'smooth');", "hdE: [5, -34, 8] }, 'smooth');", RT),
 ('cue: the window is open at the end', FP, "this.shotTime(i, k) < t1; k++) n++;", "this.shotTime(i, k) < t1 + 5; k++) n++;", CT),
 ('cue: the latest shot is the first', FP, "best = Math.max(best, this.shotTime(i, k)); }", "best = best === -Infinity ? this.shotTime(i, k) : best; }", CT),
 ('cue: the report goes at double the speed of sound', OV, "front = since == null || since < 0 ? null : c * since,", "front = since == null || since < 0 ? null : 2 * c * since,", CT),
 ('cue: the ring is drawn for a report that has passed the eye', OV, "f.frontM < Math.max(60, p[2] + 40)", "true", CT),
 ('cue: powder is counted by a wrong charge', OV, "CHARGE_G = 3.8879346", "CHARGE_G = 2", CT),
 ('reveal: acts where nobody stands', RV, "gate = men == null ? 1 : smooth(0, REVEAL.menFull, men - 0.5)", "gate = 1", RVT),
 ('reveal: off in the normal view again', RV, "want = opts.enabled == null ? true : !!opts.enabled", "want = opts.enabled == null ? !!opts.cinema : !!opts.enabled", RVT),
 ('reveal: men outside the disc are counted', RV, "dx * dx + dz * dz <= r2) n += st.count[i]", "dx * dx + dz * dz <= 1e12) n += st.count[i]", RVT),
 ('reveal marks: no full mark in the disc', OV, "if (D && (q[0] - D.x)", "if (false && (q[0] - D.x)", OT),
 ('reveal marks: the disc applies in the normal view', OV, "const D = F && this.revealDisc", "const D = this.revealDisc", OT),
 ('trees: a trunk in shade is dark again', GL, "float ao = bark ? 0.82 :", "float ao = bark ? 0.5 :", TT),
 ('trees: no skylight on a trunk', GL, 'if (bark) c += col * vec3(0.30, 0.28, 0.25)', 'if (false) c += col * vec3(0.30, 0.28, 0.25)', TT),
 ('trees: a twig is as thick as its limb', GL, "rad = r0 * 0.33 *", "rad = r0 * 0.95 *", TT),
 ('trees: no twigs', GL, "TWIG_COUNT = 14,", "TWIG_COUNT = 0,", TT),
 ('trees: the crown edge is not scalloped', GL, "if (rim > 0.45 && sc <", "if (false && sc <", TT),
 ('gap shot: it is not solo', DIR, "this.ids = s.solo ? new Set(s.units) : this.clauseIds(s.row, s.units);", "this.ids = this.clauseIds(s.row, s.units);", BT),
 ('gap shot: one unit is not enough', DIR, "minN: this.shot && this.shot.solo ? 1 : MIN_PLACED", "minN: MIN_PLACED", BT),
 ('gap shot: no sentence on the picture', DIR, "gap: 'Registered gap: the march", "gap_: 'Registered gap: the march", BT),
 ('theatre: the host is never given the wind', TH, "this.host.setFlagWind(flagWindOf(", "void (flagWindOf(", FT),
]
only = sys.argv[1:]; M = [m for m in M if not only or any(o in m[0] for o in only)]       # an argument keeps the mutants whose label contains it
killed = 0; survived = []
for label, f, old, new, test in M:
    src = open(f, encoding='utf8', newline='').read(); pairs = old if isinstance(old, list) else [(old, new)]
    if any(o not in src for o, _ in pairs): print('NO MATCH', label); survived.append(label + ' (no match)'); continue
    mut = src
    for o, n in pairs: mut = mut.replace(o, n, 1)
    open(f, 'w', encoding='utf8', newline='').write(mut)
    try:
        r = subprocess.run(list(test), capture_output=True, text=True, timeout=900)
    finally:
        open(f, 'w', encoding='utf8', newline='').write(src)
    dead = r.returncode != 0; killed += dead; print(('KILLED  ' if dead else 'SURVIVED'), label, flush=True)
    if not dead: survived.append(label)
print(f'{killed} of {len(M)} mutants killed'); [print('survivor:', s) for s in survived]
sys.exit(0 if not survived else 1)
