// The infantry fire record in the layer and the crowd (DEC-INFFIRE-2..4): an `infantry_fire` activity ('fire') for a regiment only inside a documented window and inside the unit's presence, at a plausible-procedural pace
// inside the manuals' three rounds a minute, capped by the cartridge stock, feeding the same fire events that make the smoke and the delayed report; no fire without a window; conflicts selectable with no default.
// Red first: each test failed before src/history/real.mjs, src/history/fire-windows.mjs and src/crowd/anim.mjs read app/data/infantry-fire-record.json.
//   node --test docs/battle-theatre/app/tests/infantry-fire-layer.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { nodeWorld, BT } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs';
import { Stage } from '../src/stage.mjs';
import { CrowdAnim } from '../src/crowd/anim.mjs';

const J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const REC = J('app/data/infantry-fire-record.json'), skeleton = J('app/data/figures3d/skeleton.json'), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T);
const DAWN = m => m + 4 * 60 + 3, D = d => (30 + d - 1) * 1440;
const mk = async (over = {}) => { const raw = { ...loadRawFromDisk(), ...over }, L = createRealHistory({ raw, T: TM, helpers: { civilDawn: DAWN } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo }); stage.loadScenario({ id: 'pdf-recommended', choices: over.choices || {}, optionText: {} }); return { raw, L, world, stage }; };
const base = await mk();
const FIRE5 = 'us-3c-1d-trobriand-5mi', W5 = REC.windows.find(w => w.units.includes(FIRE5)), inf = base.L.units.filter(u => u.arm === 'infantry');

test('the layer carries the record and resolves its windows through the rule of the guns', () => {
  assert.equal(base.L.infantryRecord.schema, 'infantry-fire-record-1'); const ws = base.L.infantryFireWindows({});
  assert.equal(ws.length, REC.windows.length, 'no conflict in the record: every window is read as printed'); assert.ok(ws.every(w => w.view === 'printed'));
});

test('a regiment with a window fires (activity fire) from its start to its end, with the tier and the window named; the 5th Michigan at 16:30 on 2 July, to 18:30', () => {
  const ev = base.L.events({}).filter(e => e.unit === FIRE5 && e.type === 'activity'), f = ev.find(e => e.activity === 'fire');
  assert.ok(f, 'a fire event'); assert.equal(f.t, W5.from_min); assert.equal(f.tier, W5.start_tier); assert.deepEqual(f.sources, ['OR27-INF']); assert.equal(f.window, W5.id);
  const s = ev.find(e => e.activity === 'stand' && e.t === W5.to_min); assert.ok(s, 'it stands again at the end'); assert.equal(s.tier, W5.end_tier); assert.equal(f.t, D(2) + 16 * 60 + 30); assert.equal(s.t, D(2) + 18 * 60 + 30);
  assert.ok(base.L.sources['OR27-INF'] && !base.L.sources['OR27-INF'].weak, 'the source is registered: a report of the Official Records');
});

test('NEGATIVES: no fire without a window; none outside it; none before the unit has entered; none after it has left; a unit with no window shows the gap', () => {
  const ws = base.L.infantryFireWindows({}), ev = base.L.events({}), enter = new Map(), leave = new Map(); let n = 0;
  for (const e of ev) { if (e.type === 'enter') enter.set(e.unit, e.t); if (e.type === 'leave') leave.set(e.unit, e.t); }
  for (const e of ev) {
    if (e.type !== 'activity' || e.activity !== 'fire') continue; const u = base.L.units.find(x => x.id === e.unit); if (u.arm !== 'infantry') continue; n++;
    const w = ws.find(x => x.units.includes(e.unit) && e.t >= x.from_min && e.t <= x.to_min); assert.ok(w, `${e.unit} fires at ${e.t} outside every window`); assert.ok(e.t >= enter.get(e.unit), `${e.unit} fires before it entered`); assert.ok(!leave.has(e.unit) || e.t < leave.get(e.unit));
  }
  assert.ok(n >= 8, 'units play their windows: ' + n); const windowed = new Set(ws.flatMap(w => w.units));
  for (const u of inf) if (!windowed.has(u.id)) assert.ok(!ev.some(e => e.unit === u.id && e.type === 'activity' && e.activity === 'fire'), `${u.id} has no window and fires`);
  const g = REC.gaps.find(x => x.unit === 'us-1c-1d-meredith-24mi'); assert.ok(g && g.why && g.reports_read.length >= 1, 'the 24th Michigan is a registered gap with the report read'); assert.equal(typeof base.L.infantryGapOf, 'function'); assert.equal(base.L.infantryGapOf('us-1c-1d-meredith-24mi').unit, 'us-1c-1d-meredith-24mi'); assert.equal(base.L.infantryGapOf(FIRE5), null);
});

