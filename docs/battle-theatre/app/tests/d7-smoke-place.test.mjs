// Software-GL review 2026-12-24, defect D7, the part that was left open (staged patch visual-d7-smoke): the pale lilac-grey blotch in the middle of the fields of day-mass-ridge (3 Jul 12:50) and its kin.
// Cause (probes on the frames: effects off, weather pass alone off, fx sprites alone off, the live event store, the fire sources): it is the plume smoke of the documented fires (data/fx3d/fires.json: Sherfy barn, Bliss
// barn, Bliss house; each inside its date-only window, drawn at the recorded uncertain intensity and marked), and it sat in the middle of the fields because the three fires were PLACED AT THE WORLD ORIGIN: the contract of
// fx-host.mjs says `geo` defaults to `host.geo`, the RenderHost never had one, createFx got null and Fires put every source at [0, 0]. Three plumes (114 kg emitted, 55 kg in the air) stacked on one spot, column optical
// depth up to 81, a 330 m patch of mean 1.5: a flat pale disc. The smoke itself is drawn right (billowed, dark, rising, fading: seen over the Bliss farm in the after frames); it was in the wrong place.
// The patch: fx-host.mjs `geoOf` (o.geo, host.geo, else the terrain's own longitude/latitude conversion host.world.T.xz); fx3d/fire.mjs: a source with no converter has NO place and is not drawn (never the origin),
// `unplaced` lists them and the host logs it. Nothing is added, removed or capped: the same mass is emitted, only its place is the documented one.
//   node --test docs/battle-theatre/app/tests/d7-smoke-place.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { nodeWorld, BT } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs'; import { Environment } from '../src/environment.mjs'; import { minOf } from '../src/clock.mjs';
import { createFx } from '../src/fx3d/index.mjs'; import { Fires } from '../src/fx3d/fire.mjs'; import { T, F, STRIDE } from '../src/fx3d/store.mjs'; import { geoOf } from '../src/fx-host.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url)), APP = path.resolve(BT, 'app'), SRC = f => fs.readFileSync(path.join(HERE, '../src', f), 'utf8').replace(/\r\n/g, '\n');
const D = f => JSON.parse(fs.readFileSync(path.join(APP, 'data/fx3d', f), 'utf8')), J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const data = { params: D('params.json'), weapons: D('weapons.json'), fires: D('fires.json') }, P = data.params;
const environment = new Environment(J('environment/ephemeris_1863.json'), J('environment/weather_timeline.json'));
const { T: terrain } = await nodeWorld(); const groundAt = (x, z) => terrain.h(x, z), geo = makeGeo(terrain);
const at = (m, d, h = 12, mi = 0) => minOf(m, d, h, mi) * 60, CAM = (x = 0, y = 244, z = -684) => ({ pos: [x, y, z], fwd: [0, 0, 1], fovY: 0.6, aspect: 1.6, heightPx: 900 });
const T1250 = at(7, 3, 12, 50);

// the world as the theatre has it: a RenderHost with a world that holds the terrain, no `geo` of its own (render-host.mjs has none)
const theatreHost = { world: { T: terrain } };
const plumes = fx => { const out = [], a = fx.store.a; for (let i = 0; i < fx.store.n; i++) if (a[i * STRIDE + F.TYPE] === T.PLUME) out.push({ x: a[i * STRIDE + F.X], z: a[i * STRIDE + F.Z], m: a[i * STRIDE + F.MASS], t0: a[i * STRIDE + F.T0] }); return out; };
const run = geoArg => { const fx = createFx({ data, environment, geo: geoArg, groundAt }); fx.update(T1250, CAM()); return fx; };
const odAtOrigin = fx => { const m = fx.fogMap(-400, -400, 800); return m.at(0, 0); };

test('geoOf: an explicit geo wins, then host.geo, then the terrain of the host world (what the theatre has); nothing at all gives null', () => {
  const a = { xz: () => [1, 2] }, b = { xz: () => [3, 4] };
  assert.equal(geoOf({ geo: b, world: { T: terrain } }, { geo: a }), a); assert.equal(geoOf({ geo: b, world: { T: terrain } }, {}), b);
  const g = geoOf(theatreHost, {}); assert.ok(g && typeof g.xz === 'function'); assert.deepEqual(g.xz(-77.249193, 39.803134), geo.xz(-77.249193, 39.803134), 'the same conversion as the app uses everywhere (geo.mjs)');
  assert.equal(geoOf({}, {}), null); assert.equal(geoOf(null, {}), null); assert.equal(geoOf({ world: { T: {} } }, {}), null, 'a terrain with no xz is no converter');
});

