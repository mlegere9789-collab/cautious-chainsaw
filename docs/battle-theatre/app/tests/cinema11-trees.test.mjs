// Round 11 (DEC-CIN11-6, gap G2): the far crown is a finer shell (12 x 6: 144 triangles for the 64 of the earlier 8 x 4; the cost is measured and stated in the decision), and a crown seen from under it or from inside it (the inner face of its shell)
// is a roof of leaves with few gaps and in shade, not a stipple of sky.
//   node --test docs/battle-theatre/app/tests/cinema11-trees.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { treeMesh, FAR_MESH, NEAR_MESH } from '../src/ext/vegetation/gl.mjs';
test('the far crown: 12 x 6, 144 triangles (was 8 x 4, 64): a rim of twelve lobes, closed ring, no trunk', () => {
  assert.deepEqual(FAR_MESH, [12, 6]); const m = treeMesh(FAR_MESH[0], FAR_MESH[1], false), old = treeMesh(8, 4, false);
  assert.equal(m.idx.length / 3, 12 * 6 * 2); assert.equal(old.idx.length / 3, 64); assert.ok(m.idx.length / 3 / (old.idx.length / 3) < 2.3, 'the cost of a far crown is 2.25 times the earlier one');
  assert.deepEqual(NEAR_MESH, [16, 11]);
});
test('the inner face of a crown: few gaps, in shade; the outer face keeps its rule', () => {
  const s = fs.readFileSync(new URL('../src/ext/vegetation/gl.mjs', import.meta.url), 'utf8');
  assert.match(s, /bool inside = dot\(N, V\) < 0\.0;/); assert.match(s, /lc\.x < 0\.5 && \(inside \? cg > 0\.93 : \(rim0 > 0\.62 \|\| cg > 0\.76\)\)/); assert.match(s, /if \(inside\) col \*= 0\.66;/);
  assert.ok(s.indexOf('bool inside') < s.indexOf('cg > 0.93') && s.indexOf('cg > 0.93') < s.indexOf('if (inside) col'));
});
