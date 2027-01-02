// Round 8 (DEC-CIN8-6): the film's lens focused on the GROUND where the centre of the picture meets it, and never nearer than 8 m. A low camera 5 m from a man therefore had its focus plane on the ground behind him (30 m or more) or at
// 8 m, and the man, the subject, was out of focus (the first still sequence of round 8). The focus now stops at the first rank of men the centre ray passes through (a man is 1.8 m tall: the ray is within 2.2 m of the ground,
// inside the footprint of a present unit), and the floor is 3 m. A pure function of the camera, the terrain and the footprints. Red first: no such function.
//   node --test docs/battle-theatre/app/tests/cinema8-focus.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { focusDistance, FOCUS_MIN_M, MAN_H_M } from '../src/lens-focus.mjs';
const flat = () => 0;
const fp = (x, z, c, s, b) => ({ x, z, c, s, b });          // a footprint as stage.footprint gives it: centre, cos and sin of the heading, [x0, x1, z0, z1]
const cam = (x, y, z, yaw, pitch) => ({ x, y, z, yaw, pitch });
test('with no unit on the ray the focus is where the centre ray meets the ground (the earlier rule), and never under FOCUS_MIN_M', () => {
  const c = cam(0, 10, 0, 0, -Math.atan2(10, 60)); const d = focusDistance(c, flat, []); assert.ok(Math.abs(d - Math.hypot(10, 60)) < 0.5, 'distance ' + d);
  assert.equal(focusDistance(cam(0, 1.5, 0, 0, -1.2), flat, []), FOCUS_MIN_M, 'a camera 1.5 m up looking steeply down meets the ground at 1.6 m: the floor holds'); assert.equal(FOCUS_MIN_M, 3);
});
test('a camera 1.5 m up, level, with a unit that stands in the ray, focuses on the first rank of its men (5 m, or 21 m for a unit further off), not on the ground behind them', () => {
  const u = fp(0, 9, 1, 0, [-30, 30, -4, 4]);          // a strip 60 m across (local x) and 8 m deep, its near edge 5 m ahead of the camera (z)
  const d = focusDistance(cam(0, 1.5, 0, 0, -0.03), flat, [u]); assert.ok(d > 4.5 && d < 5.6, 'the first rank at 5 m: ' + d);
  const far = fp(0, 25, 1, 0, [-30, 30, -4, 4]), d2 = focusDistance(cam(0, 1.5, 0, 0, -0.03), flat, [far]); assert.ok(d2 > 20 && d2 < 22.5, 'the first rank of a unit 25 m ahead: ' + d2);
});
test('the ray above the heads of the men (higher than MAN_H_M over the ground) passes over the unit: the focus is on the ground beyond', () => {
  const u = fp(0, 25, 1, 0, [-30, 30, -4, 4]); const c = cam(0, 8, 0, 0, -Math.atan2(8, 60)), d = focusDistance(c, flat, [u]); assert.ok(d > 59, 'beyond the unit: ' + d); assert.ok(MAN_H_M > 1.7 && MAN_H_M < 2.6);
});
test('a unit that does not lie on the ray (to the side) is not focused on, a rotated footprint is read in its own frame', () => {
  const side = fp(40, 25, 1, 0, [-10, 10, -4, 4]); assert.ok(focusDistance(cam(0, 1.5, 0, 0, -0.02), flat, [side]) > 60, 'the ground far off');
  const th = 0.8, rot = fp(0, 30, Math.cos(th), Math.sin(th), [-40, 40, -3, 3]); const d = focusDistance(cam(0, 1.5, 0, 0, -0.02), flat, [rot]); assert.ok(d > 25 && d < 35, 'the rotated strip is crossed near 30 m: ' + d);
});
test('a footprint that is not symmetric about its centre is read in its own frame, not in its mirror (the first rank of a rotated strip whose lateral range is -1 to 70 m is met at 25.7 m, not at 28.6 m)', () => {
  const th = 0.8, f = fp(0, 30, Math.cos(th), Math.sin(th), [-1, 70, -3, 3]); const d = focusDistance(cam(0, 1.5, 0, 0, -0.02), flat, [f]); assert.ok(d > 25.2 && d < 26.3, 'the ray enters the strip at 25.7 m: ' + d);
});
test('over a rising ground the height is the terrain’s: the ray is measured over the ground under each point', () => {
  const slope = (x, z) => 0.1 * z; const u = fp(0, 30, 1, 0, [-30, 30, -4, 4]); const c = cam(0, 1.5, 0, 0, Math.atan(0.1)); const d = focusDistance(c, slope, [u]); assert.ok(d > 24 && d < 28, 'the ray runs 1.5 m over the slope and meets the first rank at 26 m: ' + d);
});
test('the theatre\u2019s lens uses it: the centre-ray distance is focusDistance over the footprints of the units near the camera, and the floor is FOCUS_MIN_M (no 8 m floor)', async () => {
  const src = (await import('node:fs')).readFileSync(new URL('../src/theatre.mjs', import.meta.url), 'utf8');
  assert.ok(/target = focusDistance\(c, this\.T\.h\.bind\(this\.T\), this\.nearFootprints\(c, 400\)(, \{ fov: c\.fov, aspect: [^}]*\})?\)/.test(src)); assert.ok(!/R\.focus = Math\.max\(8,/.test(src)); assert.equal((src.match(/Math\.max\(FOCUS_MIN_M,/g) || []).length, 3); assert.ok(/if \(this\.focusOverrideM != null\) \{ this\._focus = this\.focusOverrideM;/.test(src), 'a scripted camera names its own focus');
});
// Round 17 (DEC-CIN17-1): with no man on the centre ray, a present unit that stands in the picture nearer than the ground the ray meets is the subject of the lens.
test('round 17: a level camera whose centre ray meets only the far ground focuses on a unit in the lower part of the picture, not on the horizon', () => {
  const u = fp(0, 120, 1, 0, [-40, 40, -4, 4]), c = cam(0, 12, 0, 0, -0.04), view = { fov: 0.9, aspect: 1.78 };
  const old = focusDistance(c, flat, [u]); assert.ok(old > 250, 'the old rule: the ground far off ' + old);
  const d = focusDistance(c, flat, [u], view); assert.ok(d > 115 && d < 135, 'the unit: ' + d);
  assert.equal(focusDistance(c, flat, [], view), old, 'no unit: the old rule'); assert.equal(focusDistance(c, flat, [fp(0, 120, 1, 0, [-40, 40, -4, 4])].map(f => ({ ...f, x: 900 })), view), old, 'a unit far to the side, outside the picture: the old rule');
});
test('round 17: a man on the centre ray still wins; a unit behind the ground point is not the subject; a unit behind the camera is ignored', () => {
  const ray = fp(0, 30, 1, 0, [-30, 30, -4, 4]), other = fp(10, 120, 1, 0, [-40, 40, -4, 4]), view = { fov: 0.9, aspect: 1.78 }, c = cam(0, 1.5, 0, 0, -0.02);
  const d = focusDistance(c, flat, [ray, other], view); assert.ok(d > 25 && d < 27, 'the first rank on the ray: ' + d);
  const behind = fp(0, -50, 1, 0, [-30, 30, -4, 4]); const steep = cam(0, 30, 0, 0, -0.9), g = focusDistance(steep, flat, [behind], view); assert.ok(g < 60, 'ground near: ' + g);
  const near = fp(0, 20, 1, 0, [-30, 30, -2, 2]); assert.equal(focusDistance(steep, flat, [near], view) <= focusDistance(steep, flat, [], view), true);
});
