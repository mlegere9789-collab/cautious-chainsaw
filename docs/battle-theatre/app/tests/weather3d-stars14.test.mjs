// Round 14 (DEC-CIN14-4): a star is a point of about one pixel at any field of view, in both renderers. Until round 13 its width was a fixed 0.11 to 0.2 degrees (a Gaussian of 0.22 to 0.40 of a lattice cell: sigma 1.9 to 3.4 px, a visible radius of 4 to 7 px at 1440 px): soft blobs that read as snow.
// The width is now the angle one pixel spans (the screen derivatives of the view direction, taken outside the sky branch so that the derivative is of a uniform control flow), times the lattice density, times 0.62 to 1.0 by magnitude, between 0.02 and 0.4 cell.
//   node --test docs/battle-theatre/app/tests/weather3d-stars14.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { WEATHER_FS } from '../src/weather3d/shaders.mjs';
import { WEATHER_WGSL } from '../src/weather3d/shaders-wgsl.mjs';

test('GLSL: the star width follows the pixel angle (no fixed width), and the pixel angle is taken before the sky branch', () => {
  assert.match(WEATHER_FS, /vec3 skyColor\(vec3 d, float pxa\)/); assert.match(WEATHER_FS, /float sig = clamp\(pxa \* uStars\.y \* \(0\.62 \+ 0\.38 \* mag\), 0\.02, 0\.4\)/);
  assert.ok(!/0\.22 \+ 0\.18 \* mag/.test(WEATHER_FS), 'the fixed blob width is gone');
  const a = WEATHER_FS.indexOf('float pxa = max(length(dFdx(d)), length(dFdy(d)))'), b = WEATHER_FS.indexOf('if (dep >= 0.999999)'), c = WEATHER_FS.indexOf('Ad = skyColor(d, pxa)'); assert.ok(a > 0 && b > a && c > b, 'derivative first, then the sky branch that uses it');
});
test('WGSL: the same, statement for statement', () => {
  assert.match(WEATHER_WGSL, /fn skyColor\(d: vec3f, pxa: f32\) -> vec3f/); assert.match(WEATHER_WGSL, /let sig = clamp\(pxa \* W\.stars\.y \* \(0\.62 \+ 0\.38 \* mag\), 0\.02, 0\.4\)/);
  assert.ok(!/0\.22 \+ 0\.18 \* mag/.test(WEATHER_WGSL));
  const a = WEATHER_WGSL.indexOf('let pxa = max(length(dpdx(d)), length(dpdy(d)))'), b = WEATHER_WGSL.indexOf('if (dep >= 0.999999)'), c = WEATHER_WGSL.indexOf('skyColor(d, pxa)'); assert.ok(a > 0 && b > a && c > b, 'derivative first (uniform control flow), then the branch');
});
test('the width in pixels: a star is about one pixel wide at 1440 px for fields of view from 20 to 90 degrees, never the old visible radius of 5 to 7 pixels', () => {
  const CELLS = 115, mag = m => (0.62 + 0.38 * m);        // cells_per_radian of params.mjs
  for (const fov of [20, 35, 50, 70, 90]) { const pxa = 2 * Math.tan(fov * Math.PI / 360) / 900, sigCells = Math.min(0.4, Math.max(0.02, pxa * CELLS * mag(1))), sigPx = sigCells / (CELLS * pxa); assert.ok(sigPx <= 1.0 + 1e-9 || sigCells === 0.4 || sigCells === 0.02, `fov ${fov}`); assert.ok(sigPx < 2.5, `sigma in pixels at ${fov} degrees: ${sigPx.toFixed(2)}`); }
  const old = 0.40 / (CELLS * (2 * Math.tan(50 * Math.PI / 360) / 900)); assert.ok(2 * old > 5, 'the old widest star at 50 degrees: sigma ' + old.toFixed(1) + ' px, a visible radius (2 sigma) of ' + (2 * old).toFixed(1) + ' px');
});