test('NEGATIVE: a window before the unit has arrived plays nothing and says so (arrival is a march, not a spawn)', async () => {
  const rec = { schema: 'infantry-fire-record-1', play: REC.play, conflicts: [], windows: [{ id: 'IW-T', units: [FIRE5], scope: 'regiment', day: 1, from_min: D(1) + 5 * 60, to_min: D(1) + 6 * 60, from_rule: null, duration_min: null, conflict: null, alt: null, tier: 'documented', start_tier: 'documented', end_tier: 'documented', partial: null, fire_mode: null, sources: [] }], gaps: [], events: [] };
  const { L } = await mk({ infantryRecord: rec }), rep = {}; const ev = L.both({}).events; L.report({}); void rep;
  assert.ok(!ev.some(e => e.unit === FIRE5 && e.activity === 'fire'), 'the unit enters at 20:00 on 1 July'); assert.ok(L.report({}).activity_notes.some(n => n.unit === FIRE5 && n.activity === 'IW-T' && /before the unit enters/.test(n.skipped)));
});

test('conflicts: two reports, two windows; a choice selects one, an unset choice is the rule view (latest start, earliest end) and no report is the default', async () => {
  const mkw = (alt, a, b) => ({ id: 'IW-T-' + alt, units: [FIRE5], scope: 'regiment', day: 2, from_min: D(2) + a, to_min: D(2) + b, from_rule: null, duration_min: null, conflict: 'CF-INF-T', alt, tier: 'documented', start_tier: 'documented', end_tier: 'documented', partial: null, fire_mode: null, sources: [] });
  const rec = { schema: 'infantry-fire-record-1', play: REC.play, conflicts: [{ id: 'CF-INF-T', rule: 'range_end', candidates: [{ key: 'ra', label: 'A' }, { key: 'rb', label: 'B' }] }], windows: [mkw('ra', 16 * 60 + 30, 19 * 60), mkw('rb', 17 * 60, 18 * 60)], gaps: [], events: [] };
  const fireAt = async ch => { const { L } = await mk({ infantryRecord: rec, choices: ch }); return L.events({ choices: ch }).find(e => e.unit === FIRE5 && e.activity === 'fire'); };
  assert.equal((await fireAt({ 'CF-INF-T': 'ra' })).t, D(2) + 990); assert.equal((await fireAt({ 'CF-INF-T': 'rb' })).t, D(2) + 1020); const unset = await fireAt({});
  assert.equal(unset.t, D(2) + 1020, 'the rule view: not earlier than any report, not later than any report ends'); const { L } = await mk({ infantryRecord: rec }); assert.equal(L.infantryFireWindows({})[0].view, 'rule'); assert.ok(L.meta.linkedConflicts.includes('CF-INF-T'));
});

test('the crowd: the plan of the 5th Michigan is at will, 20 to 30 s a round (inside the manuals\' three a minute), capped by the 40 rounds of the box over the whole window, plausible-procedural, one man one figure, shots only inside the window', async () => {
  const D0 = new CrowdAnim({ skeleton, world: base.world, layer: base.L, stage: base.stage }), ui = base.L.units.findIndex(u => u.id === FIRE5), plans = D0._segsOf(ui).filter(s => s.activity === 'fire' && s.plan).map(s => s.plan);
  assert.ok(plans.length >= 1, 'a fire segment with a plan'); const p = plans[0]; assert.equal(p.startS, W5.from_min * 60); assert.ok(plans.every(q => q.startS >= W5.from_min * 60 && q.endS <= W5.to_min * 60 + 1e-6), 'every stretch inside the window');
  for (const q of plans) { assert.equal(q.mode, 'at_will'); assert.equal(q.cycleMin, 20); assert.equal(q.cycleMax, 30); assert.equal(q.tier, 'plausible-procedural'); assert.equal(q.weapon, 'long_arm'); assert.equal(q.n, base.world.units[ui].count); assert.match(q.basis, /Casey|Hardee|manual/i); assert.match(q.stockBasis, /cartridge box|40/); }
  assert.equal(p.maxShots, 40); assert.equal(p.n, base.L.units[ui].strength.drawn, 'one soldier, one figure');
  const per = new Array(p.n).fill(0), last = new Array(p.n).fill(-1e9); let minGap = 1e9, out = 0;
  for (const q of plans) q.shotsBetween(0, 1e9, (i, t) => { per[i]++; minGap = Math.min(minGap, t - last[i]); last[i] = t; if (t < W5.from_min * 60 || t > W5.to_min * 60) out++; });
  assert.equal(out, 0, 'no shot outside the window'); assert.ok(Math.max(...per) <= 40, 'no man fires more than the box holds, across the stretches: ' + Math.max(...per)); assert.ok(Math.max(...per) > 20, 'a two hour window spends the stock'); assert.ok(minGap >= 20 - 1e-6, 'no man faster than three a minute: ' + minGap);
  for (const q of plans) for (let s = q.startS; s < q.endS; s += 60) { const c = new Array(p.n).fill(0); q.shotsBetween(s, s + 60, (i) => { c[i]++; }); assert.ok(Math.max(...c) <= 3, 'three a minute at most in any minute'); }
});

