// Round 15 (DEC-CIN15-5): the margin of the ground cover against z-fighting is a depth margin along the ray to the eye, not a height. A height made the upper layers (woodlot floors, orchards) stand over the fields by about a metre at 650 m, and the terrain showed
// under the raised edge as a pale rim. The text of the vertex stage says so; the geometry is checked here in numbers.
//   node --test docs/battle-theatre/app/tests/cinema15-decal.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const GL = fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), '../src/ext/vegetation/gl.mjs'), 'utf8'), VS = GL.slice(GL.indexOf('const DECAL_VS'), GL.indexOf('const DECAL_FS'));
test('the decal vertex stage gives every layer the same height and separates the layers by a margin along the ray to the eye', () => {
  const lift = VS.match(/float lift = ([^;]*);/); assert.ok(lift, 'a lift line'); assert.ok(!/a\.w/.test(lift[1]), 'no layer term in the height: ' + lift[1]); assert.ok(/dist \* 0\.0011/.test(lift[1]) && /0\.3 \* lap/.test(lift[1]), 'the common distance margin and the third of the curvature stay a height: ' + lift[1]);
  assert.match(VS, /vec3 toEye = cam\.xyz - vWp;/); assert.match(VS, /gl_Position = vp \* vec4\(vWp \+ toEye \* \(a\.w \* \(0\.045 \+ dist \* 0\.00055\) \/ max\(length\(toEye\), 1\.0\)\), 1\.0\)/);
  assert.match(VS, /vWp = vec3\(a\.x, g \+ lift, a\.y\)/, 'the fragment stage still reads the unshifted place');
});
test('two layers at one border: with the layer margin as a height the screen places differ (a strip of terrain shows), along the ray they do not, and the upper layer is nearer', () => {
  const proj = (p, cam) => { const d = [p[0] - cam[0], p[1] - cam[1], p[2] - cam[2]]; return [d[0] / d[2], d[1] / d[2], d[2]]; };      // a camera looking along +z: screen = (x/z, y/z), depth z
  const cam = [0, 40, 0], g = [3, 0, 650], dist = Math.hypot(g[0] - cam[0], g[1] - cam[1], g[2] - cam[2]), layerMargin = 3 * (0.045 + dist * 0.00055);      // layer 3 against layer 0 at 650 m: about 1.2 m
  const toEye = cam.map((c, i) => c - g[i]), L = Math.hypot(...toEye), up = g.map((v, i) => v + toEye[i] * layerMargin / L), raised = [g[0], g[1] + layerMargin, g[2]];
  const s0 = proj(g, cam), s1 = proj(up, cam), s2 = proj(raised, cam);
  assert.ok(Math.hypot(s1[0] - s0[0], s1[1] - s0[1]) < 1e-9, 'the ray shift keeps the screen place'); assert.ok(s1[2] < s0[2] - 0.3 * layerMargin, 'and the depth is nearer: ' + (s0[2] - s1[2]));
  assert.ok(Math.hypot(s2[0] - s0[0], s2[1] - s0[1]) > 1e-4, 'the raised vertex moves on the screen (the strip of terrain that showed under the raised edge)');
});
