// Round 7, item 4: the numbers behind the motion sheet, in node (no browser): a regiment of N men through the product's own animation system (anim3d): a march, a halt and a firing spell, the way the real layer's
// segments feed it. Reports the spread of the stride phase (drill step against route step), how many different clips and clip times the men show at the halt, and when the men of a firing line shoot.
//   node docs/battle-theatre/app/tests/cinema-motion-analysis.mjs [N=496]
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { AnimSystem, ClipSel, FirePlan } from '../src/anim3d/index.mjs';
const HERE = path.dirname(fileURLToPath(import.meta.url)), APP = path.resolve(HERE, '..'), N = +(process.argv[2] || 496), skeleton = JSON.parse(fs.readFileSync(path.join(APP, 'data', 'figures3d', 'skeleton.json'), 'utf8')), varFn = k => (k * 0.6180339887) % 1;
const circ = xs => { let c = 0, s = 0; for (const x of xs) { c += Math.cos(2 * Math.PI * x); s += Math.sin(2 * Math.PI * x); } const R = Math.hypot(c, s) / xs.length; return { R: +R.toFixed(4), sdCycles: +(Math.sqrt(-2 * Math.log(Math.max(R, 1e-9))) / (2 * Math.PI)).toFixed(4) }; };
const out = {};
const mk = (segs, id = 'U') => { const A = new AnimSystem({ skeleton }); const u = A.addUnit({ unitId: id, n: N, arm: 'infantry', variation: varFn }); u.setSegments(segs); return { A, u }; };
const sample = (u, t) => { const o = new ClipSel(), cl = new Map(), tt = []; for (let k = 0; k < N; k++) { u.clipAt(k, t, o); cl.set(o.a, (cl.get(o.a) || 0) + 1); tt.push(o.ta); } return { clips: Object.fromEntries([...cl].map(([a, n]) => [u.lib.defs ? a : a, n])), times: tt }; };
// 1. march: quick time (drill) and route step (loose)
for (const [name, route] of [['quick_time (drill)', false], ['route_step', true]]) {
  const { u } = mk([{ t0: 0, activity: 'march', speed: 1.25, route }]); const S = sample(u, 100), seg = u.segs[0], cyc = S.times.map(x => ((x % 1) + 1) % 1);
  out['march ' + name] = { gait: seg.g && seg.g.gait, drill: seg.g && seg.g.drill, clips: Object.keys(S.clips).length, distinctClipTimes: new Set(S.times.map(x => Math.round(x * 1e6))).size, phaseCircularSd_cycles: circ(cyc.map(x => x)).sdCycles, phaseSpreadNote: 'share of the men within 0.1 cycle of the unit mean phase: ' + (() => { const c = circ(cyc); const m = Math.atan2(cyc.reduce((s, x) => s + Math.sin(2 * Math.PI * x), 0), cyc.reduce((s, x) => s + Math.cos(2 * Math.PI * x), 0)) / (2 * Math.PI); return +(cyc.filter(x => { let d = Math.abs(x - ((m % 1) + 1) % 1); d = Math.min(d, 1 - d); return d < 0.1; }).length / N).toFixed(3); })() };
}
// 2. halt: shoulder arms, 5 s and 120 s in
{ const { u } = mk([{ t0: 0, activity: 'march', speed: 1.25 }, { t0: 50, activity: 'stand', speed: 0 }]); for (const t of [55, 170, 400]) { const S = sample(u, t); out['halt at ' + t + ' s'] = { clips: Object.keys(S.clips).length, men_per_clip: S.clips, distinctClipTimes: new Set(S.times.map(x => Math.round(x * 100))).size, clipTimeSpread: +(Math.max(...S.times) - Math.min(...S.times)).toFixed(2) }; } }
// 3. fire: at will, a 150 s spell; when do the men shoot (the plan's shot times), how are they spread
{
  const plan = FirePlan.create({ unitId: 'F', n: N, seed: 1863, mode: 'at_will', startS: 100, endS: 250, cycleS: { min: 20, max: 30 }, files: Math.ceil(N / 2), ranks: 2, weapon: 'long_arm', tier: 'plausible-procedural' }); plan.weaponId = 'm1861_springfield'; plan.weaponKind = 'long_arm'; plan.round = 'ball';
  const { A, u } = mk([{ t0: 0, activity: 'stand', speed: 0 }, { t0: 100, activity: 'fire', plan, mode: 'at_will' }], 'F'); const shots = []; A.bus.onFire((uu, k, t) => shots.push([k, t])); A.advance(0, 250);
  const first = new Map(), per = new Map(); for (const [k, t] of shots) { if (!first.has(k)) first.set(k, t); per.set(k, (per.get(k) || 0) + 1); }
  const f = [...first.values()].sort((a, b) => a - b), bins = new Array(10).fill(0); for (const [, t] of shots) bins[Math.min(9, Math.max(0, Math.floor((t - 100) / 15)))]++;
  const o = new ClipSel(), at = { stand: 0 }; const cl = new Map(); for (let k = 0; k < N; k++) { u.clipAt(k, 150, o); cl.set(o.a, (cl.get(o.a) || 0) + 1); }
  out['fire at will, 150 s'] = { menWhoFired: first.size, shots: shots.length, shotsPerManPerMinute: +(shots.length / N / 2.5).toFixed(2), firstShotWindow_s: [+(f[0] - 100).toFixed(1), +(f[f.length - 1] - 100).toFixed(1)], shotsPer15sBin: bins, clipsAt150s: cl.size, distinctClipTimesAt150s: (() => { const s = new Set(); for (let k = 0; k < N; k++) { u.clipAt(k, 150, o); s.add(Math.round(o.ta * 100)); } return s.size; })() };
}
console.log(JSON.stringify(out, null, 1));
