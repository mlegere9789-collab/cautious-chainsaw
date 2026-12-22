// Round 9 (DEC-CIN9-5): trees at 5 to 40 m and past 20 m. Twigs leave the limbs (drawn with them, within NEAR_BRANCH_M), a trunk in shade is no longer near black (the sky and ground light it: the ambient share of bark 0.5 -> 0.82, a lighter bark), and the rim of a crown past
// the leaf cards is scalloped by clusters of leaves instead of the smooth edge of a lobed ball. DRAWING only: where a tree stands, its species, height and radius, and the census are the data's. The shader text is compiled natively in tests/vegetation-glsl.py.
//   node --test docs/battle-theatre/app/tests/cinema9-trees.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { branchMesh, BRANCH_MESH, BRANCH_COUNT, LIMB_COUNT, TWIG_COUNT, NEAR_BRANCH_M } from '../src/ext/vegetation/gl.mjs';
const src = fs.readFileSync(new URL('../src/ext/vegetation/gl.mjs', import.meta.url), 'utf8');
test('seven limbs and fourteen twigs: BRANCH_COUNT is their sum, the tube mesh has a part number for each (2 + b), 64 triangles a tube (round 10: 8 sides), and the whole is far under the index limit', () => {
  assert.equal(LIMB_COUNT, 7); assert.equal(TWIG_COUNT, 14); assert.equal(BRANCH_COUNT, 21); const [na, ns] = BRANCH_MESH, m = branchMesh(na, ns, BRANCH_COUNT);
  assert.equal(m.idx.length / 3, BRANCH_COUNT * ns * na * 2); assert.equal(m.idx.length / 3, 1344); /* round 10: 8 sides (it was 5) */ assert.ok(m.verts.length / 3 < 65536); const parts = new Set(); for (let k = 0; k < m.verts.length / 3; k++) parts.add(m.verts[3 * k + 2]);
  assert.deepEqual([...parts].sort((a, b) => a - b), Array.from({ length: BRANCH_COUNT }, (_, b) => 2 + b)); assert.ok(NEAR_BRANCH_M <= 90);
});
test('the shader: limbs are built by one function (limbAxis) that the twigs use for their parent; a twig starts on its parent limb between 36 and 78 percent of its length and is a third as thick; the limbs are still the first NB of the parts', () => {
  assert.ok(src.includes('vec3 limbAxis(float b, float s,') && src.includes('if (b < NB) c = limbAxis(b, s'), 'limbs by limbAxis'); assert.ok(src.includes('float s0 = 0.36 + 0.42 * hs') && src.includes('c0 = limbAxis(pb, s0'), 'a twig leaves its parent at 36 to 78 percent');
  assert.ok(src.includes('rad = r0 * 0.33 *'), 'a third of the thickness'); assert.ok(src.includes('const float NB = ${LIMB_COUNT}.0;'), 'NB is the limb count, not the mesh\'s tube count'); assert.ok(src.includes('float pb = mod(j, NB)') || src.includes('pb = mod(j, NB)'), 'twig j has limb j mod NB for its parent');
  assert.ok(src.includes('L = r * (0.2 + 0.14 * hl)'), 'a twig is a fifth to a third of the crown radius long: it ends inside the crown');
});
test('twigs are drawn as bark, hidden beyond the same eye distance as the limbs and left out of the shadow pass and the sway flutter, exactly like them (part above 1.5)', () => {
  assert.ok(/m\.z > 1\.5 && dist > uNearBranch\) keepOut = 0\.0/.test(src)); assert.ok(src.includes('if (ib.y > keep || m.z < 0.5 || m.z > 1.5) { gl_Position = HID; return; }')); assert.ok(src.includes('bool bark = vPart < 0.5 || vPart > 1.5;'));
});
test('a trunk in shade is lit: the ambient share of bark is 0.82 (it was 0.5) and the bark is lighter; the leaves keep their own ambient term', () => {
  assert.ok(src.includes('float ao = bark ? 0.82 : (0.5 + 0.5 * vV);')); assert.ok(src.includes('s2l(vec3(0.38, 0.30, 0.22)), s2l(vec3(0.46, 0.40, 0.33))'), 'a lighter bark'); assert.ok(!src.includes('float ao = bark ? 0.5'), 'the old term is gone');
  assert.ok(src.includes('if (bark) c += col * vec3(0.48, 0.45, 0.40) * smoothstep(0.05, 1.2, sun.w) * (1.0 - 0.6 * sh);'), 'the skylight and ground bounce on a trunk: in daylight, less where the sun reaches it (night is untouched: sun.w is small)');
});
test('the rim of a crown past the leaf cards is scalloped by leaf clusters (fixed to the tree, fading out far off); it acts at the rim only, never on the face turned to the eye', () => {
  assert.ok(src.includes('if (rim > 0.45 && sc < (rim - 0.45) * 1.25 * (1.0 - smoothstep(160.0, 420.0, dC))) discard;'), 'rim above 0.45, a threshold that rises with the rim, fading from 160 to 420 m');
  const inside = src.indexOf('0.6 * vn3(vWp * 0.95 + seed * 3.0)'), leaf = src.indexOf('else {\n    vec3 look = uSpC[sp];'); assert.ok(inside > leaf && leaf > 0, 'inside the crown branch of the fragment shader, not the bark');
});
