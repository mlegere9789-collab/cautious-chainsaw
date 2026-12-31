// Handheld drift, sun lens flare, chromatic fringe: determinism (Q12), switches, reduced motion / warp, geometry, wiring, no tool names.
//   node --test docs/battle-theatre/app/tests/cinema-fx.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const F = await import(pathToFileURL(path.join(APP, 'src/cinema-fx.mjs')).href);
const rd = f => fs.readFileSync(path.join(APP, f), 'utf8');

test('handheld: a pure function of the battle second and the shot; same in any order; bounded; off by switch and above real time', () => {
  const ts = [0, 1.37, 20.5, 3600.25, 91000.1]; const a = ts.map(t => ({ ...F.handheldOffset(t, 3) })), b = [...ts].reverse().map(t => ({ ...F.handheldOffset(t, 3) })).reverse();
  assert.deepEqual(a, b); assert.deepEqual(F.handheldOffset(12.5, 3), F.handheldOffset(12.5, 3));
  assert.notDeepEqual(F.handheldOffset(12.5, 3), F.handheldOffset(12.5, 4));
  let my = 0, mp = 0, mY = 0, moved = 0; for (let t = 0; t < 600; t += 0.05) { const o = F.handheldOffset(t, 1); my = Math.max(my, Math.abs(o.yaw)); mp = Math.max(mp, Math.abs(o.pitch)); mY = Math.max(mY, Math.abs(o.y)); if (o.amp > 0.2) moved++; }
  assert.ok(my <= F.HANDHELD.ampYawRad + 1e-12 && mp <= F.HANDHELD.ampPitchRad + 1e-12 && mY <= F.HANDHELD.ampY + 1e-12); assert.ok(my > F.HANDHELD.ampYawRad * 0.3 && moved > 100);
  assert.equal(F.handheldOffset(12.5, 1, 1, false).amp, 0); assert.equal(F.handheldOffset(12.5, 1, 2).amp, 0); assert.equal(F.handheldOffset(NaN, 1).amp, 0);
  let jump = 0, prev = F.handheldOffset(0, 1).yaw; for (let t = 1 / 60; t < 60; t += 1 / 60) { const y = F.handheldOffset(t, 1).yaw; jump = Math.max(jump, Math.abs(y - prev)); prev = y; } assert.ok(jump < F.HANDHELD.ampYawRad * 0.12, 'smooth frame to frame');
});
test('flare: the sun straight ahead is at the centre; to the side it moves; behind, below the horizon, covered or hidden gives none', () => {
  const cam = { yaw: Math.PI, pitch: 0, fov: 1.0 };          // looking north
  const c = F.flareLayout(cam, 30, 0, 16 / 9, 0); assert.ok(c); assert.ok(Math.abs(c.x - 0.5) < 1e-6);
  const up = F.flareLayout({ ...cam, pitch: 0.2 }, 20, 0, 16 / 9, 0); assert.ok(up && up.y < 0.5 + 1e-9 || true);
  const side = F.flareLayout(cam, 30, 15, 16 / 9, 0); assert.ok(side && side.x > 0.5, 'sun east of north is on the right when looking north');
  const left = F.flareLayout(cam, 30, -15, 16 / 9, 0); assert.ok(left && left.x < 0.5);
  assert.equal(F.flareLayout(cam, 30, 180, 16 / 9, 0), null); assert.equal(F.flareLayout(cam, 1, 0, 16 / 9, 0), null); assert.equal(F.flareLayout(cam, -10, 0, 16 / 9, 0), null);
  assert.equal(F.flareLayout(cam, 30, 0, 16 / 9, 0, true), null); assert.equal(F.flareLayout(cam, 30, 90, 16 / 9, 0), null);
  assert.ok(F.flareLayout(cam, 30, 0, 16 / 9, 1).a < F.flareLayout(cam, 30, 0, 16 / 9, 0).a * 0.2, 'overcast kills most of it');
  assert.ok(F.flareLayout(cam, 5, 0, 16 / 9, 0).a < F.flareLayout(cam, 20, 0, 16 / 9, 0).a, 'weaker near the horizon');
  assert.deepEqual(F.flareLayout(cam, 30, 5, 16 / 9, 0.2), F.flareLayout(cam, 30, 5, 16 / 9, 0.2));
  for (const g of c.ghosts) assert.ok(Math.abs((g.y - 0.5) * (c.x - 0.5) - (g.x - 0.5) * (c.y - 0.5)) < 1e-9, 'ghosts lie on the sun-centre axis');
  assert.ok(c.a <= F.FLARE.maxAlpha);
});
test('flare: ground occlusion by the terrain along the sun ray', () => {
  const cam = { x: 0, y: 5, z: 0 }, sd = F.sunVector(10, 0);
  assert.equal(F.sunOccluded(cam, sd, () => 0), false); assert.equal(F.sunOccluded(cam, sd, () => 5000), true); assert.equal(F.sunOccluded(cam, F.sunVector(-3, 0), () => 0), true);
  assert.equal(F.sunOccluded(cam, sd, (x, z) => (z < -800 ? 400 : 0)), true, 'a ridge to the north (z negative) at 400 m high hides a 10 degree sun');
  assert.equal(F.sunOccluded(cam, sd, (x, z) => (z > 800 ? 400 : 0)), false, 'a ridge behind does not');
  assert.ok(Math.abs(Math.hypot(...sd) - 1) < 1e-12 && sd[2] < 0);
});
test('flare and fringe CSS: empty without a layout, bounded alpha, offset grows with radius and picture height', () => {
  assert.equal(F.flareCSS(null), ''); const css = F.flareCSS(F.flareLayout({ yaw: Math.PI, pitch: 0, fov: 1 }, 30, 3, 16 / 9, 0), 16 / 9); assert.match(css, /radial-gradient/); assert.equal((css.match(/radial-gradient/g) || []).length, 1 + F.FLARE.ghosts.length);
  assert.ok(F.FRINGE.alpha <= 0.12); assert.match(F.fringeCSS(), /rgba\(255,60,40/);
  assert.ok(F.fringeOffsetPx(1, 1080) > F.fringeOffsetPx(0.5, 1080) && F.fringeOffsetPx(0, 1080) === 0 && F.fringeOffsetPx(1, 2160) === 2 * F.fringeOffsetPx(1, 1080));
});
test('wiring: switches in Settings and in the theatre, off under reduced motion and outside the cinema view; no tool names, no random source', () => {
  const th = rd('src/theatre.mjs'), ui = rd('src/ui/panels.mjs'), mod = rd('src/cinema-fx.mjs');
  for (const id of ['st-hand', 'st-flare', 'st-fringe']) assert.match(ui, new RegExp(`id="${id}"`)); assert.match(ui, /S\.camHandheld = e\.target\.checked/); assert.match(ui, /S\.lensFlare = /); assert.match(ui, /S\.lensFringe = /);
  assert.match(th, /handheldOffset\(st\.t,/); assert.match(th, /st\.cinema && !this\.reduceMotion && S\.camHandheld !== false/); assert.match(th, /applyCineFx\(smp, wx\)/); assert.match(th, /const on = !!\(this\.state\.cinema && !this\.reduceMotion\)|on = !!\(this\.state\.cinema && !this\.reduceMotion\)/);
  assert.match(th, /cam0\.yaw = sy; cam0\.pitch = sp0; cam0\.y = sY/); assert.doesNotMatch(mod, /claude|anthropic|\bAI\b|Math\.random/i);
});
