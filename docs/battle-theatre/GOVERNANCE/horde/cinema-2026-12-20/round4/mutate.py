# mutation check of the low-light adaptation code: each mutant is applied to src/environment.mjs, night.test.mjs + grade.test.mjs are run, the file is restored. A mutant is KILLED when a test fails.
import subprocess, shutil, sys
F='docs/battle-theatre/app/src/environment.mjs'; orig=open(F,newline='').read(); bak=F+'.mutbak'; shutil.copy(F,bak)
M=[
 ('knee 0.03 -> 0.12 (bright night touched)', 'knee: 0.03,', 'knee: 0.12,'),
 ('knee 0.03 -> 0.004 (the dark minutes no longer lifted enough)', 'knee: 0.03,', 'knee: 0.004,'),
 ('exponent 0.33 -> 0.9 (over-compensation)', 'exponent: 0.33,', 'exponent: 0.9,'),
 ('exponent 0.33 -> 0.05 (no real lift)', 'exponent: 0.33,', 'exponent: 0.05,'),
 ('cap removed (min dropped)', 'return Math.min(gainMax, Math.exp(exponent * sx));', 'return Math.exp(exponent * sx);'),
 ('gainMax 2.2 -> 4 (documented cap loosened)', 'gainMax: 2.2,', 'gainMax: 4,'),
 ('ceiling 0.85 -> 1.05 (lift reaches day exposure)', 'ceiling: 0.78', 'ceiling: 1.05'),
 ('soft ceiling replaced by a clip (the dial flattens)', 'return x <= bend ? x : bend + (ceiling - bend) * Math.tanh((x - bend) / (ceiling - bend));', 'return Math.min(x, ceiling);'),
 ('gain from the cloudy lux (cloud steps pump)', 'nightAdaptGain(nightLux(s, 0), keyShift)', 'nightAdaptGain(out.nightLux, keyShift)'),
 ('moonless nights lifted like low-moon nights (key shift removed)', 'nightAdaptGain(nightLux(s, 0), keyShift)', 'nightAdaptGain(nightLux(s, 0), 0)'),
 ('no moonrise ramp (key shift stays on always)', '1 - smooth(NIGHT_ADAPT.moonEdge, NIGHT_ADAPT.moonEdge + NIGHT_ADAPT.moonRamp, s.moonAlt)', '1'),
 ('moonrise ramp removed (key shift switches off at once)', '1 - smooth(NIGHT_ADAPT.moonEdge, NIGHT_ADAPT.moonEdge + NIGHT_ADAPT.moonRamp, s.moonAlt)', '(s.moonUp ? 0 : 1)'),
 ('Settings/opts switch ignored (always on)', "if ((opts.nightAdapt ?? this.nightAdapt) !== false) {", "if (true) {"),
 ('Environment-wide switch ignored', "(opts.nightAdapt ?? this.nightAdapt) !== false", "opts.nightAdapt !== false"),
 ('twilight cut back to the one-step cut-off at -18', 'if (sunAltDeg <= -20) return 0;', 'if (sunAltDeg <= -18) return 0;'),
 ('twilight fade removed (cut at -20 instead of fade)', '(1 - smooth(18, 20, -sunAltDeg))', '1'),
 ('quadratic join removed (kink at the knee)', 'const sx = x < soft ? x * x / (2 * soft) : x - soft / 2;', 'const sx = x;'),
 ('lift also applied to the scene luminance (lum changed)', 'out.exposureBase = out.exposure; out.adapt = 1;', 'out.exposureBase = out.exposure; out.adapt = 1; out.lum *= 1.1;'),
 ('exposure may fall below the earlier one', 'out.exposure = Math.max(out.exposure, softCeiling(out.exposure * out.adapt));', 'out.exposure = softCeiling(out.exposure * out.adapt) * 0.9;'),
 ('adaptation weight by day dropped and gain applied to day (knee huge)', 'knee: 0.03,', 'knee: 1e9,'),
 ('tier changed to documented', "tier: 'plausible-procedural', label: 'Low-light", "tier: 'documented', label: 'Low-light"),
 ('basis note loses the plan citation', 'PDF p. 114 B.10.5 criterion 3 (readability floor): "an artistic exposure choice, applied on top of a physically motivated light setup, and is stated openly"; owner', 'owner'),
]
res=[]
try:
  for name,a,b in M:
    if a not in orig: res.append((name,'PATTERN NOT FOUND')); continue
    open(F,'w',newline='').write(orig.replace(a,b,1))
    r=subprocess.run(['node','--test','docs/battle-theatre/app/tests/night.test.mjs','docs/battle-theatre/app/tests/grade.test.mjs'],capture_output=True,text=True)
    out=r.stdout+r.stderr; fails=[l for l in out.splitlines() if l.startswith('not ok')]
    res.append((name,'KILLED' if r.returncode!=0 else 'SURVIVED', len(fails)))
finally:
  open(F,'w',newline='').write(orig); import os; os.remove(bak)
for r in res: print(*r, sep=' | ')