test('the crowd: a documented expenditure per man (the 111th Pennsylvania, 160 to the man) is the cap of its window; a Confederate box is the lower figure of its range; a printed volley is a volley', async () => {
  const D0 = new CrowdAnim({ skeleton, world: base.world, layer: base.L, stage: base.stage }), ui = base.L.units.findIndex(u => u.id === 'us-12c-2d-kane-111pa'), seg = D0._segsOf(ui).find(s => s.activity === 'fire'); assert.ok(seg && seg.plan); assert.equal(seg.plan.maxShots, 160); assert.match(seg.plan.stockBasis, /160 rounds to the man/);
  const mkw = (id, u, mode) => ({ id, units: [u], scope: 'regiment', day: 2, from_min: D(2) + 17 * 60, to_min: D(2) + 17 * 60 + 5, from_rule: null, duration_min: null, conflict: null, alt: null, tier: 'documented', start_tier: 'documented', end_tier: 'documented', partial: null, fire_mode: mode, sources: [] });
  const cs = base.L.units.find(u => u.side === 'confederate' && u.arm === 'infantry' && u.render.status === 'moving' && /2nd SC/.test(u.name)), rec = { schema: 'infantry-fire-record-1', play: REC.play, conflicts: [], windows: [mkw('IW-CS', cs.id, null), mkw('IW-VOL', FIRE5, 'volley')], gaps: [], events: [], ammunition: [] };
  const w2 = await mk({ infantryRecord: rec }), D2 = new CrowdAnim({ skeleton, world: w2.world, layer: w2.L, stage: w2.stage }), a = D2._segsOf(w2.L.units.findIndex(u => u.id === cs.id)).find(s => s.activity === 'fire'), b = D2._segsOf(w2.L.units.findIndex(u => u.id === FIRE5)).find(s => s.activity === 'fire');
  assert.ok(a && b, 'both play'); assert.equal(a.plan.maxShots, 30); assert.equal(b.plan.mode, 'volley'); assert.match(b.plan.basis + b.plan.stockBasis, /volley/);
});

test('smoke and sound: the shots of the plan are fire events of the animation bus, the effects host draws smoke for them, and the report is delayed by distance / speed of sound', async () => {
  const { createFx } = await import('../src/fx3d/index.mjs'), { Environment } = await import('../src/environment.mjs'), Pl = await import('../src/audio3d/planner.mjs'), Ph = await import('../src/audio3d/physics.mjs');
  const FX = f => JSON.parse(fs.readFileSync(path.join(BT, 'app/data/fx3d', f), 'utf8')), fxData = { params: FX('params.json'), weapons: FX('weapons.json'), fires: FX('fires.json') }, env = new Environment(J('environment/ephemeris_1863.json'), J('environment/weather_timeline.json'));
  const D0 = new CrowdAnim({ skeleton, world: base.world, layer: base.L, stage: base.stage }), ui = base.L.units.findIndex(u => u.id === FIRE5), t0 = W5.from_min * 60 + 30, fires = [];
  D0.get(ui); D0.anim.bus.onFire((u, k, t, kind, pos) => fires.push({ u, k, t, kind, pos: [pos[0], pos[1], pos[2]] })); D0.stage.apply(W5.from_min + 1); D0.anim.advance(t0, t0 + 90);
  assert.ok(fires.length > 10, 'fire events: ' + fires.length); assert.ok(fires.every(f => f.kind === 'long_arm' && f.t >= t0 && f.t < t0 + 90));
  const fx = createFx({ data: fxData, environment: env, geo, groundAt: (x, z) => T.h(x, z) }); for (const f of fires) fx.onFire(f.u, f.k, f.t, 'm1861_springfield', f.pos, [0, 0, 1], {});
  assert.ok(fx.store.n > 0, 'smoke sprites exist for the shots');
  const pl = Pl.createPlanner({ atmosphere: Ph.makeAtmosphere({ tC: 26, RH: 60, pKpa: 99.3 }), listener: { pos: [fires[0].pos[0] + 900, 2, fires[0].pos[2]] } }), plan = pl.planEvent({ type: 'fire', id: 1, t: fires[0].t, weapon: 'm1861_springfield', x: fires[0].pos[0], y: fires[0].pos[1], z: fires[0].pos[2] });
  assert.ok(Math.abs(plan.delay - plan.distance / pl.atmosphere.c) < 0.02, `delay ${plan.delay} = ${plan.distance} / ${pl.atmosphere.c}`); assert.ok(plan.delay > 2.5, 'about 900 m: the report comes ~2.6 s late');
});

test('the card: every playable window of a drawn regiment is marked with its tier on the activity event, so that the product shows what is not documented (Q23)', () => {
  const ws = base.L.infantryFireWindows({}), ev = base.L.events({}).filter(e => e.type === 'activity' && e.activity === 'fire' && e.sources && e.sources.includes('OR27-INF'));
  assert.ok(ev.length >= 8); for (const e of ev) { assert.ok(['documented', 'inferred', 'plausible-procedural'].includes(e.tier), e.unit); const w = ws.find(x => x.id === e.window); assert.ok(w && w.units.includes(e.unit)); assert.equal(e.tier, w.start_tier); }
  assert.ok(ev.some(e => e.tier !== 'documented'), 'at least one window is not documented and says so');
});
