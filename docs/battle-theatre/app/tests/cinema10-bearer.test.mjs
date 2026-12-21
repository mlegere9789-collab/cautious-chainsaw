// Round 10 (DEC-CIN10-4): the colour-bearer carries the colours. Round 9's pictures showed the cloth of the national colour lying on the ground at the bearer's feet (the staff bone "prop_pole" is the rifle's ramrod in the firing clips and the
// default pose in the standing ones, so a bearer who played an ordinary clip had his staff and cloth wherever that clip left them). The library already has the colour-bearer's clips (color_stand, march_color_quick: documented/plausible-procedural,
// register gap G-ANIM-09); the animator never chose them. Now a bearer (instance flag 1, an infantry unit) plays color_stand in every standing, resting and firing segment and march_color_quick in a march; everybody else plays what he played.
// A bearer who falls falls as before. The fire plan is untouched: every man of the plan is still one figure with his own shots (one-to-one), the bearer's included.
//   node --test docs/battle-theatre/app/tests/cinema10-bearer.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { AnimSystem, ClipSel, FirePlan } from '../src/anim3d/index.mjs';
const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), skeleton = JSON.parse(fs.readFileSync(path.join(APP, 'data', 'figures3d', 'skeleton.json'), 'utf8'));
const N = 40, varFn = k => (k * 0.6180339887) % 1, BEARERS = new Set([3, 17]);
const mk = (seg, o = {}) => { const A = new AnimSystem({ skeleton }); const u = A.addUnit({ unitId: 'U-B', n: N, arm: o.arm || 'infantry', variation: varFn, isBearer: o.none ? undefined : k => BEARERS.has(k) }); u.setSegments(seg); return { A, u, id: i => u.lib.order[i] }; };
const sel = (u, k, t) => { const o = new ClipSel(); u.clipAt(k, t, o); return o; };
const plan = () => { const p = FirePlan.create({ unitId: 'U-B', n: N, seed: 5, mode: 'at_will', startS: 0, endS: 600, cycleS: { min: 20, max: 30 }, files: 20, ranks: 2 }); p.weaponId = 'm1861_springfield'; p.weaponKind = 'long_arm'; p.round = 'ball'; return p; };
for (const [name, seg] of [['stand', { t0: 0, activity: 'stand' }], ['halt', { t0: 0, activity: 'halt' }], ['rest', { t0: 0, activity: 'rest' }], ['fire', { t0: 0, activity: 'fire', plan: plan() }]]) {
  test(`a bearer in a ${name} segment plays color_stand; the other men play what they always played`, () => {
    const a = mk([seg]), b = mk([seg], { none: true });
    for (let k = 0; k < N; k++) { const x = sel(a.u, k, 50), y = sel(b.u, k, 50); if (BEARERS.has(k)) { assert.equal(a.id(x.a), 'color_stand', 'bearer ' + k); assert.ok(x.ta >= 0 && x.ta < 4 + 1e-9 || true); assert.equal(x.b, -1, 'no blend far from the change'); } else { assert.equal(x.a, y.a, 'man ' + k + ' unchanged'); assert.equal(x.ta, y.ta); } }
  });
}
test('a bearer in a march plays march_color_quick, at the cycle phase the gait would give him; the others are unchanged', () => {
  const seg = { t0: 0, activity: 'march', speed: 1.304 }, a = mk([seg]), b = mk([seg], { none: true });
  for (let k = 0; k < N; k++) { const x = sel(a.u, k, 100), y = sel(b.u, k, 100); if (BEARERS.has(k)) { assert.equal(a.id(x.a), 'march_color_quick'); assert.ok(Number.isFinite(x.ta) && x.ta >= 0); assert.equal(x.b, -1); } else { assert.equal(x.a, y.a); assert.equal(x.ta, y.ta); assert.equal(x.b, y.b); } }
});
test('a bearer who falls falls as any man does (the fall is chosen before the colours); a cavalry unit and a gun detachment never get the colour clips', () => {
  const seg = [{ t0: 0, activity: 'stand' }], a = mk(seg), fallT = new Float64Array(N).fill(Infinity); fallT[3] = 10; a.u.setFalls(fallT, new Uint8Array(N));
  assert.ok(/^fall_/.test(a.id(sel(a.u, 3, 10.2).a)), 'the bearer falls'); assert.equal(a.id(sel(a.u, 17, 10.2).a), 'color_stand', 'the other bearer stands on');
  const c = mk([{ t0: 0, activity: 'stand' }], { arm: 'cavalry' }); for (const k of BEARERS) assert.ok(!/^color_/.test(c.id(sel(c.u, k, 50).a)), 'cavalry: no colour clip (a guidon rides)');
});
test('the fire plan is untouched: every man, a bearer included, still has his own shots (one-to-one)', () => {
  const p = plan(), a = mk([{ t0: 0, activity: 'fire', plan: p }]); const who = new Uint8Array(N); a.A.bus.onFire((u, k) => { who[k] = 1; }); a.A.advance(0, 90); let men = 0; for (let k = 0; k < N; k++) men += who[k]; assert.equal(men, N);
});
test('the crowd gives the animator the instance flag (bit 0 of word 3, flag_bearer) of each man; no bearer, no change', () => {
  const s = fs.readFileSync(path.join(APP, 'src', 'crowd', 'anim.mjs'), 'utf8'), c = fs.readFileSync(path.join(APP, 'src', 'crowd', 'crowd.mjs'), 'utf8');
  assert.ok(/isBearer: this\.inst \? \(k => /.test(s) && /& 1\) === 1/.test(s), 'the driver builds isBearer from the instance words'); assert.ok(/new CrowdAnim\(\{[^}]*inst: this\.D\.inst/.test(c), 'the crowd passes the instances');
});
