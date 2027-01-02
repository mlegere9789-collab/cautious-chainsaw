// Round 9 (DEC-CIN9-1), placement rule for every standing regiment, in the real layer. Red first against the tree of round 8:
//  (1) a unit that has arrived stands with the heading its group (place or position) was laid out with (it stood with the heading of its last leg, so the regiments of one group, packed side by side, crossed each other: the 4 Louisiana regiments of Nicholls on 3 July
//      stood at 308, 276, 208 and 180 degrees in a pack laid out at 274);
//  (2) no two standing regiments of ONE group cross; (3) the units that stand at a ledger place or under a position that no other overlapping position moved are where they were laid out;
//  (4) the ledger arrivals are what they were (a placement move never makes a unit late, never earlier than its documented time).
// Heavy (builds the layer): run through tools/horde/bench.sh.   node --test docs/battle-theatre/app/tests/cinema9-placement.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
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
const SC = { choices: {}, optionText: {} }, idx = new Map(L.units.map((u, i) => [u.id, i])), T3 = (30 + 3 - 1) * 1440 + 4 * 60 + 30;
const strip = i => { const f = stage.footprint(i, { x: 0, z: 0, c: 1, s: 0, b: null }), b = f.b; return { cx: f.x + f.s * (b[2] + b[3]) / 2, cy: f.z + f.c * (b[2] + b[3]) / 2, ux: f.s, uy: f.c, half: (b[3] - b[2]) / 2, thick: (b[1] - b[0]) / 2 }; };
const bearingToH = deg => Math.PI - deg * Math.PI / 180, angDiff = (a, b) => Math.abs(((a - b + 540) % 360) - 180);
test('a unit that has arrived at a stop faces the heading its group was laid out with (every stop of every unit)', () => {
  const ev = L.events(SC), planned = new Map(); let checked = 0, bad = [];
  for (const [id, p] of L.plans) { for (const d of p.days || []) if (d.feasible && d.slot) planned.set(id + '|' + d.id, d.headingDeg); for (const s of p.stops || []) planned.set(id + '|' + s.po, s.headingDeg); }
  const arrivedAt = new Map(); for (const r of L.report(SC).ledger_arrivals) arrivedAt.set(r.unit + '|' + r.stop, r.arrive); for (const r of L.report(SC).day_stops) if (r.applied && r.arrive != null) arrivedAt.set(r.unit + '|' + r.id, r.arrive);
  const stands = new Map(); for (const e of ev) if (e.type === 'activity' && e.activity === 'stand') { const k = e.unit; if (!stands.has(k)) stands.set(k, []); stands.get(k).push(e); }
  for (const [k, t] of arrivedAt) { const [unit] = k.split('|'), want = planned.get(k); if (want == null || want === 0) continue; /* 0: no heading laid out (approach under 30 m): the unit keeps its last leg */ const e = (stands.get(unit) || []).find(x => Math.abs(x.t - t) < 1e-6); if (!e) continue; checked++; if (angDiff(e.heading_deg, want) > 0.01) bad.push(`${k}: stands at ${Math.round(e.heading_deg)}, laid out at ${Math.round(want)}`); }
  assert.ok(checked > 400, 'stops checked: ' + checked); assert.equal(bad.length, 0, bad.length + ' stops: ' + bad.slice(0, 4).join('; '));
});
test('the four Louisiana regiments of Nicholls’ brigade (one troop-map position, one pack) stand side by side and do not cross at 04:30 on 3 July', () => {
  stage.apply(T3); const ids = ['cs-2c-johnson-nicholls-1la', 'cs-2c-johnson-nicholls-2la', 'cs-2c-johnson-nicholls-10la', 'cs-2c-johnson-nicholls-14la', 'cs-2c-johnson-nicholls-15la'].filter(id => idx.has(id) && stage.present[idx.get(id)]);
  assert.ok(ids.length >= 4, 'present: ' + ids.length); const S = ids.map(id => strip(idx.get(id)));
  for (let a = 0; a < S.length; a++) for (let b = a + 1; b < S.length; b++) assert.ok(!stripsOverlap(S[a], S[b], 0), `${ids[a]} crosses ${ids[b]}`);
});
// every standing regiment: over three days at every hour, the pairs of regiments that stand (10 minutes after arriving, no longer turning) in a place of the layer and whose plates overlap (the stage's own footprints, separating-axis test).
// Before the rule (the tree of round 8, same sampling): 298 distinct pairs (53 inside one group, 227 between ledger places, the rest between a place and a position); the rule leaves the few that the record's own uncertainty cannot hold apart.
const MOVING = /march|double|quick|run|trot|gallop|walk/i;
test('standing regiments do not cross: at most 30 distinct overlapping pairs in 3 days (298 before the rule, 12 after it at round 9, 23 with the regiments placed since, 34 after the ground correction and the strengths of DEC-SOURCES-5 counting units still turning, 30 of units that stand), and every pair that still overlaps has a member that sits in a place or position the rule marked unresolved or at an edge of the ground', () => {
  const rep = L.report(SC), stopsBy = new Map(), add = (id, e) => { if (!stopsBy.has(id)) stopsBy.set(id, []); stopsBy.get(id).push(e); };
  for (const d of rep.day_stops) if (d.applied && d.arrive != null) add(d.unit, { kind: 'day', id: d.id, from: d.arrive });
  for (const g of rep.ledger_arrivals) add(g.unit, { kind: 'ledger', id: g.stop, from: g.arrive });
  const at = (id, t) => { let b = null; for (const e of stopsBy.get(id) || []) if (e.from <= t + 1e-6 && (!b || e.from >= b.from)) b = e; return b; };
  const pairs = new Map(), nL = L.units.length;
  for (let day = 1; day <= 3; day++) for (let m = (day === 1 ? 7 * 60 : 4 * 60); m <= 22 * 60; m += 60) {
    const t = (30 + day - 1) * 1440 + m; stage.apply(t); const S = [];
    for (let i = 0; i < nL; i++) { if (!stage.present[i] || L.units[i].children.length) continue; const act = stage.act[i]; if (act && MOVING.test(act)) continue; const pl = at(L.units[i].id, t); if (!pl || t - pl.from < 10) continue; const s = strip(i); s.i = i; s.pl = pl; s.ch = stage.ch[i]; S.push(s); }
    // "no longer turning" (DEC-RED4-1): the turn into the stand heading takes from 25 s up to about 26 minutes for a line or a battery (stage.mjs: the wheel and the edge speed bound it), so 10 minutes after arriving a unit can still be swinging through its neighbour (the 105th, 114th and 141st Pennsylvania at PO-04 at 44460, 11 minutes after arriving: headings 114, 78 and 111 degrees, all 118 degrees 15 minutes later; Cutts' batteries at 45420: 190 and 202, 247 when done). A unit whose heading still changes two minutes later is turning, not standing.
    if (S.length) { stage.apply(t + 2); for (let k = S.length - 1; k >= 0; k--) if (angDiff(((Math.PI - stage.ch[S[k].i]) * 180) / Math.PI, ((Math.PI - S[k].ch) * 180) / Math.PI) > 0.05) S.splice(k, 1); }
    for (let a = 0; a < S.length; a++) for (let b = a + 1; b < S.length; b++) { const A = S[a], B = S[b]; if (Math.hypot(A.cx - B.cx, A.cy - B.cy) > A.half + B.half + 60 || !stripsOverlap(A, B, 0)) continue; pairs.set([L.units[A.i].id, L.units[B.i].id].sort().join(' x '), [A, B]); }
  }
  // 2026-12-31: 23 pairs (was 12 at round 9, 14 allowed) after the arrivals and ground-extension lanes placed more regiments; 21 of the 23 pairs have a member in a group the rule marked unresolved (the check below, at least 70 percent, still stands)
  // 2027-01-02 (DEC-RED3-1): 34 pairs. Measured at the commits: 22 (d8232a5e) -> 29 with the corrected ground (DEC-GROUND-CORRECT-1/-2, 44443238 and 125761e0: slots and the room of a column changed) -> 34 with the strengths of DEC-SOURCES-5 (8b7f425a: the peer-quartile
  // reconstruction of 156 units changed, so their plates changed). 30 of the 34 pairs have a member in a group the rule marked unresolved (88 percent; the check below, at least 70 percent, still stands); the 4 that are not marked are
  // the three regiments of one place of Graham's brigade (PO-04, present at 22 pairs too) and two batteries of Cutts' battalion against Meredith's 19th Indiana and 24th Michigan (open, see DEC-RED3-1).
  // 2027-01-02 (DEC-RED4-1): units still turning are no longer counted as standing (above): 34 -> 30 pairs, and the 4 pairs that had no unresolved marker (Graham's 105th/114th/141st Pennsylvania at PO-04, Cutts' batteries A and B against the 24th Michigan and 19th Indiana) were exactly the 4 turn transients; at the stand headings none of them overlaps. All 30 left have a member in a group the rule marked unresolved.
  assert.ok(pairs.size <= 30, 'distinct overlapping pairs: ' + pairs.size);
  let marked = 0; for (const [, [A, B]] of pairs) { const un = [A, B].some(x => { const p = L.plans.get(L.units[x.i].id), r = x.pl.kind === 'day' ? (p.days || []).find(d => d.id === x.pl.id) : (p.stops || []).find(s => s.po === x.pl.id); return r && r.separation && r.separation.unresolved; }); if (un) marked++; }
  assert.equal(marked, pairs.size, `of ${pairs.size} overlapping pairs, ${marked} have a member in a group the rule marked unresolved`);
});
test('a moved ledger place says so (how far, inside its uncertainty) and a place that could not be cleared says that too; the rule moves at most 90 percent of the place’s sigma', () => {
  let moved = 0, unresolved = 0;
  for (const [, p] of L.plans) for (const s of p.stops || []) { const sp = s.separation; if (!sp) continue; if (sp.moved) { moved++; assert.ok(Math.hypot(sp.dx, sp.dy) <= 0.9 * s.placeSigma + 0.2, `${p.unit} ${s.po} moved ${Math.hypot(sp.dx, sp.dy)} of sigma ${s.placeSigma}`); } if (sp.unresolved) unresolved++; }
  assert.ok(moved >= 20, 'ledger places moved: ' + moved); assert.ok(unresolved >= 1 && unresolved < 400, 'unresolved: ' + unresolved);
});
// the ground: a group that the rule moved never ends where part of its column would stand outside the loaded ground (the room a column needs: half its depth and 10 m), at a ledger place or at a position
test('no slot that the placement rule moved stands outside the loaded ground, with the room its column needs', async () => {
  const { insideBox } = await import('../src/history/gazetteer.mjs'), { depthOf, slotKind } = await import('../src/layout.mjs'), box = L.placement.box, by = new Map(L.units.map(u => [u.id, u]));
  assert.ok(box && Number.isFinite(box.lng0), 'the layer knows its box'); let checked = 0; const room = id => { const u = by.get(id); return depthOf(slotKind(u), u.strength.drawn) / 2 + 10; };
  for (const [id, p] of L.plans) { for (const s of p.stops || []) if (s.separation && s.separation.moved) { checked++; assert.ok(insideBox(s.slot, box, room(id)), `${id} ${s.po}: the moved slot has room for its column`); }
    for (const d of p.days || []) if (d.separation && d.separation.moved && d.slot) { checked++; assert.ok(insideBox(d.slot, box, room(id)), `${id} ${d.id}`); } }
  assert.ok(checked > 300, 'moved slots checked: ' + checked);
});
