#!/usr/bin/env python3
"""Mutation check of the Round 13 code and tests: each mutant changes one thing in a source file of a THROW-AWAY COPY of the tree (the gates read the real tree: it is never edited), the named test must then FAIL; the file is restored afterwards.
   COPY=<dir holding docs/battle-theatre and tools/bt/gates>   python3 -I mutate13.py [label-substring]"""
import subprocess, sys, os
COPY = os.environ['COPY'].rstrip('/') + '/'; APP = COPY + 'docs/battle-theatre/app/'
S = lambda p: APP + 'src/' + p
T = lambda n, pat=None: ('node', '--test') + (('--test-name-pattern=' + pat,) if pat else ()) + (APP + 'tests/' + n,)
PLC, OV, LIB, GL = S('history/placement.mjs'), S('overlay.mjs'), COPY + 'tools/bt/gates/q456_lib.mjs', S('ext/vegetation/gl.mjs')
RT, OT, CT, TT, T8 = 'cinema12-reconstruction.test.mjs', 'overlay-marks.test.mjs', 'q456-cache.test.mjs', 'timeline-overlay.test.mjs', 'cinema8-trees.test.mjs'
M = [
 ('echelon: ignored', PLC, "if (!(d > 0)) return target;", "return target;", T(RT, 'echelon')),
 ('echelon: ahead of the label instead of behind', PLC, "offsetLL(target, -Math.sin(a) * d, -Math.cos(a) * d)", "offsetLL(target, Math.sin(a) * d, Math.cos(a) * d)", T(RT, 'echelon')),
 ('echelon: the bound by the label\'s sigma is not checked', PLC, "if (!(e.echelon_back_m > 0) || !(e.echelon_back_m <= cap + 1e-9))", "if (false)", T(RT, 'the loader refuses')),
 ('echelon: no basis required', PLC, "if (!(e.echelon_basis || []).length || !(e.echelon_basis || []).every(", "if (false || !(e.echelon_basis || []).every(", T(RT, 'the loader refuses')),
 ('film plate: does not fade with distance', OV, "return { fill: mixN(FILM_PLATE.fill, FILM_PLATE_FAR.fill, t),", "return { fill: FILM_PLATE.fill,", T(OT, 'film plate')),
 ('film plate: the far plate vanishes', OV, "export const FILM_PLATE_FAR = Object.freeze({ fill: 0.1,", "export const FILM_PLATE_FAR = Object.freeze({ fill: 0,", T(OT, 'film plate')),
 ('gates: the delta is ignored', LIB, "get(id) { const d = this.delta.get(id); return d !== undefined ? d : this.base.get(id); }", "get(id) { return this.base.get(id); }", T(CT)),
 ('gates: a cache block is read for other ids', LIB, "if (o.ids.length === ids.length && o.ids.every((x, i) => x === ids[i])) blk", "if (true) blk", T(CT, 'behaviour cache')),
 ('gates: the cache key ignores the content of files', LIB, "h.update(crypto.createHash('sha256').update(realRead.call(fs, f)).digest());", "", T(CT, 'cache key')),
 ('gates: the delegated scenario is cached', LIB, "get(sc) { if (sc.id === 'delegated') return null;", "get(sc) {", T(CT, 'behaviour cache')),
 ('trees: seen from inside a crown the gaps are as many as from outside', GL, "(inside ? cg > 0.93 : (rim0 > 0.62 || cg > 0.76))", "(inside ? cg > 0.5 : (rim0 > 0.62 || cg > 0.76))", T(T8)),
]
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True, timeout=1500, cwd=COPY)
only = sys.argv[1] if len(sys.argv) > 1 else None; killed = survived = 0; log = []
base = run(list(T(RT)))      # the unmutated copy must pass its tests, else a 'kill' proves nothing
print('copy unmutated: reconstruction test exit', base.returncode, flush=True)
if base.returncode != 0: print(base.stdout[-600:]); sys.exit(2)
for label, f, old, new, test in M:
    if only and only not in label: continue
    s = open(f, encoding='utf8').read()
    if old not in s: log.append(f'MISS    {label}: the text to change is not in {f}'); print(log[-1], flush=True); continue
    try:
        open(f, 'w', encoding='utf8').write(s.replace(old, new, 1)); r = run(list(test)); ok = r.returncode == 0
    finally: open(f, 'w', encoding='utf8').write(s)
    if ok: survived += 1; log.append(f'SURVIVED {label}')
    else: killed += 1; log.append(f'killed   {label}')
    print(log[-1], flush=True)
print(f'{killed} killed, {survived} survived, of {killed + survived} mutants run')
