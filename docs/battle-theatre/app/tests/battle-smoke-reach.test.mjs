// Cinema round 16, "does the fire of the batteries and the infantry reach the effects pass as smoke" (staged patch visual-battle-smoke, DEC-CIN16-VISUAL-10 to 13): the wiring from the history layer to the effect store.
// The chain is: history layer (fire windows, rounds) -> stage segments -> crowd driver (a FirePlan per serving piece or firing unit, capped at the documented rounds) -> anim3d AnimSystem.advance -> bus 'fire' -> fx3d onFire
// (gun cloud and ring, musket puff or battle fog, flash) -> store. Every link but one was in place. The one: the crowd driver builds the animators a few at a time (crowd.mjs _ensureAnimators, 6 ms a frame, in unit
// order, the batteries' crews last) and the seek's replay (fx-host.mjs _replay: the 300 s before the clock) advances only the animators that exist at that frame. A unit whose animator came later never had its 300 s
// replayed: the smoke of a battery at a given minute was missing for good, and WHICH units were missing depended on the speed of the machine (3 Jul 13:12: 480 plume events with the 29th Ohio's animator late,
// 594 with it built: the observation of the D7 lane that "the store held only the plumes"). The patch: AnimSystem.advance takes `only` (the animators to run), FxHost notes the animators it has fed and, the frame
// a new one appears, replays the 300 s before the last frame for it alone (other subscribers of the bus, sound among them, hear nothing of it).
//   node --test docs/battle-theatre/app/tests/battle-smoke-reach.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { nodeWorld, BT } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs'; import { Environment } from '../src/environment.mjs'; import { minOf } from '../src/clock.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs'; import { createRealHistory } from '../src/history/real.mjs'; import { worldFromUnits } from '../src/world-from-units.mjs'; import { Stage } from '../src/stage.mjs'; import { CrowdAnim } from '../src/crowd/anim.mjs';
import { AnimSystem, FirePlan } from '../src/anim3d/index.mjs'; import { FxHost } from '../src/fx-host.mjs'; import { REPLAY_S } from '../src/fx3d/index.mjs'; import { F, STRIDE, TYPE_NAME } from '../src/fx3d/store.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url)), APP = path.resolve(BT, 'app'), SRC = f => fs.readFileSync(path.join(HERE, '../src', f), 'utf8').replace(/\r\n/g, '\n');
const D = f => JSON.parse(fs.readFileSync(path.join(APP, 'data/fx3d', f), 'utf8')), J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const data = { params: D('params.json'), weapons: D('weapons.json'), fires: D('fires.json') };
const environment = new Environment(J('environment/ephemeris_1863.json'), J('environment/weather_timeline.json'));
const skeleton = JSON.parse(fs.readFileSync(path.join(APP, 'data/figures3d/skeleton.json'), 'utf8'));
const N = 200;

// ------------------------------------------------------------------------------------------------ a small anim system: two firing regiments, 200 men each, firing from 0 to 1,000 s
const mkAnim = ids => { const A = new AnimSystem({ skeleton }); A.setPlacement((uid, k, t, o) => { o.x = uid === 'U-A' ? 0 : 400; o.y = 0; o.z = k * 0.5; o.yaw = 0; return true; }); for (const id of ids) addUnit(A, id); return A; };
function addUnit(A, id) {
  A.addUnit({ unitId: id, n: N, arm: 'infantry', variation: k => (k * 0.6180339887) % 1 });
  const plan = FirePlan.create({ unitId: id, n: N, seed: 7, mode: 'at_will', startS: 0, endS: 1000, cycleS: { min: 20, max: 30 }, files: N / 2, ranks: 2 }); plan.weaponId = 'm1861_springfield'; plan.weaponKind = 'long_arm'; plan.round = 'ball';
  A.setSegments(id, [{ t0: -10, activity: 'stand' }, { t0: 0, activity: 'fire', plan }]);
}
const hostOpts = (A, o = {}) => ({ environment, data, anim: A, groundAt: () => 0, geo: { xz: () => [0, 0] }, choices: {}, ...o });
const mkHost = async (A, o) => FxHost.create({}, hostOpts(A, o));
const CAM = { x: 200, y: 50, z: 800, fov: 0.6, fwd: [0, 0, -1] };            // 800 m from both: far small-arms fire goes to the battle fog
const T500 = 500;
// the host's first frame replays with no camera known (the camera reaches the effects at the end of an update): every host here has its first update at another time and then seeks, as the theatre's does after its first frames
const prime = async (A, o) => { const fh = await mkHost(A, o); fh.update({ tSec: 100, cam: CAM }); fh.update({ tSec: T500, cam: CAM }); fh.update({ tSec: T500, cam: CAM }); assert.equal(fh.statsOut.replays, 2); return fh; };
const events = fx => { const a = fx.store.a, out = []; for (let i = 0; i < fx.store.n; i++) { const o = i * STRIDE; out.push([a[o + F.T0], a[o + F.TYPE], a[o + F.X], a[o + F.Y], a[o + F.Z], a[o + F.MASS], a[o + F.SEED], a[o + F.CAUSE]].join(',')); } return out.sort(); };
const byType = fx => { const by = {}, a = fx.store.a; for (let i = 0; i < fx.store.n; i++) { const t = TYPE_NAME[a[i * STRIDE + F.TYPE]]; by[t] = (by[t] || 0) + 1; } return by; };
const mass = fx => { let m = 0; const a = fx.store.a; for (let i = 0; i < fx.store.n; i++) m += a[i * STRIDE + F.MASS]; return m; };

