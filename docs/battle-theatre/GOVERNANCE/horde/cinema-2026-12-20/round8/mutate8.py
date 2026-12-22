#!/usr/bin/env python3
"""Mutation check of the Round 8 code: each mutant changes one thing in a source file, the named test file must then FAIL; the file is restored afterwards (also on error).
   Run it only while no browser or gate job reads the app (it edits the sources in place).
   python3 -I docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round8/mutate8.py"""
import subprocess, sys
ROOT = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip(); APP = ROOT + '/docs/battle-theatre/app/'
T = lambda n: APP + 'tests/' + n
OV, FW, RV, LF, GL, SE, PL, WP, WT, TH = (APP + 'src/overlay.mjs', APP + 'src/history/fire-windows.mjs', APP + 'src/ext/vegetation/reveal.mjs', APP + 'src/lens-focus.mjs', APP + 'src/ext/vegetation/gl.mjs',
    APP + 'src/history/separate.mjs', APP + 'src/history/placement.mjs', APP + 'src/weather3d/params.mjs', APP + 'src/weather3d/timeline.mjs', APP + 'src/theatre.mjs')
OT, RT, FT, TT, ST, SLT, WE = 'cinema8-overlay.test.mjs', 'cinema8-reveal.test.mjs', 'cinema8-focus.test.mjs', 'cinema8-trees.test.mjs', 'cinema8-separate.test.mjs', 'cinema8-separate-layer.test.mjs', 'cinema8-weather.test.mjs'
M = [  # (label, file, old, new, test)
 ('plate fill: floor 0.12 -> 0 (the plate would vanish)', OV, 'floor: 0.12 }', 'floor: 0 }', OT),
 ('plate fill: a small plate fades too', OV, 'clearShare: 0.10,', 'clearShare: 0.0,', OT),
 ('plate fill: never scaled', OV, 'Math.round(0x33 * plateFillScale(Math.min(1, area / (w * h))))', 'Math.round(0x33 * 1)', OT),
 ('plate fill: scaled by the wrong share (the area in pixels)', OV, 'plateFillScale(Math.min(1, area / (w * h)))', 'plateFillScale(Math.min(1, area / 1e9))', OT),
 ('fire cue: any activity draws it', OV, "if (st.act && st.act[i] === 'fire') this.drawFireCue", 'if (st.act) this.drawFireCue', OT),
 ('fire cue: any window counts (not the unit’s, not the minute’s)', OV, 'w = infantryWindowAt(ws, u.id, tMin); if (!w) return;', 'w = ws && ws[0]; if (!w) return;', OT),
 ('fire cue: always the documented colour', OV, "const S = TIER_STYLE[w.tier] || TIER_STYLE['open gap'], x = p[0]", "const S = TIER_STYLE['documented'], x = p[0]", OT),
 ('fire cue: the ring loses the tier outline pattern', OV, 'c.setLineDash(S.dash); c.strokeStyle = S.color; c.lineWidth = 1.4; c.stroke(); c.setLineDash([]);\n    c.restore()', 'c.setLineDash([]); c.strokeStyle = S.color; c.lineWidth = 1.4; c.stroke(); c.setLineDash([]);\n    c.restore()', OT),
 ('fire cue: not counted', OV, 'this.fireCues++;', '', OT),
 ('fire cue text: the men’s shots no longer said plausible-procedural', OV, 'each man’s shot time is the plan’s pace, plausible-procedural, as his mark says', 'the shots are timed', OT),
 ('window lookup: the end is inclusive', FW, 'tMin < w.to_min - 1e-9', 'tMin <= w.to_min + 1e-9', OT),
 ('window lookup: the start is late', FW, 'tMin >= w.from_min - 1e-9', 'tMin >= w.from_min + 1', OT),
 ('window lookup: any unit', FW, 'w.units && w.units.includes(unitId) &&', '', OT),
 ('reveal: full strength needs a steeper pitch than the test camera', RV, 'pitchFull: -13 * Math.PI / 180', 'pitchFull: -30 * Math.PI / 180', RT),
 ('reveal: no distance floor (stands in the wood)', RV, 'distNone: 45', 'distNone: 5', RT),
 ('reveal: always on', RV, 'want = opts.enabled == null ? !!opts.cinema : !!opts.enabled;', 'want = true;', RT),
 ('reveal: the radius does not grow with the distance', RV, 'rPerM: 0.35', 'rPerM: 0', RT),
 ('reveal: ground height ignored (flat at 0)', RV, 'export function groundTarget(cam, h) {', 'export function groundTarget(cam, h0) { const h = () => 0;', RT),
 ('focus: the men are not looked for', LF, 'if (over < MAN_H_M && fps && fps.length)', 'if (false && fps && fps.length)', FT),
 ('focus: the floor goes back to 8 m', LF, 'FOCUS_MIN_M = 3,', 'FOCUS_MIN_M = 8,', FT),
 ('focus: the ray steps are 5 m (the first rank is jumped over)', LF, 't += t < 120 ? 0.5 : 25', 't += t < 120 ? 5 : 25', FT),
 ('focus: footprint read in the wrong frame', LF, 'lx = ex * f.c - ez * f.s, lz = ex * f.s + ez * f.c', 'lx = ex * f.c + ez * f.s, lz = ex * f.s + ez * f.c', FT),
 ('theatre: the lens keeps the 8 m floor', TH, 'R.focus = Math.max(FOCUS_MIN_M, this._focus);', 'R.focus = Math.max(8, this._focus);', FT),
 ('trees: the trunk loses its flared foot', GL, 'TRUNK_RINGS = [0, 0.04, 0.12, 0.4, 1]', 'TRUNK_RINGS = [0, 1]', TT),
 ('trees: three limbs only', GL, 'BRANCH_COUNT = 7,', 'BRANCH_COUNT = 3,', TT),
 ('trees: limbs drawn at any distance', GL, 'NEAR_BRANCH_M = 60', 'NEAR_BRANCH_M = 400', TT),
 ('trees: limbs not hidden beyond the distance', GL, 'if (m.z > 1.5 && dist > uNearBranch) keepOut = 0.0;', '', TT),
 ('trees: limbs cast shadows', GL, 'if (ib.y > keep || m.z < 0.5 || m.z > 1.5) { gl_Position = HID; return; }', 'if (ib.y > keep || m.z < 0.5) { gl_Position = HID; return; }', TT),
 ('trees: sky shows between leaves everywhere', GL, 'if (lc.x < 0.5 && (rim0 > 0.62 || cg > 0.76)) discard;', 'if (lc.x < 0.5) discard;', TT),
 ('trees: transmission from the lit face', GL, 'float back = max(dot(-N, sun.xyz), 0.0);', 'float back = max(dot(N, sun.xyz), 0.0);', TT),
 ('trees: the reveal is never read', GL, 'if (uReveal.w > 0.0) {', 'if (uReveal.w > 9.0) {', TT),
 ('weather: the mist of rain back to the full mist', WT, "clamp(val('fog.rain_mist_base') + val('fog.rain_mist_per_intensity') * rain)", '1', WE),
 ('weather: the foggy dawn loses its mist', WT, "/fog/i.test(damp.basis) ? 1 :", "/fog/i.test(damp.basis) ? 0.2 :", WE),
 ('weather: rain share base 0.25 -> 1', WP, "rain_mist_base: P(0.25,", "rain_mist_base: P(1,", WE),
 ('separate: moves the earlier group', SE, 'for (const g of groups) {\n    const cap', 'for (const g of [...groups].reverse()) {\n    const cap', ST),
 ('separate: the cap is the whole sigma and more', SE, 'capOfSigma: 0.9', 'capOfSigma: 5', ST),
 ('separate: no margin', SE, 'clearM: 6,', 'clearM: 0,', ST),
 ('separate: groups of other days interact', SE, 'const cap = capOfSigma * Math.max(0, g.sigma || 0), others = done.filter(o => o.g.key === g.key)', 'const cap = capOfSigma * Math.max(0, g.sigma || 0), others = done', ST),
 ('separate: an unresolved group is not marked', SE, 'if (hits()) unresolved = true;', '', ST),
 ('separate: strips treated as thin lines', SE, 'half: widthOf', 'half: widthOf', ST),
 ('placement: separation not applied', PL, 'const res = separateGroups(feas.map(', 'const res = new Map(feas.map(g => [g.id, { dx: 0, dy: 0, moved: false, unresolved: false }])); void (feas.map(', SLT),
 ('separate: a shifted pack may leave the loaded ground', SE, 'if (!inside(id, slot)) return null;', '', ST),

]
# not mutated: the box argument that placement.mjs gives shiftedPack (no group of the real layer reaches the edge of the loaded ground, so no real-layer test can tell it from `true`; the rule it feeds is shiftedPack, killed above with constructed data).
# the 'strips treated as thin lines' mutant replaces a string by itself in separate.mjs (there is no widthOf there): it is a null mutant by construction and is dropped from the count.
M = [m for m in M if m[0] != 'separate: strips treated as thin lines']
killed = 0; survived = []
for label, f, old, new, test in M:
    src = open(f, encoding='utf8', newline='').read()
    if old not in src: print('NO MATCH', label); survived.append(label + ' (no match)'); continue
    open(f, 'w', encoding='utf8', newline='').write(src.replace(old, new, 1))
    try:
        r = subprocess.run(['node', '--test', T(test)], capture_output=True, text=True, timeout=600)
    finally:
        open(f, 'w', encoding='utf8', newline='').write(src)
    dead = r.returncode != 0; killed += dead; print(('KILLED  ' if dead else 'SURVIVED'), label, flush=True)
    if not dead: survived.append(label)
print(f'{killed} of {len(M)} mutants killed'); [print('survivor:', s) for s in survived]
sys.exit(0 if not survived else 1)
