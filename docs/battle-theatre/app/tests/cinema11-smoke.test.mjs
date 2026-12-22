// Round 11 (DEC-CIN11-3, gap G3): the look of the smoke. The physics of a puff (its optical depth, its size, its drift, its mass) is untouched; the shape of its edge is billowed (a warped coordinate, ridged first octave), its shading is cool on the
// shadow side and warm on the lit side with a silver rim against the light, and at night the young smoke of a volley takes the warm light of the flash at its own muzzle. GLSL and WGSL carry the same numbers.
//   node --test docs/battle-theatre/app/tests/cinema11-smoke.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { GLSL_VERT, GLSL_FRAG, WGSL_RENDER } from '../src/fx3d/shaders.mjs';
test('the optical-depth factor of the erosion has mean 1 (the sprite\'s optical depth is the physics\'s, vOD, unchanged)', () => {
  let s = 0, N = 400000, r = (() => { let a = 12345; return () => (a = (a * 1664525 + 1013904223) >>> 0) / 4294967296; })();
  for (let i = 0; i < N; i++) { const n1 = r(), n2 = r(), n3 = r(), crease = 1 - Math.abs(2 * n1 - 1); s += 0.55 + 0.9 * (0.5 * n1 + 0.3 * n2 * (0.6 + 0.8 * crease) + 0.2 * n3); }
  assert.ok(Math.abs(s / N - 1) < 0.01, 'mean ' + s / N);
});
test('both languages carry the warped, ridged billow, the two-tone body, the silver rim and the muzzle glow with the same numbers', () => {
  for (const [name, t] of [['glsl', GLSL_VERT + GLSL_FRAG], ['wgsl', WGSL_RENDER]]) {
    for (const k of ['0.34', '2.6', '6.1', '13.0', '0.55 + 0.9', '0.5 * n1 + 0.3 * n2', '0.6 + 0.8', '0.84, 0.88, 0.97', '1.05, 1.0, 0.93', '-0.4, 0.8', '0.45, 1.0', '0.55', '1.0, 0.56, 0.24', '0.16', '0.6)', '0.55, 0.95', '4.0']) assert.ok(t.includes(k), `${name}: ${k}`);
    assert.match(t, /crease/); assert.match(t, /sil/); assert.match(t, /nightK/); assert.match(t, /young/);
  }
});
test('the glow is a night, young-smoke, powder-smoke thing: not dust, not the grey of a gun\'s ring, none by day', () => {
  assert.match(GLSL_VERT, /vKind > 0\.5 \|\| ty == 13\) \? vec3\(0\.0\)/); assert.match(WGSL_RENDER, /if \(!\(dusty \|\| ty == 13\)\)/); assert.match(GLSL_VERT, /smoothstep\(0\.55, 0\.95, amb\)/);
});
