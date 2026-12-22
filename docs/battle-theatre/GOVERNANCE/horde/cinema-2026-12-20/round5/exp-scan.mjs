import fs from 'node:fs'; import path from 'node:path';
const A = path.resolve('docs/battle-theatre/app/src'); const { Environment } = await import(A + '/environment.mjs'); const { minOf } = await import(A + '/clock.mjs');
const root = new URL('file:///home/user/cautious-chainsaw/docs/battle-theatre/');
const env = new Environment(JSON.parse(fs.readFileSync(new URL('environment/ephemeris_1863.json', root))), JSON.parse(fs.readFileSync(new URL('environment/weather_timeline.json', root))));
const f = t => { const d = Math.floor(t/1440), m = t-d*1440; return `${d-29} Jul ${String(Math.floor(m/60)).padStart(2,'0')}:${String(Math.floor(m%60)).padStart(2,'0')}`; };
const rows = []; let p = null; const a = {}, b = {};
for (let t = minOf(7,1,0); t <= minOf(7,10,24); t++) { const s = env.sample(t,{}), w = env.weatherAt(t,{}); const on = env.light(s,{nightFloor:.34},w,a), ea = on.exposure, eb = env.light(s,{nightFloor:.34,nightAdapt:false},w,b).exposure;
  const r = { t, ea, eb, night: s.sunAlt < -0.833, sun: s.sunAlt, moon: s.moonAlt, cloud: w.cloud }; if (p) { r.dA = Math.abs(ea-p.ea); r.dB = Math.abs(eb-p.eb); r.rA = r.dA/ea; } rows.push(r); p = r; }
const top = (k, n, filt=()=>true) => rows.filter(r=>r[k]!=null&&filt(r)).sort((x,y)=>y[k]-x[k]).slice(0,n).map(r=>`${f(r.t)} ${k}=${r[k].toFixed(4)} ex ${r.ea.toFixed(3)} (off ${r.eb.toFixed(3)}) sun ${r.sun.toFixed(1)} moon ${r.moon.toFixed(1)} cloud ${r.cloud}`);
console.log('adapt on, all minutes:\n  '+top('dA',8).join('\n  ')); console.log('adapt OFF (earlier formula), all minutes:\n  '+top('dB',6).join('\n  '));
console.log('relative step on (per minute), top:\n  '+top('rA',5).join('\n  '));
// distribution
const d = rows.filter(r=>r.dA!=null).map(r=>r.dA).sort((x,y)=>x-y); const q = x => d[Math.floor(x*(d.length-1))]; console.log('dA quantiles 50/90/99/100', q(.5).toFixed(4), q(.9).toFixed(4), q(.99).toFixed(4), q(1).toFixed(4));
const n = rows.filter(r=>r.night&&r.dA!=null); const dn = n.map(r=>r.dA).sort((x,y)=>x-y); console.log('night minutes: max dA', dn[dn.length-1].toFixed(4), 'n', n.length);
