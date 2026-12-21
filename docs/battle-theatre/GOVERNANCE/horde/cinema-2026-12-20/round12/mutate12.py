#!/usr/bin/env python3
"""Mutation check of the Round 11 and Round 12 code: each mutant changes one thing in a source file, the named test must then FAIL; the file is restored afterwards (also on error).
   Run it on a throw-away copy of the app folder (MUT_APP=<copy>/app/) or while no browser or gate job reads the app (it edits the sources in place).
   python3 -I docs/battle-theatre/GOVERNANCE/horde/cinema-2026-12-20/round12/mutate12.py [label-substring]"""
import subprocess, sys
import os
ROOT = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip(); APP = os.environ.get('MUT_APP') or ROOT + '/docs/battle-theatre/app/'      # MUT_APP: a throw-away copy of the app folder (the sources are edited in place: never the live tree while a browser or a gate reads it)
S = lambda p: APP + 'src/' + p
T = lambda n, pat=None: ('node', '--test') + (('--test-name-pattern=' + pat,) if pat else ()) + (APP + 'tests/' + n,)
PLC, REL, GAZ, DIR, OV, CC, UA, AP, GL = S('history/placement.mjs'), S('history/real.mjs'), S('history/gazetteer.mjs'), S('director.mjs'), S('overlay.mjs'), S('anim3d/clips-cavalry.mjs'), S('anim3d/unit-anim.mjs'), S('ext/vegetation/apron.mjs'), S('ext/vegetation/gl.mjs')
RT, GT, OT, DT, APT, A11 = 'cinema12-reconstruction.test.mjs', 'cinema12-guidon.test.mjs', 'overlay-marks.test.mjs', 'director.test.mjs', 'cinema12-apron.test.mjs', 'cinema11-apron.test.mjs'
M = [  # (label, file, old, new, test)
 ('recon: the tier check is gone', PLC, "if (!['inferred', 'plausible-procedural'].includes(e.tier)) bad.push(`${me}: tier ${e.tier}`);\n      for (const u of e.units", "for (const u of e.units", T(RT, 'the loader refuses')),
 ('recon: a time outside its window is accepted', PLC, "if (!e.window || isoToMin(e.window.from) == null || isoToMin(e.window.to) == null || !(isoToMin(e.window.from) <= tm && tm <= isoToMin(e.window.to)))", "if (false)", T(RT, 'the loader refuses')),
 ('recon: a place may shadow a gazetteer place', GAZ, "if (this.byName.has(k) || this.ambiguous.has(k)) throw new Error(`the place name \"${p.name}\" is already in the gazetteer`);", "", T(RT, 'can never shadow')),
 ('recon: the sigma of a place is not the claim\'s', PLC, "if (p.lng !== c.lng || p.lat !== c.lat || p.sigma_m !== c.sigma_m)", "if (false)", T(RT, 'the loader refuses')),
 ('recon: the step-off marches at a quarter more than common time', REL, "speed = SPEED.march; depart = earliestDepart; act = 'march'; arrive = depart + D / speed / 60; out.push({ it, route, D, depart, speed, act, split: null, late: 0", "speed = SPEED.march * 1.25; depart = earliestDepart; act = 'march'; arrive = depart + D / speed / 60; out.push({ it, route, D, depart, speed, act, split: null, late: 0", T(RT, 'the step-off')),
 ('recon: the step-off clock of the register is ignored', REL, "speed = SPEED.march; depart = earliestDepart; act = 'march'; arrive", "speed = SPEED.march; depart = Math.max(earliestDepart, stop.t_doc - D / speed / 60); act = 'march'; arrive", T(RT, 'the step-off')),
 ('recon: the regiments are not abreast', PLC, "perRow = abreast ? n :", "perRow = false ? n :", T(RT, 'each brigade stands')),
 ('recon: the division march clause is played in place', REL, "if (stepOffUnit && a.activity === 'march' && a.t_to) {", "if (false) {", T(RT, 'the step-off')),
 ('recon: the first line does not face the line it advances to', PLC, "hd = fto ? bearingDegLL(place.center, fto.center) : hd0,", "hd = hd0,", T(RT, 'can never shadow')),
 ('recon: the conflict is not a scenario dimension', REL, "if (reconOn) for (const e of raw.reconstructions.positions) if (e.conflict) linked.add(e.conflict);", "", T(RT, 'the card says')),
 ('guidon: the staff points down', CC, "dir: [0.02, 0.98, 0.20] }", "dir: [0.02, -0.98, 0.20] }", T(GT)),
 ('guidon: a mounted bearer plays the ordinary rider clip', UA, "A.c = this.iRiderColor[gait]; A.d[0] = f * T;", "A.c = this.iRider[gait]; A.d[0] = f * T;", T(GT)),
 ('guidon: the halted bearer plays the sabre carry', UA, "A.c = this.iRiderColorStand; A.d[0] = t + this.vphase[k] * 3;", "A.c = this.iRiderCarry; A.d[0] = t + this.vphase[k] * 3;", T(GT)),
 ('marks: the film mark does not fade', OV, "return { alpha: mixN(N.alpha, Fa.alpha, t), r: mixN(N.r, Fa.r, t),", "return { alpha: N.alpha, r: N.r,", T(OT)),
 ('marks: the far mark vanishes', OV, "export const FILM_MARK_FAR = Object.freeze({ alpha: 0.5, r: 1.4,", "export const FILM_MARK_FAR = Object.freeze({ alpha: 0.05, r: 0.2,", T(OT)),
 ('marks: the film plate is as heavy as the normal one', OV, "export const FILM_PLATE = Object.freeze({ fill: 0.3,", "export const FILM_PLATE = Object.freeze({ fill: 1.0,", T(OT)),
 ('director: a mass shot frames a window of the line', DIR, "export function framingK(shot, spread, elong) { if (shot && shot.mass)", "export function framingK(shot, spread, elong) { if (false)", T(DT)),
 ('director: the long lens is ignored', DIR, "out.fov = shot.lens ? shot.lens.from + (shot.lens.to - shot.lens.from) * e : 62 - 8 * e;", "out.fov = 62 - 8 * e;", T(DT)),
 ('director: the depth of field does not grow with the lens', DIR, "Math.min(1.8, Math.max(1, Math.tan(31 * Math.PI / 180) / Math.tan(fov * Math.PI / 360)))", "1", T(DT)),
 ('apron: the parcels are 30 by 19 m', GL, "wq / vec2(300.0, 190.0), pi = floor(pq)", "wq / vec2(30.0, 19.0), pi = floor(pq)", T(APT)),
 ('apron: no hedge thread', GL, "hedge = 1.0 - 0.30 * (1.0 - smoothstep(0.0, merged ? 0.0175 : 0.035, bd))", "hedge = 1.0 - 0.0 * (1.0 - smoothstep(0.0, merged ? 0.0175 : 0.035, bd))", T(APT)),
 ('apron: the notice drops its statement that nothing is a place of 1863', AP, "and no parcel, hedge or wood is a place of 1863.", ".", T(APT)),
 ('apron (round 11): the relief amplitude is doubled', AP, "reliefAmp: 22", "reliefAmp: 44", T(A11)),
]
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True, timeout=1500)
only = sys.argv[1] if len(sys.argv) > 1 else None; killed = survived = 0; log = []
for label, f, old, new, test in M:
    if only and only not in label: continue
    s = open(f, encoding='utf8').read()
    if old not in s: log.append(f'MISS    {label}: the text to change is not in {f}'); continue
    try:
        open(f, 'w', encoding='utf8').write(s.replace(old, new, 1)); r = run(list(test)); ok = r.returncode == 0
    finally: open(f, 'w', encoding='utf8').write(s)
    if ok: survived += 1; log.append(f'SURVIVED {label}')
    else: killed += 1; log.append(f'killed   {label}')
    print(log[-1], flush=True)
print(f'{killed} killed, {survived} survived, of {killed + survived} mutants run'); print('\n'.join(l for l in log if l.startswith('MISS')))
