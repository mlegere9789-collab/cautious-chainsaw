// Round 10 (DEC-CIN10-6): trees. Twigs and limbs are tubes of 8 sides (they were 5: a pentagon against the sky); the leaf of a leaf card is a pointed ovate with a tip, a curved midrib, its own tilt and, in the lower of the two layers, the shade of the leaf over
// it (it was an ellipse of one flat tone); the bark of a trunk is lighter again and takes more of the sky's and the sunlit ground's light by day (round 9's trunk was still the darkest thing in a wood). DRAWING only: where a tree stands, its species, height,
// radius and the census are the data's. The shader text is compiled natively in tests/vegetation-glsl.py.
//   node --test docs/battle-theatre/app/tests/cinema10-trees.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { BRANCH_MESH, BRANCH_COUNT, branchMesh } from '../src/ext/vegetation/gl.mjs';
const src = fs.readFileSync(new URL('../src/ext/vegetation/gl.mjs', import.meta.url), 'utf8');
test('limbs and twigs are 8-sided tubes (at least 8: round enough), 4 segments, still far under the 16-bit index limit', () => {
  assert.ok(BRANCH_MESH[0] >= 8); const m = branchMesh(BRANCH_MESH[0], BRANCH_MESH[1], BRANCH_COUNT); assert.ok(m.verts.length / 3 < 65536); assert.equal(m.verts.length / 3, BRANCH_COUNT * (BRANCH_MESH[1] + 1) * BRANCH_MESH[0]);
});
test('the leaf is a pointed ovate: an outline that is 0 at the tip and at the base and widest below the middle, a curve of the midrib; no ellipse equation is left', () => {
  assert.ok(src.includes('float yn = q.y / (0.47 * grow), qx = q.x - 0.07 * grow * yn * yn'), 'the curve'); assert.ok(src.includes('pow(max(0.0, 1.0 - yn), 0.85) * pow(max(0.0, 1.0 + yn), 0.5) / 1.05'), 'the outline'); assert.ok(src.includes('abs(yn) < 1.0 && abs(qx) < 0.30 * grow * wl'));
  assert.ok(!/\(q\.x \* q\.x\) \/ \(0\.30 \* 0\.30 \* grow \* grow\)/.test(src), 'the ellipse is gone');
  // the outline function in JS (the same arithmetic), to see its shape: zero at both ends, widest between -0.5 and 0, never above 1
  const w = yn => Math.pow(Math.max(0, 1 - yn), 0.85) * Math.pow(Math.max(0, 1 + yn), 0.5) / 1.05; assert.equal(w(1), 0); assert.equal(w(-1), 0); let best = -2, bw = 0; for (let y = -0.99; y < 1; y += 0.01) { const v = w(y); if (v > bw) { bw = v; best = y; } assert.ok(v <= 1.0001, 'never wider than the card: ' + v); } assert.ok(best > -0.5 && best < 0, 'widest at ' + best); assert.ok(bw > 0.9 && bw < 1.0001, 'full width ' + bw);
  assert.ok(w(0.9) < 0.5 * bw && w(0.9) > 0, 'a tip, not a stump');
});
test('every leaf has its own tilt (a hash of its cell) that turns the normal where the leaf is, the lower layer is darker, and the tilt fades with the leaf cards (nearK)', () => {
  assert.ok(src.includes('out vec2 tilt)') && /tilt = vec2\(lh\(cell, 21\.0 \+ fl\), lh\(cell, 25\.0 \+ fl\)\) - 0\.5/.test(src)); assert.ok(src.includes('tone = lh(cell, 13.0 + fl) * (fl > 0.5 ? 0.78 : 1.0)'), 'lower layer darker');
  assert.ok(/if \(lc\.x > 0\.5\) N = normalize\(N \+ vec3\(ltilt\.x, 0\.5 \* ltilt\.y, ltilt\.x \* ltilt\.y\) \* 1\.0 \* nearK\)/.test(src), 'the normal is turned only on a leaf and only as far as the cards are drawn');
});
test('the bark: lighter again; by day the skylight and the sunlit ground add 0.48 / 0.45 / 0.40 of its colour (were 0.30, 0.28, 0.25), less where the sun reaches it, and nothing by night (sun.w small)', () => {
  assert.ok(src.includes('s2l(vec3(0.38, 0.30, 0.22)), s2l(vec3(0.46, 0.40, 0.33))')); assert.ok(src.includes('if (bark) c += col * vec3(0.48, 0.45, 0.40) * smoothstep(0.05, 1.2, sun.w) * (1.0 - 0.6 * sh);'));
  const lum = c => 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2], lin = c => c.map(v => Math.pow(v, 2.2)); assert.ok(lum(lin([0.38, 0.30, 0.22])) > 1.35 * lum(lin([0.31, 0.24, 0.17])), 'the darker bark is at least a third lighter than in round 9');
});
