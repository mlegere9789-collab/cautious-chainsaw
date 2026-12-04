// Q05.1 / Q05.2 (GATE-SPEC-B): a leg's declared gait must be a documented gait. A march leg averages between common time and quick time (Hardee/Casey, drill-timing.json),
// a double_quick leg between the double quick and the urgent double quick; a leg whose documented time needs a speed between the two is split into a march leg and a double_quick leg
// (two legs, each inside its gait, the same departure, the same arrival, the same route). Nothing is relabelled. A gun piece never moves faster than the foot bound between two samples.
//   node --test docs/battle-theatre/app/tests/gait-honest.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { nodeWorld, BT } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory, SPEED } from '../src/history/real.mjs';
import { distM } from '../src/history/gazetteer.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs';
import { Stage, HIDDEN, MAX_TURN_S } from '../src/stage.mjs';

const DT = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/anim3d/drill-timing.json'), 'utf8')).march;
const MARCH = [Math.min(DT.common_time.speedMs, DT.quick_time.speedMs, DT.route_step.speedMs), Math.max(DT.common_time.speedMs, DT.quick_time.speedMs, DT.route_step.speedMs)];
const DQ = [DT.double_quick.speedMs, DT.double_quick_urgent.speedMs];
const raw = loadRawFromDisk(), TM = terrainMeta(); const { T } = await nodeWorld(); const geo = makeGeo(T);
const L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } });
const SCENARIOS = [{}, { choices: { 'C-004': 'v1' }, optionText: { 'C-004': 'at dawn' } }, { choices: { 'C-003': 'v1', 'C-005': 'v2' }, optionText: { 'C-003': '08:00 (head of column)', 'C-005': '07:30 (EPP, FREE, PADRE)' } }];
const TOL = 0.003;       // the gate measures in the stage frame (a projection of the same ground): up to 0.3 % from the geodesic length

test('Q05.1: every foot leg declares a documented gait and its mean speed is inside the range of that gait; no leg is relabelled to pass', () => {
  let legs = 0, split = 0, bad = [];
  for (const sc of SCENARIOS) {
    const { events } = L.both(sc), by = new Map();
    for (const e of events) { if (!by.has(e.unit)) by.set(e.unit, []); by.get(e.unit).push(e); }
    for (const [id, evs] of by) {
      const u = L.units.find(x => x.id === id); if (u.arm === 'cavalry') continue;
      const acts = evs.filter(e => e.type === 'activity'), paths = evs.filter(e => e.type === 'path');
      for (const p of paths) {
        let len = 0; for (let i = 1; i < p.wp.length; i++) len += distM(p.wp[i - 1], p.wp[i]);
        const t0 = p.wp[0].t, t1 = p.wp.at(-1).t; if (!(t1 > t0)) continue; const v = len / ((t1 - t0) * 60);
        let g = null; for (const a of acts) { if (a.t > t0 + 1e-9) break; if (a.activity === 'march' || a.activity === 'double_quick') g = a.activity; }
        legs++; const r = g === 'march' ? MARCH : g === 'double_quick' ? DQ : null;
        if (!r || v < r[0] * (1 - TOL) || v > r[1] * (1 + TOL)) bad.push(`${id} ${g} ${v.toFixed(4)} m/s at ${t0.toFixed(2)}`);
      }
    }
  }
  assert.ok(legs > 1000, 'legs examined: ' + legs);
  assert.deepEqual(bad.slice(0, 8), [], `${bad.length} leg(s) outside the range of their gait`);
});

test('Q05.1: a leg that needs a speed between quick time and double quick is two legs of the same route: march then double_quick, same departure and arrival, joined at one point, tier unchanged', () => {
  const sc = {}; const { events } = L.both(sc); let pairs = 0;
  const by = new Map(); for (const e of events) { if (!by.has(e.unit)) by.set(e.unit, []); by.get(e.unit).push(e); }
  for (const [id, evs] of by) {
    const paths = evs.filter(e => e.type === 'path');
    for (let k = 1; k < paths.length; k++) {
      const a = paths[k - 1], b = paths[k]; if (b.wp[0].t !== a.wp.at(-1).t || evs.some(e => e.type === 'activity' && e.activity === 'stand' && e.t === b.wp[0].t)) continue;       // joined in time with no stand between: a split
      pairs++; assert.equal(b.wp[0].lng, a.wp.at(-1).lng, id); assert.equal(b.wp[0].lat, a.wp.at(-1).lat, id); assert.equal(b.tier, a.tier, id);
      const act = t => evs.filter(e => e.type === 'activity' && e.t <= t + 1e-9).at(-1).activity; assert.equal(act(a.wp[0].t), 'march', id); assert.equal(act(b.wp[0].t), 'double_quick', id);
    }
  }
  assert.ok(pairs >= 20, 'split legs: ' + pairs);
});