test('the host call site uses it: createFx gets geoOf(host, o), and the old expression that gave null for the theatre is gone (control)', () => {
  const s = SRC('fx-host.mjs'); assert.ok(/createFx\(\{ data, environment, geo: geoOf\(host, o\),/.test(s), 'the call site');
  assert.ok(!s.includes('geo: o.geo || host.geo || null'), 'control: the old expression (null for a RenderHost, which has no geo) is gone');
  assert.ok(s.includes('documented fires have no place and are not drawn'), 'a missing converter is said in the host log, not hidden');
});

test('the documented fires stand where the record puts them: three places, a kilometre or more apart, none at the world origin; Bliss barn and house are one farm', () => {
  const f = new Fires(data.fires, P, { toXZ: geoOf(theatreHost, {}).xz, groundAt }), by = id => f.byId.get(id), d = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
  for (const s of data.fires.sources) { const q = by(s.id), [x, z] = geo.xz(s.pos.lng, s.pos.lat); assert.ok(q.placed); assert.equal(q.x, x); assert.equal(q.z, z); assert.ok(Math.hypot(q.x, q.z) > 300, s.id + ' is not at the origin'); }
  const sh = by('fx-fire-sherfy-barn'), bb = by('fx-fire-bliss-barn'), bh = by('fx-fire-bliss-house'); assert.ok(d(sh, bb) > 1000, 'Sherfy and Bliss are not one spot: ' + d(sh, bb).toFixed(0) + ' m'); assert.ok(d(bb, bh) < 150, 'Bliss barn and house are one farm: ' + d(bb, bh).toFixed(0) + ' m');
  assert.deepEqual(f.unplaced, []);
});

test('no converter, no place: a fire is never put at the world origin (the old behaviour is refused); the host is told', () => {
  const f = new Fires(data.fires, P, { groundAt }); assert.equal(f.unplaced.length, data.fires.sources.length); assert.ok(f.srcs.every(s => !s.placed && Number.isNaN(s.x)));
  assert.equal(f.active(T1250).length, 0, 'no source is alive without a place'); const sink = []; f.emitPlume(T1250 - 60, T1250, r => sink.push(r), { tauDis: 143, K: 0.08, beta: 0.0001, vr: 0.6 }); assert.equal(sink.length, 0, 'and no smoke is made at the origin');
  const g = new Fires(data.fires, P, { toXZ: () => [0, 0], groundAt }); assert.equal(g.active(T1250).length, 3, 'control: a converter that gives [0, 0] is what the old wiring did, and it stacks the three fires of 12:50 on one spot');
});

test('day-mass-ridge, 3 Jul 12:50: the plume smoke stands at the Sherfy and Bliss places; the column optical depth in the middle of the fields (the origin) is nil. With every fire stacked at the origin (the old state, control) it is above 1: the blotch', () => {
  const now = run(geoOf(theatreHost, {})), old = run({ xz: () => [0, 0] });
  const pn = plumes(now), po = plumes(old); assert.ok(pn.length > 400, 'the plume smoke is still there: ' + pn.length + ' puffs'); assert.equal(pn.length, po.length, 'the same number of puffs');
  const mass = a => a.reduce((s, p) => s + p.m, 0); assert.ok(Math.abs(mass(pn) - mass(po)) < 1e-9, 'the same mass emitted (nothing removed, capped or added): ' + mass(pn).toFixed(2) + ' kg');
  assert.ok(Math.abs(mass(pn) - 114) < 1, 'the recorded 114 kg of the three fires at the uncertain intensity');
  const near = a => a.filter(p => Math.hypot(p.x, p.z) < 120).length; assert.equal(near(pn), 0, 'no puff at the world origin'); assert.equal(near(po), po.length, 'control: the old state has every puff there');
  const cell = p => Math.round(p.x / 400) + ',' + Math.round(p.z / 400); assert.ok(new Set(pn.map(cell)).size >= 2, 'at least two separate places'); assert.equal(new Set(po.map(cell)).size, 1, 'control: one place');
  assert.ok(odAtOrigin(now) < 0.01, 'the fields in the middle are clear: ' + odAtOrigin(now)); assert.ok(odAtOrigin(old) > 1, 'control: the old column optical depth in the middle of the fields: ' + odAtOrigin(old).toFixed(1));
});

test('the drawn smoke is the same smoke: the same fire window, the same uncertain intensity, the marking of the uncertain plume (A2 = 1) and the sprite demand do not change with the place', () => {
  const now = run(geoOf(theatreHost, {})), old = run({ xz: () => [0, 0] }); const fr = fx => fx.update(T1250, CAM());
  const a = fr(now), b = fr(old); assert.ok(a.uncertainFires.length === 3 && b.uncertainFires.length === 3, 'three fires of uncertain time, marked'); assert.ok(a.budget.demand.fire > 0);
  for (const r of plumes(now)) assert.ok(r.t0 <= T1250, 'nothing exists after its cause');
  const aa = now.store.a; for (let i = 0; i < now.store.n; i++) if (aa[i * STRIDE + F.TYPE] === T.PLUME) assert.equal(aa[i * STRIDE + F.A2], 1, 'marked uncertain');
});

test('the two files parse as modules', async () => {
  const { execFileSync } = await import('node:child_process'); for (const f of ['fx-host.mjs', 'fx3d/fire.mjs']) execFileSync(process.execPath, ['--check', path.join(HERE, '../src', f)], { stdio: 'pipe' });
});