test('AnimSystem.advance(t0, t1, only): `only` runs just those animators; absent, every animator runs, as ever', () => {
  const A = mkAnim(['U-A', 'U-B']); const got = {}; A.bus.onFire(u => { got[u] = (got[u] || 0) + 1; });
  const nAll = A.advance(200, 300); assert.ok(got['U-A'] > 100 && got['U-B'] > 100, 'both regiments fire in 100 s: ' + JSON.stringify(got));
  const a0 = got['U-A'], b0 = got['U-B']; const onlyB = new Set([A.units.get('U-B')]); const nB = A.advance(200, 300, onlyB);
  assert.equal(got['U-A'], a0, 'A did not run'); assert.equal(got['U-B'], 2 * b0, 'B ran again, alone'); assert.ok(nB > 0 && nB < nAll, `${nB} events of B alone against ${nAll} of both`);
  const w = new WeakSet([A.units.get('U-A')]); A.advance(200, 300, w); assert.equal(got['U-A'], 2 * a0, 'a WeakSet works as well'); assert.equal(got['U-B'], 2 * b0);
  A.advance(200, 300); assert.equal(got['U-A'], 3 * a0); assert.equal(got['U-B'], 3 * b0, 'the default is every animator');
});

test('the old state (control): the seek replays the animators that exist at that frame; one built after it never has its 300 s replayed (catchUp: false is that behaviour)', async () => {
  const A = mkAnim(['U-A']), fh = await prime(A, { catchUp: false });
  const n0 = fh.fx.store.n; assert.ok(n0 > 10, 'U-A smokes: ' + n0); addUnit(A, 'U-B'); fh.update({ tSec: T500, cam: CAM }); fh.update({ tSec: T500, cam: CAM });
  assert.equal(fh.fx.store.n, n0, 'U-B is in the anim system and its shots of the 300 s before are nowhere in the store: the smoke of a battery depends on the order the animators were built in');
  assert.equal(fh.statsOut.catchUps, 0);
});

test('the patch: an animator built after the replay is caught up the frame it appears, and the store is what it would be had every animator existed at the seek (order of building does not matter)', async () => {
  const A = mkAnim(['U-A']), late = await prime(A); const n0 = late.fx.store.n;
  addUnit(A, 'U-B'); late.update({ tSec: T500, cam: CAM }); assert.equal(late.statsOut.catchUps, 1, 'one catch-up'); assert.ok(late.statsOut.catchUpEvents > 0); assert.ok(late.fx.store.n > n0 + 10, `${late.fx.store.n} against ${n0}`);
  late.update({ tSec: T500, cam: CAM }); assert.equal(late.statsOut.catchUps, 1, 'and once only');
  const A2 = mkAnim(['U-A', 'U-B']), whole = await prime(A2);
  assert.deepEqual(events(late.fx), events(whole.fx), 'the same events, the same masses, the same places and causes'); assert.ok(Math.abs(mass(late.fx) - mass(whole.fx)) < 1e-9);
  // and on from there: the live window after the catch-up gives each shot once, the same as the host that had both from the start
  for (const t of [505, 512, 530, 561]) { late.update({ tSec: t, cam: CAM }); whole.update({ tSec: t, cam: CAM }); }
  assert.deepEqual(events(late.fx), events(whole.fx), 'live frames after the catch-up: no shot twice, none missing'); assert.deepEqual(byType(late.fx), byType(whole.fx));
});

