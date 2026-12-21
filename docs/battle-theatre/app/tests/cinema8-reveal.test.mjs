// Round 8 (DEC-CIN8-4): the canopy hid the 12th Corps fight at Culp's Hill from film height (240 m up, 70 m high: the oak crowns shut the men out; only the evidence marks showed). The crowns are thinned (never moved, removed or
// counted out: the tree census is the data's) in a disc round the ground point the camera looks at, when the camera looks down from above the wood: the viewer sees the men that stand under it, and the notice says so.
// revealState is the pure rule: where, how wide, how strong. Red first: no such rule existed.
//   node --test docs/battle-theatre/app/tests/cinema8-reveal.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { revealState, REVEAL } from '../src/ext/vegetation/reveal.mjs';
const flat = () => 0;
const cam = (dist, pitchDeg, yaw = 0) => { const p = pitchDeg * Math.PI / 180; return { x: -Math.sin(yaw) * dist * Math.cos(p), y: -Math.sin(p) * dist, z: -Math.cos(yaw) * dist * Math.cos(p), yaw, pitch: p }; };    // looks at the origin from `dist` metres along the view ray
const on = { cinema: true, enabled: true };
test('a camera that looks down at the wood from 240 m (pitch -16 degrees) thins the crowns round the point it looks at, with a disc wider than the line and full strength', () => {
  const r = revealState(cam(240, -16), flat, on); assert.ok(r.w >= 0.95, 'strength ' + r.w); assert.ok(Math.abs(r.x) < 8 && Math.abs(r.z) < 8, 'centred on the point looked at: ' + r.x + ', ' + r.z); assert.ok(r.r >= 90 && r.r <= REVEAL.maxR, 'radius ' + r.r);
});
test('a camera that looks along the ground (pitch -4) or stands in the wood (30 m from the point) thins nothing', () => {
  assert.equal(revealState(cam(240, -4), flat, on).w, 0); assert.equal(revealState(cam(30, -30), flat, on).w, 0); assert.ok(revealState(cam(240, -9), flat, on).w < 0.6, 'a shallow look is only partly thinned');
});
test('the strength rises with the pitch and with the distance, the radius grows with the distance and stays inside its bounds', () => {
  let prev = -1; for (const p of [-5, -8, -11, -14, -18, -30]) { const w = revealState(cam(240, p), flat, on).w; assert.ok(w >= prev - 1e-9, 'pitch ' + p); prev = w; }
  prev = -1; for (const d of [30, 50, 70, 90, 140]) { const w = revealState(cam(d, -30), flat, on).w; assert.ok(w >= prev - 1e-9, 'distance ' + d); prev = w; }
  let pr = 0; for (const d of [60, 100, 200, 400, 800]) { const r = revealState(cam(d, -25), flat, on).r; assert.ok(r >= pr && r >= REVEAL.minR && r <= REVEAL.maxR, 'radius at ' + d + ': ' + r); pr = r; }
});
test('it is off outside the film view unless the viewer turns it on, and off when the viewer turns it off; the ground height is the terrain’s', () => {
  assert.equal(revealState(cam(240, -16), flat, { cinema: false, enabled: false }).w, 0); assert.ok(revealState(cam(240, -16), flat, { cinema: false, enabled: true }).w > 0.9, 'an explicit switch works in the normal view'); assert.equal(revealState(cam(240, -16), flat, { cinema: true, enabled: false }).w, 0);
  const hill = (x, z) => 25; const r = revealState({ ...cam(240, -16), y: cam(240, -16).y + 25 }, hill, on); assert.ok(r.w > 0.9 && Math.abs(r.x) < 8 && Math.abs(r.z) < 8, 'a ridge under the point looked at moves the camera and the target together: ' + r.z);
});
test('no ground under the view ray (looking at the sky) gives no disc', () => { const r = revealState({ x: 0, y: 100, z: 0, yaw: 0, pitch: 0.2 }, flat, on); assert.equal(r.w, 0); });
