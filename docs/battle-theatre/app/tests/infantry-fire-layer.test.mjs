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

test('a window that starts at "daylight" starts at the civil dawn of the app and ends at its printed clock: the Third Wisconsin on 3 July, dawn to 11 a. m., the start inferred', () => {
  const W = REC.windows.find(w => w.units.includes('us-12c-1d-colgrove-3wi')), ev = base.L.events({}).filter(e => e.unit === W.units[0] && e.type === 'activity');
  assert.equal(W.from_rule, 'civil_dawn'); const f = ev.find(e => e.activity === 'fire'), s = ev.find(e => e.activity === 'stand' && e.window === W.id);
  assert.ok(f && s, 'fire and stand'); assert.equal(f.t, D(3) + 4 * 60 + 3, 'the civil dawn of 3 July from the helper'); assert.equal(s.t, D(3) + 11 * 60); assert.equal(f.tier, 'inferred'); assert.notEqual(f.tier, 'documented');
  const { L } = base; const noDawn = createRealHistory({ raw: loadRawFromDisk(), T: TM, helpers: {} }); assert.ok(!noDawn.events({}).some(e => e.unit === W.units[0] && e.activity === 'fire'), 'with no civil dawn the window is not placed and no clock is invented'); void L;
});

test('a march of the layer inside a window interrupts the fire and the unit fires again where it stands to the end of the window (the 5th Michigan marches 17:15 to 17:30)', () => {
  const ev = base.L.events({}).filter(e => e.unit === FIRE5 && e.type === 'activity' && e.window === W5.id), fires = ev.filter(e => e.activity === 'fire');
  assert.ok(fires.length >= 2 && fires.some(e => e.resumed), 'fire is resumed after the march'); assert.ok(fires.every(e => e.t >= W5.from_min && e.t < W5.to_min)); assert.ok(fires.filter(e => e.resumed).every(e => e.tier === W5.start_tier));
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
  for (const q of plans) { assert.equal(q.mode, 'at_will'); assert.ok(q.cycleMin >= 20 && Math.abs(q.cycleMax / q.cycleMin - 1.5) < 1e-9, 'the manuals\' 20 to 30 s, slowed by the spread, never quickened'); assert.equal(q.tier, 'plausible-procedural'); assert.equal(q.weapon, 'long_arm'); assert.equal(q.n, base.world.units[ui].count); assert.match(q.basis, /Casey|Hardee|manual/i); assert.match(q.stockBasis, /cartridge box|40/); }
  assert.equal(p.maxShots, 40); assert.equal(p.n, base.L.units[ui].strength.drawn, 'one soldier, one figure');
  const per = new Array(p.n).fill(0), last = new Array(p.n).fill(-1e9); let minGap = 1e9, out = 0;
  for (const q of plans) q.shotsBetween(0, 1e9, (i, t) => { per[i]++; minGap = Math.min(minGap, t - last[i]); last[i] = t; if (t < W5.from_min * 60 || t > W5.to_min * 60) out++; });
  assert.equal(out, 0, 'no shot outside the window'); assert.ok(Math.max(...per) <= 40, 'no man fires more than the box holds, across the stretches: ' + Math.max(...per)); assert.ok(Math.max(...per) > 20 && Math.max(...per) <= 40, 'a two hour window spends most of the stock'); assert.ok(plans[0].cycleMin > 100, 'the 40 rounds are spread over the two hours: ' + plans[0].cycleMin); const lastShot = Math.max(...last); assert.ok(lastShot > W5.to_min * 60 - 1500, 'the men are still firing in the last 25 minutes of the window: they do not stand idle while the report has the fire go on'); assert.ok(minGap >= 20 - 1e-6, 'no man faster than three a minute: ' + minGap);
  for (const q of plans) for (let s = q.startS; s < q.endS; s += 60) { const c = new Array(p.n).fill(0); q.shotsBetween(s, s + 60, (i) => { c[i]++; }); assert.ok(Math.max(...c) <= 3, 'three a minute at most in any minute'); }
});