test('a catch-up reaches the effects only: another subscriber of the bus (sound) hears nothing of it, and the bus handlers are put back', async () => {
  const A = mkAnim(['U-A']), fh = await prime(A); let heard = 0; A.bus.onFire(() => { heard++; }); const hBefore = A.bus.h.fire.length;
  addUnit(A, 'U-B'); fh.update({ tSec: T500, cam: CAM }); assert.equal(fh.statsOut.catchUps, 1); assert.equal(heard, 0, 'a replay is not heard'); assert.equal(A.bus.h.fire.length, hBefore, 'handlers restored');
  fh.update({ tSec: 520, cam: CAM }); assert.ok(heard > 0, 'a live window is heard by every subscriber');
});

test('a seek still replays everybody once and notes them; a scenario reset (the crowd driver discards its animators and builds them again) clears the store and replays whole: nothing is fed twice', async () => {
  const A = mkAnim(['U-A', 'U-B']), fh = await prime(A); assert.equal(fh.statsOut.catchUps, 0, 'nothing to catch up after a replay of both');
  fh.update({ tSec: 900, cam: CAM }); fh.update({ tSec: 900, cam: CAM }); assert.equal(fh.statsOut.replays, 3); assert.equal(fh.statsOut.catchUps, 0);
  A.units.clear(); A.unitList.length = 0; addUnit(A, 'U-A'); addUnit(A, 'U-B');            // what CrowdAnim.reset() does and the driver then rebuilds
  const info = fh.update({ tSec: 900, cam: CAM }); assert.equal(info.driveState, 'replayed'); assert.equal(fh.statsOut.replays, 4, 'whole again'); assert.equal(fh.statsOut.catchUps, 0);
  const whole = await prime(mkAnim(['U-A', 'U-B'])); whole.update({ tSec: 900, cam: CAM }); whole.update({ tSec: 900, cam: CAM }); assert.deepEqual(events(fh.fx), events(whole.fx), 'every shot of the 300 s is in, once');
  A.units.clear(); A.unitList.length = 0; addUnit(A, 'U-A'); fh.update({ tSec: 900, cam: CAM }); addUnit(A, 'U-B'); fh.update({ tSec: 900, cam: CAM }); assert.equal(fh.statsOut.catchUps, 1, 'a reset that is rebuilt a unit at a time: replayed with what exists, the rest caught up');
  assert.deepEqual(events(fh.fx), events(whole.fx));
});

test('with the animators driven by the host (driveAnim false) nothing is caught up: the host that drives advance() handles its own replay', async () => {
  const A = mkAnim(['U-A']), fh = await mkHost(A, { driveAnim: false }); fh.update({ tSec: T500, cam: CAM }); addUnit(A, 'U-B'); fh.update({ tSec: T500, cam: CAM }); fh.update({ tSec: T500, cam: CAM }); assert.equal(fh.statsOut.catchUps, 0);
});

