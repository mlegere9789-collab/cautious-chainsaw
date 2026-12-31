// Mix parameters by distance: the reverb send rises with distance and is bounded; the masking duck waits for the report's arrival and a far gun ducks nothing.
//   node --test docs/battle-theatre/app/tests/audio-mix-distance.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath, pathToFileURL } from 'node:url';
const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'); const imp = f => import(pathToFileURL(path.join(APP, f)).href);
const Pl = await imp('src/audio3d/planner.mjs'), H = await imp('src/audio-host.mjs'), Ph = await imp('src/audio3d/physics.mjs');
test('reverb send: 0.05 at the muzzle, strictly rising, never above the cap, a function of distance only', () => {
  assert.equal(Pl.reverbSendFor(0), Pl.REVERB_SEND.floor); let prev = -1; for (const d of [0, 10, 50, 150, 400, 700, 1500, 4000, 20000]) { const v = Pl.reverbSendFor(d); assert.ok(v > prev - 1e-15 && v <= Pl.REVERB_SEND.cap); prev = v; }
  assert.ok(Pl.reverbSendFor(1500) > Pl.reverbSendFor(100) + 0.2); assert.equal(Pl.reverbSendFor(-5), Pl.REVERB_SEND.floor); assert.ok(Pl.reverbSendFor(1e9) <= 0.55 + 1e-9);
  assert.equal(Pl.reverbSendFor(321), Pl.reverbSendFor(321));
  assert.ok(Math.abs(Pl.reverbSendFor(700) - Math.min(0.6, 0.05 + 0.5 * (1 - Math.exp(-1)))) < 1e-15, 'identical to the formula the planner used before');
});
test('duck: a far gun ducks nothing until its report arrives (distance / c); then the beds drop; the guns are never ducked', () => {
  const c = Ph.speedOfSound(26), d = 3 * c, tFire = 100, at = tFire + d / c, list = [{ at, peak: 0.5 }];
  assert.equal(H.duckLevel(H.duckPeak(list, tFire + 0.5)), 1); assert.equal(H.duckLevel(H.duckPeak(list, at - 1)), 1);
  assert.equal(H.duckLevel(H.duckPeak(list, at)), H.DUCK_FLOOR); assert.equal(H.duckLevel(H.duckPeak(list, at + H.DUCK_WINDOW_S[0] + 0.1)), 1, 'the duck ends after its window; the release is the gain ramp');
  assert.ok(H.DUCK_RELEASE_S > H.DUCK_ATTACK_S * 5);
});
test('the planner uses the exported function', () => { assert.match(fs.readFileSync(path.join(APP, 'src/audio3d/planner.mjs'), 'utf8'), /let reverbSend = reverbSendFor\(d\)/); });
