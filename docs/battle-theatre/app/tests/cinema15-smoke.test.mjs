// Round 15 (DEC-CIN15-2, gap G3): the plume is lit as a volume. A sprite sees the share tf of the cloud's mass between it and the light, not one shadow for the whole cloud; the mean of tf is 0.5 (the old shadow's mean exponent), and each sprite
// has a brightness of 0.88 to 1.12. GLSL and WGSL carry the same numbers. The optical depth and the night floor are untouched.
//   node --test docs/battle-theatre/app/tests/cinema15-smoke.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { GLSL_VERT, WGSL_RENDER } from '../src/fx3d/shaders.mjs';
test('both languages light a sprite by the share of the cloud between it and the light, with the same numbers, and keep the floor', () => {
  for (const [name, t] of [['glsl', GLSL_VERT], ['wgsl', WGSL_RENDER]]) {
    for (const k of ['1.702', '0.64', '1e-4', '0.88', '0.24', '9u, 4u', 'min(od * n, 8.0) * tf']) assert.ok(t.includes(k), `${name}: ${k}`);
    assert.ok(!t.includes('exp(-0.5 * min(od * n, 8.0))'), `${name}: the single shadow of the whole cloud is gone`);
  }
  assert.match(GLSL_VERT, /lit = max\(lit, vec3\(uLight\.z \* uExtra\.x\)\)/); assert.match(WGSL_RENDER, /lit = max\(lit, u\.light\.z \* u\.extra\.x\)/);
});
test('tf is a share between 0 and 1 with mean 0.5 over a Gaussian cloud, 1 for the sprite farthest from the light and 0 for the nearest; the lit fraction of a thick column spans many times more than a thin one', () => {
  let a = 987654321; const r = () => (a = (a * 1664525 + 1013904223) >>> 0) / 4294967296, g3 = () => ((r() + r() + r()) - 1.5) * 2;      // the shader's g3: mean 0, std 1
  const tf = s => 1 / (1 + Math.exp(1.702 * s)); let m = 0, lo = 1, hi = 0, N = 200000, e = 0; for (let i = 0; i < N; i++) { const s = g3() * 0.8 / (0.8); const v = tf(s); m += v; lo = Math.min(lo, v); hi = Math.max(hi, v); e += Math.exp(-6 * v); }
  assert.ok(Math.abs(m / N - 0.5) < 0.01, 'mean ' + m / N); assert.ok(lo >= 0 && hi <= 1 && hi > 0.97 && lo < 0.03, `range ${lo}..${hi}`);
  assert.ok(Math.abs(e / N - Math.exp(-3)) > 0, 'convex: the mean of the light is above the old uniform one'); assert.ok(e / N > Math.exp(-3), 'mean light ' + e / N + ' vs ' + Math.exp(-3));
  const span = tau => Math.exp(-tau * tf(-2)) - Math.exp(-tau * tf(2)); assert.ok(span(6) > 3 * span(0.5), 'a thick column is lit more unevenly than a thin one: ' + span(6) + ' vs ' + span(0.5));
});
