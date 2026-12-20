import fs from 'node:fs'; import path from 'node:path';
const A = path.resolve('docs/battle-theatre/app/src'); const N = await import(A + '/environment.mjs'); const O = await import(A + '/environment.before.tmp.mjs'); const { minOf } = await import(A + '/clock.mjs');
const root = new URL('file:///home/user/cautious-chainsaw/docs/battle-theatre/');
const eph = JSON.parse(fs.readFileSync(new URL('environment/ephemeris_1863.json', root))), wx = JSON.parse(fs.readFileSync(new URL('environment/weather_timeline.json', root)));
const en = new N.Environment(eph, wx), eo = new O.Environment(eph, wx); const a = {}, b = {};
const ang = (u, v) => Math.acos(Math.min(1, u[0]*v[0]+u[1]*v[1]+u[2]*v[2])) * 180 / Math.PI;
const cats = { 'day/dusk dayW=1': [], 'twilight 0<dayW<1': [], 'night dayW=0, moon ramp (0<kw<1)': [], 'night dayW=0, kw=0 or 1': [] }; let bitSame = 0, bitDiff = 0, expDiff = {};
for (let t = minOf(7,1,0); t <= minOf(7,10,24); t++) { const s = en.sample(t, {}), w = en.weatherAt(t, {}); const ln = en.light(s, { nightFloor: .34 }, w, a), lo = eo.light(s, { nightFloor: .34 }, w, b); const d = ang(ln.sunDir, lo.sunDir);
  const k = ln.dayW === 1 ? 'day/dusk dayW=1' : ln.dayW > 0 ? 'twilight 0<dayW<1' : (ln.keyMoon > 0 && ln.keyMoon < 1 ? 'night dayW=0, moon ramp (0<kw<1)' : 'night dayW=0, kw=0 or 1'); cats[k].push(d);
  if (ln.sunDir.every((v, i) => v === lo.sunDir[i])) bitSame++; else bitDiff++; }
for (const [k, v] of Object.entries(cats)) { v.sort((x, y) => x - y); console.log(k.padEnd(38), 'minutes', String(v.length).padStart(6), 'differs>0.001deg', String(v.filter(x => x > 0.001).length).padStart(5), 'max', (v[v.length-1]||0).toFixed(2), 'p90', (v[Math.floor(v.length*.9)]||0).toFixed(2)); }
console.log('bit-identical sunDir', bitSame, 'differs', bitDiff);
