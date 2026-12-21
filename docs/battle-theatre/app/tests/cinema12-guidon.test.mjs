// Round 12 (DEC-CIN12-6): the cavalry guidon. The cloth of a guidon was not seen in two frames of round 11. FOUND (this file, first test): it was drawn but pointing DOWN inside the horse: every clip that does not use the staff bone
// (prop_pole) stows it as a ramrod under the rifle frame, and a rider has no rifle there. The colour clips of a mounted bearer (rider_color_*) hold it upright in the right hand.
//   node --test docs/battle-theatre/app/tests/cinema12-guidon.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { AnimSystem, ClipSel } from '../src/anim3d/index.mjs'; import { Spec } from '../src/anim3d/figure-pose.mjs'; import { qrot } from '../src/anim3d/qmath.mjs'; import { CORE } from '../src/crowd/clips.mjs';
const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), skeleton = JSON.parse(fs.readFileSync(path.join(APP, 'data/figures3d/skeleton.json'), 'utf8'));
const A = new AnimSystem({ skeleton }), lib = A.lib, rig = lib.rig, solver = lib.solver; lib.bakeAll();
// the staff of a clip at time t, in the rider's root frame (the saddle seat): where its foot is and where the head of the staff (the cloth stands at 2.6 m) is
function staff(id, t = 0.3) {
  const def = lib.def(id), spec = new Spec(); rig.resetChains(); def.eval(t, spec); solver.solve(spec, def.propB || 'prop_sword'); const fk = solver.fk, pb = rig.idx('prop_pole'), V = [0, 0, 0]; qrot(V, 0, fk.wq, pb * 4, 0, 2.6, 0);
  return { foot: [0, 1, 2].map(i => fk.wp[pb * 3 + i]), head: [0, 1, 2].map(i => fk.wp[pb * 3 + i] + V[i]), clamp: solver.out.holdClampR };
}
test('the fault: an ordinary rider clip stows the staff pointing down through the saddle (the cloth is inside the horse)', () => {
  for (const g of ['walk', 'trot', 'canter', 'gallop']) { const s = staff('rider_' + g); assert.ok(s.head[1] < -0.5, `${g}: the head of the staff is ${s.head[1].toFixed(2)} m from the saddle seat, below it`); }
});
test('the five colour clips of a mounted bearer hold the staff upright in the right hand: its head stands over the rider, its foot at the stirrup, the hand within reach', () => {
  for (const id of ['rider_color_walk', 'rider_color_trot', 'rider_color_canter', 'rider_color_gallop', 'rider_color_stand']) {
    assert.ok(CORE.includes(id), id + ' is baked with the core clips'); const def = lib.def(id); assert.equal(def.propB, 'prop_pole'); assert.equal(def.meta.tier, 'plausible-procedural');
    for (const t of [0.05, 0.3, 0.6]) { const s = staff(id, t); assert.ok(s.head[1] > 1.4, `${id} at ${t}: the head of the staff is ${s.head[1].toFixed(2)} m over the saddle seat`); assert.ok(s.foot[1] < 0.2 && s.foot[1] > -1.0, `${id}: the foot of the staff is at ${s.foot[1].toFixed(2)} m (the stirrup)`); assert.ok(s.clamp < 0.005, `${id}: the hand reaches the grip (${s.clamp})`); assert.ok(Math.hypot(s.head[0] - s.foot[0], s.head[2] - s.foot[2]) < 0.9, `${id}: upright`); }
  }
});
test('the animator gives a mounted bearer the colour clips (march, halt, fire from the saddle) and every other trooper the ordinary ones; an infantry bearer still plays the infantry colour clips', () => {
  const S = new AnimSystem({ skeleton, gaitBasis: 'wheeler_1863' }), ua = S.addUnit({ unitId: 'US-CAV-G', n: 6, arm: 'cavalry', variation: k => k / 6, isBearer: k => k === 2 }), out = new ClipSel(), name = () => lib.order[out.a];
  ua.setSegments([{ t0: 0, activity: 'march', speed: 1.5 }]); ua.clipAt(2, 5, out); assert.equal(name(), 'rider_color_walk'); ua.clipAt(1, 5, out); assert.equal(name(), 'rider_walk');
  ua.setSegments([{ t0: 0, activity: 'march', speed: 8.3 }]); ua.clipAt(2, 5, out); assert.equal(name(), 'rider_color_gallop'); ua.clipAt(0, 5, out); assert.equal(name(), 'rider_gallop');
  ua.setSegments([{ t0: 0, activity: 'halt_mounted' }]); ua.clipAt(2, 5, out); assert.equal(name(), 'rider_color_stand'); ua.clipAt(3, 5, out); assert.equal(name(), 'rider_sabre_carry');
  const I = S.addUnit({ unitId: 'US-INF-G', n: 6, arm: 'infantry', variation: k => k / 6, isBearer: k => k === 1 }); I.setSegments([{ t0: 0, activity: 'stand' }]); I.clipAt(1, 5, out); assert.equal(name(), 'color_stand');
});
test('clips.json lists the five clips (the catalogue is what the code generates)', () => {
  const c = JSON.parse(fs.readFileSync(path.join(APP, 'data/anim3d/clips.json'), 'utf8')).clips.map(x => x.id); for (const id of ['rider_color_walk', 'rider_color_trot', 'rider_color_canter', 'rider_color_gallop', 'rider_color_stand']) assert.ok(c.includes(id), id);
});
