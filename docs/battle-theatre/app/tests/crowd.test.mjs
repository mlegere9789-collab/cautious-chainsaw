// Node tests (no browser) for the figure pass's data and animation driver (src/crowd): one record per figure from the manifests, the animation is a pure function of time, the clip bank and the mesh store
// keep their layouts, the stage's activity timelines follow the admitted events, and the turn time of a block scales with its extent.
//   node --test docs/battle-theatre/app/tests/crowd.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { nodeWorld, BT } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits, CREW_POSTS } from '../src/world-from-units.mjs';
import { Stage, MAX_TURN_S, WHEEL_FLANK_MS } from '../src/stage.mjs';
import { CrowdAnim, GUN_ROUNDS_WAR, GUN_ROUNDS_ALLOWANCE, pieceRoundsCap } from '../src/crowd/anim.mjs';
import { ClipBank, CORE } from '../src/crowd/clips.mjs';
import { buildCrowdData, figureSources } from '../src/crowd/data.mjs';
import { MeshStore } from '../src/crowd/meshes.mjs';
import { buildPal } from '../src/crowd/tables.mjs';
import { minOf } from '../src/clock.mjs';

const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T);
const L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo });
stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} });
const skeleton = JSON.parse(fs.readFileSync(path.join(BT, 'app/data/figures3d/skeleton.json'), 'utf8')), D = new CrowdAnim({ skeleton, world, layer: L, stage });
const tMin = minOf(7, 3, 13) + 30, tSec = tMin * 60; stage.apply(tMin);

