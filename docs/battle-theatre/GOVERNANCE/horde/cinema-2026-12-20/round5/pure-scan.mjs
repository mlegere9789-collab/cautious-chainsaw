// pure-function scan of the light state per minute (no renderer): max step of key direction (deg), exposure, tint, adapt
import fs from 'node:fs'; import path from 'node:path';
const A = path.resolve('docs/battle-theatre/app/src');
const { Environment } = await import(A + '/environment.mjs'); const { minOf } = await import(A + '/clock.mjs');
const root = new URL('file:///home/user/cautious-chainsaw/docs/battle-theatre/');
const env = new Environment(JSON.parse(fs.readFileSync(new URL('environment/ephemeris_1863.json', root))), JSON.parse(fs.readFileSync(new URL('environment/weather_timeline.json', root))));
const from = minOf(7, +(process.argv[2]||1), 0), to = minOf(7, +(process.argv[3]||10), 24), o = {}; let prev = null; const rows = [];
for (let t = from; t <= to; t++) { const s = env.sample(t, {}), w = env.weatherAt(t, {}); const l = env.light(s, { nightFloor: 0.34 }, w, o);
  const r = { t, sunAlt: s.sunAlt, moonAlt: s.moonAlt, moonUp: s.moonUp, src: s.src, ex: l.exposure, adapt: l.adapt, dir: l.sunDir.slice(), night: l.tint.night, warm: l.tint.warm, shadow: l.tint.shadow ?? 0, dayW: l.dayW };
  if (prev) { const dot = Math.min(1, r.dir[0]*prev.dir[0]+r.dir[1]*prev.dir[1]+r.dir[2]*prev.dir[2]); r.dAng = Math.acos(dot)*180/Math.PI; r.dEx = Math.abs(r.ex-prev.ex); r.dAd = Math.abs(r.adapt-prev.adapt); r.dNight = Math.abs(r.night-prev.night); r.dMoonUp = r.moonUp !== prev.moonUp; r.dSrc = r.src !== prev.src; } rows.push(r); prev = r; }
const top = (k, n=6) => rows.filter(r=>r[k]!=null).sort((a,b)=>b[k]-a[k]).slice(0,n).map(r=>`${fmt(r.t)} ${k}=${r[k].toFixed(4)} sun ${r.sunAlt.toFixed(1)} moon ${r.moonAlt.toFixed(1)} ${r.moonUp?'up':'dn'} ${r.src}`);
const fmt = t => { const d = Math.floor(t/1440), m = t-d*1440; return `${d-29} Jul ${String(Math.floor(m/60)).padStart(2,'0')}:${String(Math.floor(m%60)).padStart(2,'0')}`; };
for (const k of ['dAng','dEx','dAd','dNight']) console.log(k+'\n  '+top(k).join('\n  '));
console.log('moonUp flips', rows.filter(r=>r.dMoonUp).map(r=>fmt(r.t)).join(', ')); console.log('src flips', rows.filter(r=>r.dSrc).map(r=>fmt(r.t)).join(', '));
if (process.argv[4]) fs.writeFileSync(process.argv[4], JSON.stringify(rows.map(r=>({t:r.t,ex:+r.ex.toFixed(4),adapt:+r.adapt.toFixed(4),sunAlt:+r.sunAlt.toFixed(2),moonAlt:+r.moonAlt.toFixed(2),dir:r.dir.map(v=>+v.toFixed(4)),dayW:r.dayW}))));
