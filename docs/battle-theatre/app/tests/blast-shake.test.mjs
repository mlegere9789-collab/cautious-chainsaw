// Muzzle-blast camera jolt: arrival at distance / c (the planner's tArrive), falloff, determinism (scrub-safe), caps, reduced motion / off, ring hygiene, host wiring.
//   node --test docs/battle-theatre/app/tests/blast-shake.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const B = await import(pathToFileURL(path.join(APP, 'src/blast-shake.mjs')).href), Ph = await import(pathToFileURL(path.join(APP, 'src/audio3d/physics.mjs')).href);
const plan = (id, d, tFire = 100, family = 'artillery_report') => ({ id, family, tFire, tArrive: tFire + d / Ph.speedOfSound(26), distance: d });
const ringOf = (...p) => { const r = new B.BlastRing(); r.add(p, 100, 1); return r; };

test('nothing moves before the sound arrives; the jolt starts at distance / c', () => {
  const p = plan(1, 343 * 0.99), r = ringOf(p);       // about 1 s away
  assert.equal(B.blastOffset(r, p.tArrive - 0.01).amp, 0); assert.equal(B.blastOffset(r, p.tArrive).amp, 0);
  assert.ok(B.blastOffset(r, p.tArrive + 0.03).amp >= 0);
  let seen = 0; for (let a = 0.005; a < 0.3; a += 0.005) seen = Math.max(seen, B.blastOffset(r, p.tArrive + a).amp); assert.ok(seen > 0);
  assert.equal(B.blastOffset(r, p.tArrive + B.BLAST.maxAgeS + 0.01).amp, 0);
});
test('amplitude falls with distance, is capped, and vanishes beyond the visible range', () => {
  const peak = d => { const r = ringOf(plan(2, d)); let m = 0; for (let a = 0.002; a < 0.5; a += 0.002) m = Math.max(m, B.blastOffset(r, r.a[0] ? r.a[0].tArrive + a : 0).amp); return m; };
  assert.ok(peak(30) > peak(120) && peak(120) > peak(400)); assert.ok(peak(3) <= B.BLAST.maxAmpRad + 1e-12);
  assert.equal(new B.BlastRing().add([plan(3, B.MAX_RANGE_M + 5)], 100), 0); assert.ok(B.MAX_RANGE_M > 600 && B.MAX_RANGE_M < 700);
  assert.equal(B.blastAmp('artillery_report', 5000) < B.BLAST.minAmpRad, true);
});
test('stateless and deterministic: the same clock gives the same offset in any order (a seek gives the same frame)', () => {
  const r = ringOf(plan(4, 60), plan(5, 90, 100.1)); const ts = [100.4, 100.45, 100.5, 100.62, 100.9]; const fwd = ts.map(t => ({ ...B.blastOffset(r, t) })), bwd = [...ts].reverse().map(t => ({ ...B.blastOffset(r, t) })).reverse();
  assert.deepEqual(fwd, bwd); assert.ok(fwd.some(o => o.amp > 0));
  assert.notEqual(B.hash01(1, 100, 1), B.hash01(2, 100, 1)); assert.ok(B.hash01(7, 3, 1) >= 0 && B.hash01(7, 3, 1) < 1);
});
test('off, paused-warp guard, and a warped clock stretch the jolt in battle seconds only', () => {
  const r = ringOf(plan(6, 40)); const t = r.a[0].tArrive + 0.04;
  assert.ok(B.blastOffset(r, t).amp > 0); assert.equal(B.blastOffset(r, t, 1, false).amp, 0);
  assert.ok(Math.abs(B.blastOffset(r, r.a[0].tArrive + 0.04 * 4, 4).amp - B.blastOffset(r, t, 1).amp) < 1e-12);       // 4x warp: the same wall-clock age
});
test('ring: culled and stale plans are refused, duplicates counted once, size bounded, prune and clear', () => {
  const r = new B.BlastRing(); assert.equal(r.add([{ ...plan(8, 50), culled: 'range' }, { id: 9, family: 'small_arms', tFire: 1, tArrive: 100, distance: 20 }, plan(10, 50, 10)], 100, 1), 0);
  assert.equal(r.add([plan(11, 50), plan(11, 50)], 100, 1), 1);
  for (let i = 0; i < 60; i++) r.add([plan(100 + i, 50, 100 + i * 0.01)], 100.5, 1); assert.ok(r.a.length <= B.BLAST.maxPlans);
  r.prune(1000, 1); assert.equal(r.a.length, 0); r.add([plan(12, 50)], 100, 1); r.clear(); assert.equal(r.a.length, 0);
});
test('wiring: the audio host keeps the ring, empties it when silenced; the theatre applies and restores the camera; the setting exists; no tool names in the module', () => {
  const host = fs.readFileSync(path.join(APP, 'src/audio-host.mjs'), 'utf8'), th = fs.readFileSync(path.join(APP, 'src/theatre.mjs'), 'utf8'), ui = fs.readFileSync(path.join(APP, 'src/ui/panels.mjs'), 'utf8'), mod = fs.readFileSync(path.join(APP, 'src/blast-shake.mjs'), 'utf8');
  assert.match(host, /this\.blasts\.add\(r\.voices, tS, speed\)/); assert.match(host, /this\.stats\.silenced\+\+; this\.blasts\.clear\(\)/);
  assert.match(th, /blastOffset\(/); assert.match(th, /cam0\.yaw = sy; cam0\.pitch = sp0; cam0\.y = sY/); assert.match(th, /!this\.reduceMotion/); assert.match(ui, /id="st-shake"/);
  assert.doesNotMatch(mod, /claude|anthropic|\bAI\b/i); assert.doesNotMatch(mod, /Math\.random/);
});