test('every world figure has exactly one source (unit, index) and the sources tile the figure table', () => {
  const src = figureSources(world, L.units.length); let n = 0, next = 0; for (const s of src) { assert.equal(s.first, next); next += s.n; n += s.n; } assert.equal(n, world.count);
});
test('the instance table: one record per figure from instanceFromHistory, no figure without a manifest, the 140th New York drawn in generic dress and listed', async () => {
  const data = await buildCrowdData({ layer: L, world, sliceMs: 1e9 }); assert.equal(data.inst.length, world.count * 4); assert.equal(data.count, world.count);
  assert.ok(data.nVariants > 100 && data.varInfo.length === data.nVariants * 4 && data.varPal.length === data.nVariants * 14 * 4);
  assert.ok(data.disputed.length >= 1 && data.disputed.every(d => d.figures > 0), 'the disputed unit is listed');
  for (let i = 0; i < world.count; i += 997) assert.ok((data.inst[i * 4] & 0xffff) < data.nVariants);
  const again = await buildCrowdData({ layer: L, world }); assert.equal(again, data, 'the second visit reuses the table (warm cache)');
});
test('the animation of every figure on the field is a pure function of time (order of evaluation does not matter)', () => {
  const run = rev => { let acc = 0; const idx = [...Array(world.units.length).keys()]; if (rev) idx.reverse(); for (const i of idx) { if (stage.present[i] !== 1) continue; const w = world.units[i]; for (let q = 0; q < w.count; q += 7) { const k = rev ? w.count - 1 - q : q, s = D.clipAt(i, k, tSec); acc += s.a * 31 + Math.round(s.d[0] * 1000); } } return acc; };
  let a = 0, b = 0; const seen = new Set(); for (let i = 0; i < world.units.length; i++) if (stage.present[i] === 1) { const w = world.units[i]; for (let q = 0; q < w.count; q += 7) { const s = D.clipAt(i, q, tSec); seen.add(s.a); a += s.a * 31 + Math.round(s.d[0] * 1000); } }
  for (let i = world.units.length - 1; i >= 0; i--) if (stage.present[i] === 1) { const w = world.units[i]; for (let q = 0; q < w.count; q += 7) { const s = D.clipAt(i, q, tSec); b += s.a * 31 + Math.round(s.d[0] * 1000); } }
  assert.equal(a, b); assert.ok(seen.size >= 3, 'more than one clip is played on the field at 13:30 on 3 July'); void run;
});
// gate Q14.5 / Q14.6: a battery serves only the pieces its layer draws, and a gun fires no more than the documented stock or the documented expenditure
test('ammunition: the constants are the Instruction for Field Artillery figures (224 rounds a gun, the campaign allowance double) and a piece\'s cap is the allowance or its share of the documented expenditure', () => {
  const ord = JSON.parse(fs.readFileSync(path.join(BT, 'drill/ordnance_tables.json'), 'utf8')).items.find(i => i.id === 'ORD-BATT-WAR'), art = JSON.parse(fs.readFileSync(path.join(BT, 'drill/drill_artillery.json'), 'utf8')).items.find(i => i.id === 'ART-FA-116');
  assert.equal(GUN_ROUNDS_WAR, ord.data.per_gun); assert.match(art.paraphrase, /double/); assert.equal(GUN_ROUNDS_ALLOWANCE, 2 * GUN_ROUNDS_WAR);
  assert.equal(pieceRoundsCap({ count: 6 }), 448); assert.equal(pieceRoundsCap({ count: 6, rounds_documented: { rounds: 240 } }), 40); assert.equal(pieceRoundsCap({ count: 4, rounds_documented: { rounds: 5000 } }), 448); assert.equal(pieceRoundsCap({ count: null }), 0);
});
test('ammunition (Q14.6): no by-piece fire plan of any unit in any scenario of the sample fires more than the allowance or the battery\'s documented expenditure, and none is built for a battery whose guns are not drawn (Q14.5)', () => {
  const nL = L.units.length; let plans = 0;
  for (let ui = 0; ui < world.units.length; ui++) {
    const li = ui < nL ? ui : world.units[ui].parent, lu = L.units[li], segs = D._segsOf(ui);
    for (const g of segs) { if (g.activity !== 'serve_guns') continue; plans++; const crew = ui >= nL;
      assert.ok(crew, `${lu.id}: the battery's own men do not serve invented pieces`); assert.equal(lu.guns.status, 'drawn', `${lu.id}: pieces are served only where the layer draws them`);
      const cap = pieceRoundsCap(lu.guns), n = g.plan.lastCycle(0) + 1; assert.ok(Number.isFinite(n) && n <= cap, `${lu.id}: ${n} rounds from one piece against a cap of ${cap}`);
      const doc = lu.guns.rounds_documented; if (doc) assert.ok(n * lu.guns.count <= doc.rounds, `${lu.id}: ${n * lu.guns.count} rounds against the documented ${doc.rounds}`); }
  }
  assert.ok(plans > 0, 'the XII Corps batteries open fire on 3 July 04:30 (clause CL-172)');
});
test('crew posts (Q14.7): every post the world draws at a gun is a role of the kit\'s crew table with a manual item (the ninth man is the chief of the caisson, No. 8 of the manual, ART-FA-07)', () => {
  const roles = new Map(JSON.parse(fs.readFileSync(path.join(BT, 'kit/weapons.json'), 'utf8')).artillery.crew.roles.map(r => [r.role, r])), items = new Set([...JSON.parse(fs.readFileSync(path.join(BT, 'drill/drill_artillery.json'), 'utf8')).items].map(i => i.id));
  assert.equal(CREW_POSTS.length, 9);
  for (const [name] of CREW_POSTS) { const r = roles.get(name); assert.ok(r && r.manual_item_ids.length, `post ${name} has no documented role`); for (const id of r.manual_item_ids) assert.ok(items.has(id), id); }
});
test('stage.unitSegments: timelines are sorted, start at the unit\'s entry and never name an activity the animator does not know', () => {
  let units = 0; for (let i = 0; i < L.units.length; i++) { const s = stage.unitSegments(i); if (!s.length) continue; units++; for (let k = 1; k < s.length; k++) assert.ok(s[k].t0 > s[k - 1].t0); for (const g of s) assert.ok(['stand', 'march', 'double_quick', 'halt', 'rest', 'fire', 'serve_guns', 'gallop', 'build_works', 'camp'].includes(g.activity), g.activity); }
  assert.ok(units > 100);
});
test('delegated decision DD-10: cavalry units use the Wheeler 1863 gait basis, artillery the 1863 field artillery manual', () => {
  const ci = L.units.findIndex((u, i) => u.drawn && u.arm === 'cavalry' && world.units[i].count > 0), ai = L.units.findIndex((u, i) => u.drawn && u.arm === 'artillery' && world.units[i].count > 0);
  assert.ok(ci >= 0 && ai >= 0); assert.equal(D.get(ci).opts.gaitBasis, 'wheeler_1863'); assert.equal(D.get(ai).opts.gaitBasis, 'fa_1863');
});
test('the clip bank: the core clips bake into the texture layout (two frames per row), the identity frame is the rest pose, variants map to their base clip', () => {
  const bank = new ClipBank(D.lib); let n = 0; for (const _ of bank.prebake(CORE.slice(0, 6))) n++; void 0; assert.equal(n, 6);
  const e = bank.human.byClip.get(bank.index.get('stand_shoulder')) || bank.ensure(bank.index.get('stand_shoulder')); assert.ok(e.n >= 1 && e.fps > 0);
  const out = new Float64Array(3); bank.rows(bank.index.get('march_quick_time_shoulder'), 0.5, out, 0); assert.ok(out[2] >= 0 && out[2] < 1);
  const id = bank.horse.addIdentity(); assert.equal(bank.horse.addIdentity(), id); const o = ((id >> 1) * bank.horse.width + (id & 1) * bank.horse.tpf) * 4; assert.ok(bank.horse.data[o] !== 0 && bank.horse.data[o + 5] !== 0 && bank.horse.data[o + 1] === 0);
  const variant = [...bank.lib.variantsOf.values()][0][1]; assert.equal(bank.baseOf[bank.index.get(variant)], bank.index.get([...bank.lib.variantsOf.keys()][0]));
});
test('the mesh store packs 28 byte vertices with absolute indices, weights sum to 255, a dynamic slice is rewritten in place', () => {
  const ms = new MeshStore(8, 8), m = { nv: 3, pos: Float32Array.from([0, 0, 0, 1, 0, 0, 0, 1, 0]), nrm: Float32Array.from([0, 0, 1, 0, 0, 1, 0, 0, 1]), mat: Uint8Array.from([7, 7, 7]), joints: Uint8Array.from([1, 2, 0, 0, 1, 0, 0, 0, 2, 3, 0, 0]), weights: Float32Array.from([.5, .5, 0, 0, 1, 0, 0, 0, .3, .7, 0, 0]), flags: Uint8Array.from([0, 0, 0]), idx: Uint32Array.from([0, 1, 2]) };
  const a = ms.add('a', m), b = ms.add('b', m); assert.equal(b.firstVertex, 3); assert.equal(ms.ib[b.firstIndex], 3); for (let v = 0; v < 6; v++) { const o = v * 28 + 24; assert.equal(ms.vb[o] + ms.vb[o + 1] + ms.vb[o + 2] + ms.vb[o + 3], 255); } assert.ok(a.indexCount === 3);
  const d1 = ms.setDynamic('w', m), d2 = ms.setDynamic('w', { ...m, nv: 3 }); assert.equal(d1.firstIndex, d2.firstIndex); assert.ok(ms.version >= 1, 'the store grew (capacity doubled) and says so');
});
test('the palette table: every material has a row, the variant slots are the figures3d slots, earth is material 63', () => {
  const p = buildPal({ us_national: [177, 121, 133] }); assert.equal(p.length, 128 * 3 * 4); assert.ok(p[(63) * 4] > 0 && p[(128 + 63) * 4 + 1] === -1); assert.ok(p[(256 + 1) * 4] > 0, 'flag mean colour of the national colour');
});
test('block turn time scales with the formation extent and the unit\'s own speed: the far end never moves faster than the documented urgent double quick (2.5146 m/s, Hardee 114), peak of the smoothstep included (gate Q05.3)', () => {
  const FOOT = 2.5146, i = L.units.findIndex((u, k) => u.drawn && world.units[k].count > 200), id = L.units[i].id, wu = world.units[i], s0 = stage.sold0;
  // the radius of the figure farthest from the unit's origin in either of its layouts (what the gate measures: soldiers, and for a battery the guns and their crews)
  let ext = 0; for (let k = 0; k < wu.count; k++) ext = Math.max(ext, Math.hypot(s0[(wu.first + k) * 4], s0[(wu.first + k) * 4 + 1])); if (wu.alt) for (let k = 0; k < wu.count; k++) ext = Math.max(ext, Math.hypot(wu.alt[k * 2], wu.alt[k * 2 + 1]));
  const peak = (nxt, v, dA) => Math.hypot(v, 1.5 * dA / nxt.turnS * ext);   // the gate's rule for a column (Q05.3, DD-G-Q05-03)
  // standing: the turn time is the longer of the 25 s floor and the time the peak far-end speed allows
  const rec0 = { x: 0, z: 0, path: null, act: 'stand', head: 0, headFrom: 0, actT: 0, turnS: 25 };
  const n0 = stage._step(rec0, { type: 'activity', unit: id, t: 100, activity: 'march', head: Math.PI });
  assert.ok(n0.turnS >= 25 && (Math.abs(n0.turnS - Math.min(MAX_TURN_S, Math.max(25, Math.PI * ext / WHEEL_FLANK_MS, 1.5 * Math.PI * ext / FOOT))) < 1e-6), 'standing turn ' + n0.turnS);
  if (n0.turnS < MAX_TURN_S) assert.ok(peak(n0, 0, Math.PI) <= FOOT + 1e-9);
  // marching at 2.0 m/s: the unit's own speed counts (the far end moves at sqrt(v^2 + (omega r)^2))
  const path = { t: [0, 600], x: [0, 1200], z: [0, 0], s: [1, 1] }, rec1 = { ...rec0, path };
  const n1 = stage._step(rec1, { type: 'activity', unit: id, t: 100, activity: 'march', head: Math.PI / 2 });
  assert.ok(n1.turnS >= 25, 'turn time ' + n1.turnS);
  if (n1.turnS < MAX_TURN_S) assert.ok(peak(n1, 2.0, Math.PI / 2) <= FOOT + 1e-9, 'moving turn far end ' + peak(n1, 2.0, Math.PI / 2));
  // a turn dated at the very start of a leg (the activity event comes before the path event of that instant) takes the speed of the leg from the stage's own look at the unit's legs
  let nHint = 0; for (let k = 0; k < L.units.length; k++) for (const e of stage.track[k] || []) if (e.type === 'activity' && e.vHint) { nHint++; const r = stage._step({ ...rec0, head: 0, headFrom: 0 }, { ...e, head: 2 }); if (r.turnS < MAX_TURN_S) assert.ok(Math.hypot(e.vHint, 1.5 * 2 / r.turnS * Math.max(stage.turnR[k], 0)) <= FOOT + 1e-6, `${L.units[k].id} turn at ${e.t} with leg speed ${e.vHint}`); }
  assert.ok(nHint > 100, 'the turns that coincide with a leg are found: ' + nHint);
});
test('src/*-host.mjs modules: both exist and export init / update / dispose', async () => {
  for (const f of ['fx-host.mjs', 'audio-host.mjs']) { assert.ok(fs.existsSync(path.join(BT, 'app/src', f)), f); const src = fs.readFileSync(path.join(BT, 'app/src', f), 'utf8'); for (const n of ['init', 'update', 'dispose']) assert.match(src, new RegExp('export (async )?function ' + n + '\\b'), f + ' ' + n); }
});
