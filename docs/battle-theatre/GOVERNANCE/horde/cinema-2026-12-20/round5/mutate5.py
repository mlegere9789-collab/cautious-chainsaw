# mutation check of the round-5 code (continuous key light, moonrise-coupled lift, slerp blend, shadow lift): each mutant is applied to one source file, night.test.mjs + grade.test.mjs are run, the file is restored. KILLED = a test fails.
import subprocess, shutil, sys, os
E='docs/battle-theatre/app/src/environment.mjs'; G='docs/battle-theatre/app/src/grade.mjs'
M=[
 (E,'key ramp too short (keyTo 12 -> 1.5)','keyTo: 12,','keyTo: 1.5,'),
 (E,'key ramp starts above the horizon (keyFrom -0.833 -> 3)','keyFrom: -0.833,','keyFrom: 3,'),
 (E,'key blended by the moon-up FLAG, not the altitude','blendDir(fd, md, kw)','blendDir(fd, md, s.moonUp ? 1 : 0)'),
 (E,'lift key-shift follows the flag','const keyShift = NIGHT_ADAPT.fixedKey * (1 - kw);','const keyShift = NIGHT_ADAPT.fixedKey * (1 - (s.moonUp ? 1 : 0));'),
 (E,'lift key-shift removed','const keyShift = NIGHT_ADAPT.fixedKey * (1 - kw);','const keyShift = 0;'),
 (E,'key-shift never relaxes (moonless reduction always on)','const keyShift = NIGHT_ADAPT.fixedKey * (1 - kw);','const keyShift = NIGHT_ADAPT.fixedKey;'),
 (E,'sun/night blend by arc (twilight frames change)','const nd = blendDir(fd, md, kw), v = [0, 1, 2].map(i => sd[i] * dayW + nd[i] * (1 - dayW)),','const nd = blendDir(fd, md, kw), v = blendDir(nd, sd, dayW),'),
 (E,'moon/fixed blend by chord','const nd = blendDir(fd, md, kw),','const nd = [0, 1, 2].map(i => fd[i] * (1 - kw) + md[i] * kw),'),
 (E,'blendDir weights swapped','const ka = Math.sin((1 - w) * th) / sn, kb = Math.sin(w * th) / sn;','const kb = Math.sin((1 - w) * th) / sn, ka = Math.sin(w * th) / sn;'),
 (E,'blendDir not exact at 0','if (!(w > 0)) return [a[0], a[1], a[2]];','if (!(w > 1e-3)) return [a[0], a[1], a[2]];'),
 (E,'blendDir not exact at 1','if (!(w < 1)) return [b[0], b[1], b[2]];','if (!(w < 0.999)) return [b[0], b[1], b[2]];'),
 (E,'key weight linear (kinks at both ends)','export const moonKeyWeight = alt => smooth(NIGHT_ADAPT.keyFrom, NIGHT_ADAPT.keyTo, alt);','export const moonKeyWeight = alt => Math.min(1, Math.max(0, (alt - NIGHT_ADAPT.keyFrom) / (NIGHT_ADAPT.keyTo - NIGHT_ADAPT.keyFrom)));'),
 (E,'moon key altitude clamp dropped (moon below 22 degrees used as is)','mAlt = Math.max(s.moonAlt, 22) * R','mAlt = Math.max(s.moonAlt, 1) * R'),
 (E,'fixed key changed (55 -> 40 degrees)','fAlt = 55 * R','fAlt = 40 * R'),
 (E,'shadow weight missing','shadow: Math.min(1, Math.max(0, (Math.max(out.adapt, out.exposure / out.exposureBase) - 1) / (NIGHT_ADAPT.gainMax - 1)))','shadow: 0'),
 (E,'shadow weight unbounded','shadow: Math.min(1, Math.max(0, (Math.max(out.adapt, out.exposure / out.exposureBase) - 1) / (NIGHT_ADAPT.gainMax - 1)))','shadow: Math.max(0, (Math.max(out.adapt, out.exposure / out.exposureBase) - 1) / (NIGHT_ADAPT.gainMax - 1)) * 3'),
 (E,'shadow weight on at all times (floor 0.2)','shadow: Math.min(1, Math.max(0, (Math.max(out.adapt, out.exposure / out.exposureBase) - 1) / (NIGHT_ADAPT.gainMax - 1)))','shadow: 0.2 + 0.8 * Math.min(1, Math.max(0, (Math.max(out.adapt, out.exposure / out.exposureBase) - 1) / (NIGHT_ADAPT.gainMax - 1)))'),
 (E,'key blend keyed to the adaptation switch off too (adapt off freezes keyMoon)','const kw = moonKeyWeight(s.moonAlt); out.keyMoon = kw;','const kw = (opts.nightAdapt ?? this.nightAdapt) === false ? (s.moonUp ? 1 : 0) : moonKeyWeight(s.moonAlt); out.keyMoon = kw;'),
 (E,'dawn floor too low (0.54 -> 0.45)','dawnFloor: 0.54,','dawnFloor: 0.45,'),
 (E,'dawn floor too high (0.54 -> 0.70)','dawnFloor: 0.54,','dawnFloor: 0.70,'),
 (E,'dawn floor also in the evening','const dawnWeight = s => s.sunAz < 180 ?','const dawnWeight = s => true ?'),
 (E,'dawn window runs into daylight','(1 - smooth(-8, -5, s.sunAlt))','(1 - smooth(-8, 5, s.sunAlt))'),
 (E,'dawn floor a hard max (kink)','return w * (d + Math.sqrt(d * d + e * e)) / 2; };','return w * Math.max(0, d); };'),
 (E,'dawn switch ignored','if (opts.dawnLift !== false) out.exposure += dawnAdd(out.exposure, s);','out.exposure += dawnAdd(out.exposure, s);'),
 (E,'shadow weight ignores the dawn floor','Math.max(out.adapt, out.exposure / out.exposureBase)','out.adapt'),
 (E,'dawn window starts too late (-17 -> -11)','smooth(-17, -14, s.sunAlt)','smooth(-11, -9, s.sunAlt)'),
 (G,'shadow lift 12 -> 30 (a wash)','SHADOW_LIFT = 12,','SHADOW_LIFT = 30,'),
 (G,'shadow lift off','SHADOW_LIFT = 12,','SHADOW_LIFT = 0,'),
 (G,'shadow lift in the wrong hue (warm)','SKY_AMBIENT = [0.16, 0.22, 0.34]','SKY_AMBIENT = [0.34, 0.22, 0.16]'),
 (G,'shadow lift grey (no hue)','SKY_AMBIENT = [0.16, 0.22, 0.34]','SKY_AMBIENT = [0.3, 0.3, 0.3]'),
 (G,'shadow weight not clamped','const sh = clamp01(tint.shadow || 0);','const sh = (tint.shadow || 0);'),
 (G,'shadow lift adds a constant even at weight 0','lift[i] += Math.round(10 * sh * SHADOW_LIFT * SKY_AMBIENT[i] / SKY_AMBIENT[2]) / 10;','lift[i] += 0.5 + Math.round(10 * sh * SHADOW_LIFT * SKY_AMBIENT[i] / SKY_AMBIENT[2]) / 10;'),
 (G,'shadow lift also changes the multiply','mix([64, 86, 150], tint.night);','mix([64, 86, 150], tint.night); if (tint.shadow > 0) m[2] *= 0.98;'),
 (G,'shadow lift negative (darkens)','lift[i] += Math.round(10 * sh * SHADOW_LIFT','lift[i] -= Math.round(10 * sh * SHADOW_LIFT'),
]
res=[]; bak={}
try:
  for f in (E,G): bak[f]=open(f,newline='').read()
  for f,name,a,b in M:
    orig=bak[f]
    if a not in orig: res.append((name,'PATTERN NOT FOUND')); continue
    open(f,'w',newline='').write(orig.replace(a,b,1))
    r=subprocess.run(['node','--test','docs/battle-theatre/app/tests/night.test.mjs','docs/battle-theatre/app/tests/grade.test.mjs'],capture_output=True,text=True)
    out=r.stdout+r.stderr; fails=[l for l in out.splitlines() if l.startswith('not ok')]
    res.append((name,'KILLED' if r.returncode!=0 else 'SURVIVED', len(fails)))
    open(f,'w',newline='').write(orig)
finally:
  for f,t in bak.items(): open(f,'w',newline='').write(t)
for r in res: print(*r, sep=' | ')
print('killed', sum(1 for r in res if r[1]=='KILLED'), 'of', len(res))
