#!/usr/bin/env python3
"""Mutation check of the Round 10 code: each mutant changes one thing in a source file, the named test must then FAIL; the file is restored afterwards (also on error).
   Run it only while no browser or gate job reads the app (it edits the sources in place): the round ran it on a worktree.
   python3 -I docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round10/mutate10.py [label substring ...]"""
import subprocess, sys
ROOT = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip(); APP = ROOT + '/docs/battle-theatre/app/'
S = lambda p: APP + 'src/' + p; T = lambda n: ('node', '--test', APP + 'tests/' + n)
GL, GR, TH, SK, RB, DIR = S('ext/vegetation/gl.mjs'), S('grade.mjs'), S('theatre.mjs'), APP + 'tests/sky.spec.mjs', APP + 'tests/robust.mjs', S('director.mjs')
CFG, ENV = S('config.mjs'), S('environment.mjs')
UA, CA, CR, LB, MS, FL, CP, OV, CV, VI, TI = S('anim3d/unit-anim.mjs'), S('crowd/anim.mjs'), S('crowd/crowd.mjs'), S('figures3d/library.mjs'), S('crowd/meshes.mjs'), S('figures3d/flags.mjs'), S('cue-plan.mjs'), S('overlay.mjs'), S('ext/vegetation/coverage.mjs'), S('ext/vegetation/index.mjs'), S('figures3d/index.mjs')
NT, RT, BTT, BT, LT, CT, TT, FT, DT, OT = T('cinema10-night.test.mjs'), T('cinema10-robust.test.mjs'), T('cinema8-beats.test.mjs'), T('cinema10-bearer.test.mjs'), T('cinema10-flag-lod.test.mjs'), T('cinema10-cue-plan.test.mjs'), T('cinema10-trees.test.mjs'), T('cinema10-feather.test.mjs'), T('director.test.mjs'), T('cinema10-night.test.mjs')
M = [  # (label, file, old, new, test)
 ('night: the shadow pass drops nothing for the reveal', GL, "if (hs2(gl_FragCoord.xy + vec2(31.0, 57.0)) < 0.9 * rv) discard;", "if (hs2(gl_FragCoord.xy + vec2(31.0, 57.0)) < 0.0 * rv) discard;", NT),
 ('night: the shadow pass is not given the reveal', GL, "gl.uniform4f(U.uReveal, rv.x, rv.z, rv.r, rv.w); const M = this.M.far;", "const M = this.M.far;", NT),
 ('night: the shadow pass reads another disc than the colour pass', GL, "revealShare(vWs.xz, uReveal)", "revealShare(vWs.xz, uReveal.zwxy)", NT),
 ('night: the colour pass has its own reveal formula again', GL, "float rv = rvS; if (hsh(", "float rv = uReveal.w * (1.0 - smoothstep(0.55 * uReveal.z, uReveal.z, length(vWp.xz - uReveal.xy))); if (hsh(", NT),
 ('night: the lift is also in play by day (no night factor)', GR, "const k = REVEAL_SHADOW * clamp01(tint.night) * clamp01(w)", "const k = REVEAL_SHADOW * clamp01(w)", NT),
 ('night: the lift replaces the adaptation weight', GR, "sh = Math.max(tint.shadow || 0, k)", "sh = k", NT),
 ('night: the lift acts with the adaptation switched off', GR, "if (!adaptOn || !(w > 0)", "if (!(w > 0)", NT),
 ('night: the lift is not bounded by the reveal strength', GR, "clamp01(w), sh = Math.max", "1, sh = Math.max", NT),
 ('night: the theatre never gives the reveal to the grade', TH, "withRevealShadow(lt.tint, rw,", "withRevealShadow(lt.tint, 0,", NT),
 ('night: the floor dial\'s default is 0.34 again (configuration)', CFG, "nightFloor: 0.38,", "nightFloor: 0.34,", NT),
 ('night: the floor dial\'s default is 0.34 again (the environment\'s fallback)', ENV, "opts.nightFloor ?? 0.38,", "opts.nightFloor ?? 0.34,", NT),
 ('night: the floor dial no longer brightens the night', ENV, "out.exposure = Math.min(1.05, floor + (1 - floor) * out.lum);", "out.exposure = Math.min(1.05, 0.34 + (1 - 0.34) * out.lum);", NT),
 ('harness: a failure of the test itself is retried', RB, "if (!crashed(e) || k === tries - 1) break;", "if (k === tries - 1) break;", RT),
 ('harness: a lost page is not recognised', RB, "Target (page, context or browser has been )?(crashed|closed)", "Target (page, context or browser has been )?(crashedX|closedX)", RT),
 ('harness: the verdict is printed after the assertion', SK, "console.log(`# Q10 VERDICT", "console.log(`# Q10 (not first) VERDICT", RT),
 ('harness: a frame that cannot be measured is skipped', SK, "bad.push(`${d} Jul ${String(h).padStart(2, '0')}:${String(mm).padStart(2, '0')}: could not be measured", "void (`${d} Jul ${String(h).padStart(2, '0')}:${String(mm).padStart(2, '0')}: could not be measured", RT),
 ('harness: the results file is written only at the end', SK, "rows.push(rowOf('open', f)); flush();", "rows.push(rowOf('open', f));", RT),
 ('gap shot: the eye is back in the wood', DIR, "from: { dist: 190, height: 52, yaw: -Math.PI * .5 }", "from: { dist: 120, height: 11, yaw: -Math.PI * .5 }", BTT),
 ('gap shot: it looks away from the slope', DIR, "to: { dist: 130, height: 36, yaw: -Math.PI * .6 } },", "to: { dist: 130, height: 36, yaw: Math.PI * .6 } },", BTT),
 ('bearers: none carries the colours when firing', UA, "if (kd === 'fire' || kd === 'stand' || kd === 'rest') {", "if (kd === 'stand' || kd === 'rest') {", BT),
 ('bearers: none carries the colours at rest', UA, "if (kd === 'fire' || kd === 'stand' || kd === 'rest') {", "if (kd === 'fire' || kd === 'stand') {", BT),
 ('bearers: the march clip is the ordinary one', UA, "A.c = this.iColorMarch; Ad[0] = f * this.cDur[A.c];", "Ad[0] = f * this.cDur[A.c];", BT),
 ('bearers: a mounted guidon gets the colour clips', UA, "typeof o.isBearer === 'function' && !this.cav", "typeof o.isBearer === 'function'", BT),
 ('bearers: every man is a bearer', CA, "((this.inst[(first + k) * 4 + 3] & 1) === 1)", "((this.inst[(first + k) * 4 + 3] & 0) === 0)", BT),
 ('bearers: the crowd does not pass the instances', CR, "stage: this.stage, inst: this.D.inst });", "stage: this.stage });", BT),
 ('flag LOD: the merged mesh does not list its cloth', LB, "if (part.meta && part.meta.cloth) clothRanges.push([v0, out.nv]);", "", LT),
 ('flag LOD: every bearer class draws the national cloth', LB, "`flag:${s.flag.length > 1 ? s.flag.slice(2) : 'us_national'}:intact`", "`flag:us_national:intact`", LT),
 ('flag LOD: the class of a bearer does not name his flag', LB, "(V.flag === 'us_national' ? 'F' : 'F:' + V.flag)", "'F'", LT),
 ('flag LOD: the store does not mark merged cloth', MS, "|| (cr !== null && m.uv && inRanges(cr, i))", "", LT),
 ('flag LOD: the store marks every vertex of a merged mesh', MS, "(cr !== null && m.uv && inRanges(cr, i))", "(cr !== null && m.uv)", LT),
 ('flag size: the national colour is 1.65 by 1.90 again', FL, "us_national: [1.83, 1.83]", "us_national: [1.65, 1.90]", LT),
 ('flag size: the regimental colour is 1.65 by 1.90 again', FL, "us_regimental_gap: [1.83, 1.83]", "us_regimental_gap: [1.65, 1.90]", LT),
 ('flag LOD: the impostor class names the kind (the atlas multiplies)', TI, "const impSpec = s => (s.flag.length > 1 && s.flag[0] === 'F' ? { ...s, flag: 'F' } : s);", "const impSpec = s => s;", LT),
 ('cue: no regiment gets full words', CP, "if (full.length < o.maxFull && c.dist < o.fullDist) full.push", "if (false) full.push", CT),
 ('cue: the plan drops the rest', CP, "const cells = new Map(); for (const c of rest)", "const cells = new Map(); for (const c of rest.slice(0, 0))", CT),
 ('cue: not nearest first', CP, "const list = [...cues].sort((a, b) => a.dist - b.dist || a.i - b.i)", "const list = [...cues].sort((a, b) => b.dist - a.dist || a.i - b.i)", CT),
 ('cue: the cluster centre is not the mean', CP, "x: g.sx / g.n, y: g.sy / g.n", "x: g.sx, y: g.sy", CT),
 ('cue: the tiers of a cluster are not counted', CP, "g.tiers[c.tier] = (g.tiers[c.tier] || 0) + 1; g.members.push(c);", "g.members.push(c);", CT),
 ('cue: the words are written in the loop again', OV, "this.cueQueue.push({ i, x, y, dist: p[2], tier: w.tier, f });", "if (p[2] < 900) { this.label(c, 'firing · ' + w.tier, x + 18, y + 16, S.color, 11.5, 1); } this.cueQueue.push({ i, x, y, dist: p[2], tier: w.tier, f });", CT),
 ('cue: the plan is never flushed', OV, "if (this.show && this.cueQueue.length) this.flushCues(c, tMin);", "", CT),
 ('trees: the twigs are pentagons again', GL, "BRANCH_MESH = [8, 4]", "BRANCH_MESH = [5, 4]", TT),
 ('trees: the leaf is an ellipse again', GL, "abs(yn) < 1.0 && abs(qx) < 0.30 * grow * wl", "(q.x * q.x) / (0.30 * 0.30 * grow * grow) + (q.y * q.y) / (0.47 * 0.47 * grow * grow) < 1.0", TT),
 ('trees: no tip to the leaf', GL, "pow(max(0.0, 1.0 - yn), 0.85) * pow(max(0.0, 1.0 + yn), 0.5) / 1.05", "pow(max(0.0, 1.0 - yn * yn), 0.85)", TT),
 ('trees: the lower layer of leaves is as light as the upper', GL, "* (fl > 0.5 ? 0.78 : 1.0)", "* 1.0", TT),
 ('trees: the leaves are not tilted', GL, "if (lc.x > 0.5) N = normalize(N + vec3(ltilt.x, 0.5 * ltilt.y, ltilt.x * ltilt.y) * 1.0 * nearK);", "", TT),
 ('trees: the bark is round 9\'s', GL, "s2l(vec3(0.38, 0.30, 0.22)), s2l(vec3(0.46, 0.40, 0.33))", "s2l(vec3(0.31, 0.24, 0.17)), s2l(vec3(0.38, 0.33, 0.27))", TT),
 ('trees: no more skylight on the trunk', GL, "c += col * vec3(0.48, 0.45, 0.40)", "c += col * vec3(0.30, 0.28, 0.25)", TT),
 ('feather: no blur', CV, "passes: 3, radius: 1", "passes: 0, radius: 1", FT),
 ('feather: the feather is 4 cells wide at least', CV, "edge0: 0.5, edge1: 0.95", "edge0: 0.5, edge1: 0.55", FT),
 ('feather: the seam of two grounds is not covered (per unit coverage)', CV, "tex[j * nx + i] = 255;", "tex[j * nx + i] = tex[j * nx + i] ? 0 : 255;", FT),
 ('feather: holes are filled (nonzero, not even-odd)', CV, "for (let k = 0; k + 1 < xs.length; k += 2)", "for (let k = 0; k + 1 < xs.length; k += xs.length - 1)", FT),
 ('feather: a building is covered', CV, "classes: Object.freeze(['field', 'wheatfield', 'cleared', 'marsh', 'boulder', 'yard', 'orchard', 'scatter', 'woods'])", "classes: Object.freeze(['field', 'wheatfield', 'cleared', 'marsh', 'boulder', 'yard', 'orchard', 'scatter', 'woods', 'building'])", FT),
 ('feather: the tier overlay is feathered too', GL, "if (uOverlay > 0.5) a = 1.0;", "", FT),
 ('feather: the decals are not blended', GL, "gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);", "", FT),
 ('feather: the layer never builds the raster', VI, "coverage = buildCoverage(model, project, ground);", "coverage = null;", FT),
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