test('the crowd: a documented expenditure per man (the 111th Pennsylvania, 160 to the man) is the cap of its window; a Confederate box is the lower figure of its range; a printed volley is a volley', async () => {
  const D0 = new CrowdAnim({ skeleton, world: base.world, layer: base.L, stage: base.stage }), ui = base.L.units.findIndex(u => u.id === 'us-12c-2d-kane-111pa'), seg = D0._segsOf(ui).find(s => s.activity === 'fire'); assert.ok(seg && seg.plan); assert.equal(seg.plan.maxShots, 160); assert.match(seg.plan.stockBasis, /160 rounds to the man/);
  const mkw = (id, u, mode) => ({ id, units: [u], scope: 'regiment', day: 2, from_min: D(2) + 17 * 60, to_min: D(2) + 17 * 60 + 5, from_rule: null, duration_min: null, conflict: null, alt: null, tier: 'documented', start_tier: 'documented', end_tier: 'documented', partial: null, fire_mode: mode, sources: [] });
  const cs = base.L.units.find(u => u.side === 'confederate' && u.arm === 'infantry' && u.render.status === 'moving' && /2nd SC/.test(u.name)), rec = { schema: 'infantry-fire-record-1', play: REC.play, conflicts: [], windows: [mkw('IW-CS', cs.id, null), mkw('IW-VOL', FIRE5, 'volley')], gaps: [], events: [], ammunition: [] };
  const w2 = await mk({ infantryRecord: rec }), D2 = new CrowdAnim({ skeleton, world: w2.world, layer: w2.L, stage: w2.stage }), a = D2._segsOf(w2.L.units.findIndex(u => u.id === cs.id)).find(s => s.activity === 'fire'), b = D2._segsOf(w2.L.units.findIndex(u => u.id === FIRE5)).find(s => s.activity === 'fire');
  assert.ok(a && b, 'both play'); assert.ok(a.plan.cycleMin >= 20 && b.plan.cycleMin >= 20, 'a short window never quickens the pace above the manuals\' three a minute'); assert.equal(a.plan.maxShots, 30); assert.equal(b.plan.mode, 'volley'); assert.match(b.plan.basis + b.plan.stockBasis, /volley/);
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

// ---- constructed windows: the presence rules and the clause rule (the real record has no window that meets them)
const synth = (id, unit, day, a, b) => ({ id, units: [unit], scope: 'regiment', day, from_min: D(day) + a, to_min: D(day) + b, from_rule: null, duration_min: null, conflict: null, alt: null, tier: 'documented', start_tier: 'documented', end_tier: 'documented', partial: null, fire_mode: null, sources: [] });
const synthRec = ws => ({ schema: 'infantry-fire-record-1', play: REC.play, conflicts: [], windows: ws, gaps: [], events: [], ammunition: [] });

test('NEGATIVE: a window that begins after the unit has left plays nothing and says so', async () => {
  const leave = base.L.events({}).find(e => e.type === 'leave' && e.unit === 'us-5c-2d-day-14us'); assert.ok(leave, 'the 14th US leaves the map');
  const a = Math.ceil(leave.t - D(5)) + 10, w = synth('IW-LEFT', 'us-5c-2d-day-14us', 5, a, a + 50), { L } = await mk({ infantryRecord: synthRec([w]) });
  assert.ok(!L.events({}).some(e => e.unit === w.units[0] && e.activity === 'fire'), 'no fire after the unit has left'); assert.ok(L.report({}).activity_notes.some(n => n.unit === w.units[0] && n.activity === 'IW-LEFT' && /after the unit has left/.test(n.skipped)));
});

test('a window that begins while the unit marches waits for the march to end (the 5th Michigan marches 15:56 to 16:30)', async () => {
  const { L } = await mk({ infantryRecord: synthRec([synth('IW-MARCH', FIRE5, 2, 16 * 60 + 10, 17 * 60)]) }), f = L.events({}).find(e => e.unit === FIRE5 && e.type === 'activity' && e.activity === 'fire');
  assert.ok(f); assert.equal(f.t, D(2) + 16 * 60 + 30, 'at the end of the march, not at the printed start inside it');
});

test('a placement clause inside a documented window does not play over the fire (the 6th Wisconsin builds works at 19:32 on 1 July by a clause)', async () => {
  const ID = 'us-1c-1d-meredith-6wi', clause = base.L.placement.activitiesOf(ID).find(a => a.activity === 'build_works'); assert.ok(clause, 'the unit has a build_works clause');
  const plain = base.L.events({}).filter(e => e.unit === ID && e.type === 'activity' && e.activity === 'build_works'); assert.ok(plain.length >= 1, 'the clause plays when no window holds it');
  const { L } = await mk({ infantryRecord: synthRec([synth('IW-CL', ID, 1, 19 * 60, 20 * 60 + 30)]) });
  assert.ok(!L.events({}).some(e => e.unit === ID && e.type === 'activity' && e.activity === 'build_works'), 'the window decides'); assert.ok(L.report({}).activity_notes.some(n => n.unit === ID && n.activity === clause.id && /inside a documented fire window/.test(n.skipped)));
});
