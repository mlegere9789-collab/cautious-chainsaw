// Round 7 (DEC-CIN7-2): the crowns. What is checked in node: every species the vegetation data names has a look entry (none falls to the default unseen), the look parameters are in the range the shader's lobes are
// built for, the meshes are valid (indices in range, a closed grid, 16-bit indices), the triangle budget of the near and far levels is what the report says, the count of instances and the placement are those of the data
// (placeTrees is untouched: the census is the same), and the shader text keeps the contract the layer relies on (the same attributes, the species colour arrays, the lobes in both the colour and the shadow program).
//   node --test docs/battle-theatre/app/tests/cinema-trees.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { SPECIES_LOOK, DEFAULT_LOOK, NEAR_MESH, FAR_MESH, TRUNK_RINGS, treeMesh } from '../src/ext/vegetation/gl.mjs';
import { SHAPES } from '../src/ext/vegetation/model.mjs';
const data = JSON.parse(fs.readFileSync(new URL('../data/vegetation.json', import.meta.url), 'utf8')), src = fs.readFileSync(new URL('../src/ext/vegetation/gl.mjs', import.meta.url), 'utf8');
test('every species of the vegetation data has a look entry in range, and the table names no species the data does not have', () => {
  const names = Object.keys(data.species); assert.ok(names.length >= 14);
  for (const n of names) { const L = SPECIES_LOOK[n]; assert.ok(L, `${n} has a look`); assert.equal(L.length, 3); assert.ok(L[0] >= 0.1 && L[0] <= 0.36, `${n} lobe amplitude ${L[0]}`); assert.ok(L[1] >= 0.8 && L[1] <= 1.5, `${n} lobe scale ${L[1]}`); assert.ok(L[2] >= 0 && L[2] <= 0.3, `${n} openness ${L[2]}`); assert.ok(SHAPES.includes(data.species[n].shape), `${n}: shape ${data.species[n].shape}`); }
  for (const n of Object.keys(SPECIES_LOOK)) assert.ok(names.includes(n), `${n} is a species of the data`); assert.equal(DEFAULT_LOOK.length, 3);
  assert.ok(Object.keys(data.species).length <= 24, 'the shader arrays hold 24 species');
});
test('the shape classes read as they should: conifers are dense and tiered, tulip poplars smooth, walnut and locust airy', () => {
  assert.ok(SPECIES_LOOK.red_cedar[2] < SPECIES_LOOK.black_locust[2]); assert.ok(SPECIES_LOOK.tulip_poplar[0] < SPECIES_LOOK.oak[0]); assert.ok(SPECIES_LOOK.black_walnut[2] > SPECIES_LOOK.oak[2]);
});
test('the tree meshes are valid grids and the triangle budget is the one reported', () => {
  for (const [nm, [na, nc], trunk] of [['near', NEAR_MESH, true], ['far', FAR_MESH, false]]) {
    const m = treeMesh(na, nc, trunk), nv = m.verts.length / 3; assert.equal(nv, na * (nc + 1) + (trunk ? TRUNK_RINGS.length * na : 0), nm + ' vertices'); assert.ok(m.idx.length % 3 === 0); let mx = 0; for (const i of m.idx) mx = Math.max(mx, i); assert.ok(mx < nv && nv < 65536, nm + ' indices in range, 16 bits');
    assert.equal(m.idx.length / 3, 2 * na * nc + (trunk ? 2 * na * (TRUNK_RINGS.length - 1) : 0), nm + ' triangles');
    for (let k = 0; k < nv; k++) { assert.ok(m.verts[3 * k] >= 0 && m.verts[3 * k] < 1); assert.ok(m.verts[3 * k + 1] >= 0 && m.verts[3 * k + 1] <= 1); }
  }
  assert.deepEqual(NEAR_MESH, [16, 11]); assert.deepEqual(FAR_MESH, [12, 6]);
});
test('the shader keeps the layer\'s contract: same attributes and species colour arrays, the lobes are in the colour and the shadow programs, the shadow reads the look table', () => {
  for (const a of ['layout(location=0) in vec3 m;', 'layout(location=1) in vec4 ia;', 'layout(location=2) in vec4 ib;', 'layout(location=3) in float iu;']) assert.ok(src.includes(a), a);
  assert.ok(src.includes('uniform vec3 uSpA[24]; uniform vec3 uSpB[24]; uniform vec3 uSpC[24];')); assert.ok(/TREE_SHADOW_VS = `\$\{TREE_VS_BODY\}/.test(src), 'the shadow caster is the same crown as the colour pass'); assert.ok((src.match(/gl\.uniform3fv\(U\.uSpC, this\.spC\)/g) || []).length >= 2, 'the look table is uploaded to the colour program and to the shadow program');
  assert.ok(src.includes('crownP(') && src.includes('vn3('), 'lobes');
});
test('placement and census are not touched: the placement code and the data of the layer are byte-identical to the last commit', async () => {
  const { execFileSync } = await import('node:child_process'); const root = new URL('../../../../', import.meta.url).pathname;
  for (const f of ['docs/battle-theatre/app/src/ext/vegetation/model.mjs', 'docs/battle-theatre/app/src/ext/vegetation/mesh.mjs', 'docs/battle-theatre/app/data/vegetation.json']) { const d = execFileSync('git', ['diff', '--stat', 'HEAD', '--', f], { cwd: root }).toString(); assert.equal(d.trim(), '', `${f} is unchanged`); }
});
