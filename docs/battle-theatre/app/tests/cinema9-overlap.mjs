// Round 9 (DEC-CIN9-1): the overlap probe. For sampled minutes of 1 to 3 July it lists every pair of STANDING drawn regiments (the stage's own footprints, separating-axis test, 0 m margin) whose plates overlap,
// and says what places each of the two: a troop-map day position (claim), a ledger place (stop), or neither known. Used for the before/after of the placement rule; no data is changed here.
//   node tests/cinema9-overlap.mjs [out.json] [stepMin]
import fs from 'node:fs';
import { nodeWorld } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs';
import { Stage } from '../src/stage.mjs';
import { stripsOverlap } from '../src/history/separate.mjs';
const DAWN = m => m + 4 * 60 + 3, TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T);
const raw = loadRawFromDisk(), L = createRealHistory({ raw, T: TM, helpers: { civilDawn: DAWN } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo });
stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} });
const rep = L.report({ choices: {}, optionText: {} }), dayRep = rep.day_stops || [], ledRep = rep.ledger_arrivals || [];
const out = process.argv[2], step = +(process.argv[3] || 30);
const idx = new Map(L.units.map((u, i) => [u.id, i]));
// what places each unit at time t: the latest of its applied day stops and its ledger stops that it has reached (arrived) by t, and has not left
const stopsBy = new Map(); const addStop = (id, e) => { if (!stopsBy.has(id)) stopsBy.set(id, []); stopsBy.get(id).push(e); };
for (const d of dayRep) if (d.applied && d.arrive != null) addStop(d.unit, { kind: 'day', claim: d.claim, id: d.id, from: d.arrive });
for (const g of ledRep) addStop(g.unit, { kind: 'ledger', id: g.stop, from: g.arrive });
const placedBy = (id, t) => { let best = null; for (const e of stopsBy.get(id) || []) if (e.from <= t + 1e-6 && (!best || e.from >= best.from)) best = e; return best || { kind: 'none' }; };
const HYP = process.argv[4] === 'packhead';      // hypothesis: every standing unit faces the heading its place or position was laid out with (instead of the heading of its last leg)
const headOf = new Map(); for (const [id, p] of L.plans) { for (const d of p.days || []) headOf.set(id + '|' + d.id, d.headingDeg); for (const s of p.stops || []) headOf.set(id + '|' + s.po, s.headingDeg); }
const bearingToH = deg => Math.PI - deg * Math.PI / 180;
let curT = 0;
const sepOf = (id, pl) => { const p = L.plans.get(id); if (!p) return null; const r = pl.kind === 'day' ? (p.days || []).find(d => d.id === pl.id) : (p.stops || []).find(x => x.po === pl.id); return r && r.separation ? { ...r.separation } : (r && r.sigma_m != null ? null : null); };
const strip = i => { const f = stage.footprint(i, { x: 0, z: 0, c: 1, s: 0, b: null }), b = f.b; if (HYP) { const pl = placedBy(L.units[i].id, curT), hd = headOf.get(L.units[i].id + '|' + pl.id); if (hd != null) { const h = bearingToH(hd); f.c = Math.cos(h); f.s = Math.sin(h); } } return { cx: f.x + f.s * (b[2] + b[3]) / 2, cy: f.z + f.c * (b[2] + b[3]) / 2, ux: f.s, uy: f.c, half: (b[3] - b[2]) / 2, thick: (b[1] - b[0]) / 2 }; };
const MOVING = /march|double|quick|run|trot|gallop|walk/i;
const res = { step, samples: [], pairs: {} }; const nL = L.units.length;
for (let day = 1; day <= 3; day++) for (let m = (day === 1 ? 7 * 60 : 4 * 60); m <= 22 * 60; m += step) {
  const t = (30 + day - 1) * 1440 + m; curT = t; stage.apply(t); const S = [];
  for (let i = 0; i < nL; i++) { if (!stage.present[i] || L.units[i].children.length) continue; const act = stage.act[i]; if (act && MOVING.test(act)) continue; { const pl = placedBy(L.units[i].id, t); if (pl.kind === 'none' || t - pl.from < 10) continue; }       // settled only: 10 minutes after it arrived (a unit still turning to its heading is not a line);
          // standing at a place of the layer only (a column waiting at the entry or still on its road is not a line)
    const s = strip(i); s.i = i; S.push(s); }
  let n = 0;
  for (let a = 0; a < S.length; a++) for (let b = a + 1; b < S.length; b++) {
    const A = S[a], B = S[b]; if (Math.hypot(A.cx - B.cx, A.cy - B.cy) > A.half + B.half + 60) continue;
    if (!stripsOverlap(A, B, 0)) continue; n++;
    const ia = L.units[A.i].id, ib = L.units[B.i].id, pa = placedBy(ia, t), pb = placedBy(ib, t), key = [ia, ib].sort().join(' x ');
    const same = pa.kind === 'day' && pb.kind === 'day' && pa.claim === pb.claim;
    const e = res.pairs[key] || (res.pairs[key] = { a: ia, b: ib, kinds: pa.kind + '/' + pb.kind, same_claim: same, claims: [pa.claim || null, pb.claim || null], minutes: [], d: Math.round(Math.hypot(A.cx - B.cx, A.cy - B.cy)) }); e.minutes.push(t); e.stops = [pa.id || null, pb.id || null]; e.sep = [sepOf(ia, pa), sepOf(ib, pb)];
  }
  res.samples.push({ t, standing: S.length, pairs: n });
}
const keys = Object.keys(res.pairs); const byKind = {}; for (const k of keys) { const p = res.pairs[k], kk = p.kinds + (p.same_claim ? ' (one claim)' : ''); byKind[kk] = (byKind[kk] || 0) + 1; }
res.summary = { distinct_pairs: keys.length, by_kind: byKind, max_pairs_one_minute: Math.max(...res.samples.map(s => s.pairs)) };
console.log(JSON.stringify(res.summary)); if (out) fs.writeFileSync(out, JSON.stringify(res));