test('Q05.2: no gun piece moves faster than the urgent double quick between two samples (a block turns no faster than its far end can move)', () => {
  const w = worldFromUnits(T, geo, L), st = new Stage({ layer: L, world: w, T, geo }); st.loadScenario({ id: 'x', choices: {}, optionText: {} });
  const U = L.units, nG = w.gunF.length / 8, owner = new Int32Array(nG).fill(-1); w.units.forEach(x => { if (x.gun != null) owner[x.gun] = x.parent; });
  const HID = HIDDEN / 2, B = DQ[1] * 1.0001; let prev = null, pt = 0, worst = 0, n = 0, arts = new Set(U.filter(u => u.arm === 'artillery' && u.drawn).map(u => U.indexOf(u)));
  const bad = [];
  for (let t = 43700; t <= 46200; t += 0.25) {
    st.apply(t, t * 60); const cur = new Float64Array(nG * 2);
    for (let g = 0; g < nG; g++) { cur[g * 2] = w.gunF[g * 8]; cur[g * 2 + 1] = w.gunF[g * 8 + 1]; }
    if (prev) for (let g = 0; g < nG; g++) { if (!arts.has(owner[g]) || cur[g * 2] >= HID || prev[g * 2] >= HID) continue; const d = Math.hypot(cur[g * 2] - prev[g * 2], cur[g * 2 + 1] - prev[g * 2 + 1]), dt = (t - pt) * 60; n++; if (d > B * dt + 1) bad.push(`${U[owner[g]].id} ${t} ${(d / dt).toFixed(2)}`); worst = Math.max(worst, d / dt); }
    prev = cur; pt = t;
  }
  assert.ok(n > 100000, 'pairs ' + n); assert.deepEqual(bad.slice(0, 6), [], `${bad.length} jumps, worst ${worst.toFixed(3)} m/s`);
});

test('Q05.1: the march-then-double-quick split is marked plausible-procedural on both legs and registered; no other leg carries the mark; the report lists every split', () => {
  const { events } = L.both({}), rep = L.report({}), marked = events.filter(e => e.type === 'path' && e.gait_split);
  assert.ok(marked.length >= 40 && marked.length % 2 === 0, 'marked legs ' + marked.length);
  for (const e of marked) {
    assert.equal(e.gait_split.tier, 'plausible-procedural'); assert.match(e.gait_split.register, /^EG-\d{4}$/); assert.equal(e.gait_split.order, 'march_then_double_quick'); assert.ok(e.gait_split.dm_m > 0);
    assert.equal(e.tier, 'plausible-procedural', 'the leg itself shows the weakest tier');
  }
  // the marked legs are exactly the legs of the pairs the unmarked test above finds (same unit, joined in time with no stand between)
  const by = new Map(); for (const e of events) { if (!by.has(e.unit)) by.set(e.unit, []); by.get(e.unit).push(e); }
  let pairs = 0; for (const [id, evs] of by) { const ps = evs.filter(e => e.type === 'path'); for (let k = 1; k < ps.length; k++) { const a = ps[k - 1], b = ps[k]; if (b.wp[0].t !== a.wp.at(-1).t || evs.some(e => e.type === 'activity' && e.activity === 'stand' && e.t === b.wp[0].t)) continue; pairs++; assert.ok(a.gait_split && b.gait_split, id + ' split not marked'); assert.equal(a.gait_split.part, 'march'); assert.equal(b.gait_split.part, 'double_quick'); } }
  assert.equal(marked.length, pairs * 2); assert.ok(Array.isArray(rep.gait_splits) && rep.gait_splits.length === pairs, 'report.gait_splits ' + (rep.gait_splits || []).length + ' vs ' + pairs);
});

test('Q05.3: a turn takes the time its far end needs under the documented urgent double quick, never more than the stated cap, and the heading lag over the default scenario is bounded; a turn longer than the drill wheel is plausible-procedural', () => {
  const w = worldFromUnits(T, geo, L), st = new Stage({ layer: L, world: w, T, geo }); st.loadScenario({ id: 'x', choices: {}, optionText: {} });
  const lag = [], long = []; let n = 0;
  for (let i = 0; i < L.units.length; i++) { let rec = null; for (const e of st.track[i] || []) { const nx = st._step(rec, e); if (rec && rec.head != null && e.type === 'activity' && nx !== rec && nx.actT === e.t) { n++; lag.push(nx.turnS); if (nx.turnTier !== 'inferred') long.push(nx); assert.ok(['inferred', 'plausible-procedural'].includes(nx.turnTier), 'turn tier ' + nx.turnTier); } rec = nx; } }
  lag.sort((a, b) => a - b); const q = p => lag[Math.floor(p * (lag.length - 1))];
  assert.ok(n > 3000, 'turns ' + n); assert.ok(lag.at(-1) <= MAX_TURN_S, 'longest turn ' + lag.at(-1)); assert.ok(MAX_TURN_S <= 7200 && lag.at(-1) < MAX_TURN_S, 'the stated cap');
  assert.ok(q(0.5) <= 30 && q(0.9) <= 250, `heading lag p50 ${q(0.5)} p90 ${q(0.9)}`); assert.ok(lag.filter(x => x > 600).length <= 0.1 * lag.length && long.length >= lag.filter(x => x > 600).length, 'turns over ten minutes are few and all marked'); assert.ok(long.length > 0 && long.every(r => r.turnTier === 'plausible-procedural'));
});