// ------------------------------------------------------------------------------------------------ the real layer: 3 Jul 13:12
// The two units the record has firing at that minute are the 29th Ohio (infantry window IW-12C-2D-CANDY-29OH-D3-1300, Culp's Hill) and the 3rd Pennsylvania Cavalry (dismounted); the batteries that were in action at 13:00 have
// no playable window (the windows that name them are `partial`, EG-GUN-03): the Third Day cannonade is, in this layer, the 29th Ohio's musketry and a dismounted regiment's.
test('real layer, 3 Jul 13:12: the 29th Ohio\'s musketry reaches the store whether its animator was built before the replay or after it (it came last in the D7 lane\'s run: plumes only)', async () => {
  const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T);
  const L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo }); stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} });
  const crowd = new CrowdAnim({ skeleton, world, layer: L, stage }), nL = L.units.length;
  const t = minOf(7, 3, 13, 12), tS = t * 60; stage.apply(t);
  const idx = id => L.units.findIndex(u => u.id === id), OHIO = idx('us-12c-2d-candy-29oh'), CAV = idx('us-cav-2d-mcintosh-3pa'), HALL = idx('us-2c-2d-hall-19ma'); assert.ok(OHIO >= 0 && CAV >= 0 && HALL >= 0);
  const others = []; for (let ui = 0; ui < nL && others.length < 12; ui++) if (stage.present[ui] === 1 && ui !== OHIO && ui !== CAV) others.push(ui);
  const cam = { x: stage.cx[HALL] + 120, y: 14, z: stage.cz[HALL] + 40, fov: 0.6, fwd: [0, 0, -1] };
  const opts = { environment, data, groundAt: (x, z) => T.h(x, z), geo, choices: {}, soldiers: world.count };
  // the host that has only `others` at the replay, then the two firing units come (the animators of one CrowdAnim cannot be taken away, so each host has a CrowdAnim of its own)
  const fresh = () => new CrowdAnim({ skeleton, world, layer: L, stage });
  const place = c => c.anim.setPlacement((id, k, t, out) => { const ui = c.byId.get(id), li = ui < nL ? ui : world.units[ui].parent; if (stage.present[li] !== 1) return false; out.x = stage.cx[li]; out.z = stage.cz[li]; out.y = T.h(out.x, out.z); out.yaw = stage.ch[li]; return true; });      // where the crowd has the unit now (crowd.mjs placement)
  const run = async (c, first, then, o = {}) => { place(c); for (const ui of first) c.get(ui); const fh = await FxHost.create({}, { ...opts, ...o, anim: c.anim }); fh.update({ tSec: tS - 3600, cam }); fh.update({ tSec: tS, cam }); fh.update({ tSec: tS, cam }); for (const ui of then) c.get(ui); fh.update({ tSec: tS, cam }); fh.update({ tSec: tS, cam }); return fh; };
  const late = await run(fresh(), others, [OHIO, CAV]), old = await run(fresh(), others, [OHIO, CAV], { catchUp: false }), whole = await run(fresh(), [...others, OHIO, CAV], []);
  const L1 = byType(late.fx), O1 = byType(old.fx), W1 = byType(whole.fx);
  assert.equal(O1.fog, undefined, 'the old behaviour: no battle fog, no musket puff: ' + JSON.stringify(O1)); assert.ok(O1.plume > 0, 'only the plumes of the fires: ' + JSON.stringify(O1));
  assert.ok((W1.fog || 0) > 50, 'with the animator in time the 29th Ohio, 1.4 km from the camera, is battle fog: ' + JSON.stringify(W1));
  assert.deepEqual(events(late.fx), events(whole.fx), "caught up = built in time"); assert.deepEqual(L1, W1);
  assert.ok(late.statsOut.catchUps >= 1 && late.statsOut.catchUpEvents > 0);
});

test('a catch-up leaves out march dust: a replay would pile 300 s of a column\'s dust at its present place (the crowd places a shot at the unit\'s place now), so the late animator brings its shots, falls and strikes, not its dust', async () => {
  const mkM = ids => { const A = mkAnim(ids.filter(i => i !== 'U-M')); if (ids.includes('U-M')) { A.addUnit({ unitId: 'U-M', n: N, arm: 'infantry', variation: k => (k * 0.6180339887) % 1 }); A.setSegments('U-M', [{ t0: -10, activity: 'march', speed: 1.304 }]); } return A; };
  const whole = await prime(mkM(['U-A', 'U-M'])), A = mkM(['U-A']), late = await prime(A); const a0 = A.units.size;
  A.addUnit({ unitId: 'U-M', n: N, arm: 'infantry', variation: k => (k * 0.6180339887) % 1 }); A.setSegments('U-M', [{ t0: -10, activity: 'march', speed: 1.304 }]); late.update({ tSec: T500, cam: CAM });
  assert.ok(a0 === 1 && late.statsOut.catchUps === 1); assert.ok((byType(whole.fx).dust || 0) > 50, 'a full replay of a marching column makes dust: ' + JSON.stringify(byType(whole.fx))); assert.equal(byType(late.fx).dust || 0, 0, 'the catch-up does not');
  const ex = fx => events(fx).filter(l => +l.split(',')[1] !== 10); assert.deepEqual(ex(late.fx), ex(whole.fx), 'everything else is the same');
});

test('source: the replay and the live window are the same call as before; the catch-up is behind a switch that defaults on; no clock, no randomness (the determinism lint reads this file)', () => {
  const s = SRC('fx-host.mjs'); assert.ok(/else if \(this\.anim && o\.driveAnim && dt > 0\) this\.anim\.advance\(prev, t\);/.test(s), 'the live window is unchanged');
  assert.ok(/o\.catchUp !== false/.test(s) && /Option `catchUp` \(default true;/.test(fs.readFileSync(path.join(HERE, '../docs/FX-HOST-CONTRACT.md'), 'utf8')), 'the switch defaults on and the contract says so'); assert.ok(s.includes('REPLAY_S') && /_catchUp\(prev\)/.test(s)); assert.ok(!/Math\.random|Date\.now|performance\.now/.test(s.replace(/\/\/.*$/gm, '')), 'no clock, no randomness');
  const a = SRC('anim3d/index.mjs'); assert.ok(/advance\(t0, t1, only = null\)/.test(a) && /if \(only && !only\.has\(ua\)\) continue;/.test(a));
  void REPLAY_S;
});
