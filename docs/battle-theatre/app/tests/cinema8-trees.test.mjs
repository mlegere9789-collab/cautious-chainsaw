// Round 8 (DEC-CIN8-5): trees seen from 5 to 15 m. Round 7 left the crowns "a prop at 10 to 30 m: plain trunks, no branches, no leaf cards". What is added is DRAWING only (plausible-procedural, the layer's own marking): the trunk flares at the foot
// and has bark furrows, a few limbs run from the trunk into the crown and show through its gaps (drawn within NEAR_BRANCH_M of the eye), and within about 40 m the crown surface is made of leaves (a cut-out of leaf shapes, per-leaf
// tone) instead of a smooth noisy skin. NOTHING here decides where a tree stands, what species it is or how big it is. Red first: none of it existed.
//   node --test docs/battle-theatre/app/tests/cinema8-trees.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { branchMesh, BRANCH_MESH, BRANCH_COUNT, NEAR_BRANCH_M, TRUNK_RINGS, treeMesh, NEAR_MESH } from '../src/ext/vegetation/gl.mjs';
const src = fs.readFileSync(new URL('../src/ext/vegetation/gl.mjs', import.meta.url), 'utf8');
test('the trunk has a flared foot: five rings, the lowest close together, ending at the top of the trunk', () => {
  assert.deepEqual(TRUNK_RINGS, [0, 0.04, 0.12, 0.4, 1]); const m = treeMesh(NEAR_MESH[0], NEAR_MESH[1], true), ys = new Set(); for (let k = 0; k < NEAR_MESH[0] * TRUNK_RINGS.length; k++) { assert.equal(m.verts[3 * k + 2], 0, 'part 0 = trunk'); ys.add(m.verts[3 * k + 1]); }
  assert.deepEqual([...ys].sort((a, b) => a - b).map(v => +v.toFixed(5)), TRUNK_RINGS);
});
test('the limbs are a valid tube mesh: BRANCH_COUNT limbs of BRANCH_MESH[1] segments round BRANCH_MESH[0] sides, part number 2 + limb, indices in range', () => {
  const [na, ns] = BRANCH_MESH, m = branchMesh(na, ns, BRANCH_COUNT), nv = m.verts.length / 3; assert.equal(nv, BRANCH_COUNT * (ns + 1) * na); assert.equal(m.idx.length / 3, BRANCH_COUNT * ns * na * 2);
  let mx = 0; for (const i of m.idx) mx = Math.max(mx, i); assert.ok(mx < nv && nv < 65536); const parts = new Set();
  for (let k = 0; k < nv; k++) { assert.ok(m.verts[3 * k] >= 0 && m.verts[3 * k] < 1); assert.ok(m.verts[3 * k + 1] >= 0 && m.verts[3 * k + 1] <= 1); parts.add(m.verts[3 * k + 2]); }
  assert.deepEqual([...parts].sort((a, b) => a - b), Array.from({ length: BRANCH_COUNT }, (_, b) => 2 + b)); assert.ok(BRANCH_COUNT >= 5 && BRANCH_COUNT <= 24); assert.ok(NEAR_BRANCH_M >= 40 && NEAR_BRANCH_M <= 90, 'limbs are drawn only near the eye');
});
test('the shader: limbs (part above 1.5) are built in the vertex program, hidden beyond NEAR_BRANCH_M, kept out of the shadow pass and of the crown\u2019s sway flutter, drawn as bark; the crown has leaf cards near the eye; the reveal uniform is read in the crown', () => {
  assert.ok(/m\.z > 1\.5/.test(src), 'a limb branch in the vertex program'); assert.ok(/float trunkR\(/.test(src), 'trunk radius with a flared foot'); assert.ok(src.includes('branchP('), 'the limb path'); assert.ok(src.includes(`${'uNearBranch'}`), 'the limb distance is a uniform');
  assert.ok(src.includes('if (ib.y > keep || m.z < 0.5 || m.z > 1.5) { gl_Position = HID; return; }'), 'no limb (and no trunk) in the shadow pass');
  assert.ok(src.includes('leafCards(') && /float nearK = 1\.0 - smoothstep\(/.test(src), 'leaf cards fade in near the eye'); assert.ok(src.includes('uniform vec4 uReveal;'), 'the reveal uniform'); assert.ok(/uReveal\.w > 0\.0/.test(src), 'and it is read');
  assert.ok(/\['near', 'branch'\]/.test(src) && src.includes('branch: branchMesh('), 'the limb mesh is drawn in the near pass');
});
test('the limbs vanish beyond the eye distance, leaves are cut out only at the rim or in the cluster gaps (the dark inside shows elsewhere), the underside takes the sun through the leaves from its lit side', () => {
  assert.ok(/m\.z > 1\.5 && dist > uNearBranch\) keepOut = 0\.0/.test(src), 'limbs hidden beyond uNearBranch'); // the rule of Round 8 (leaves are cut out only at the rim or in the cluster gaps) stands for a crown seen from outside; Round 11 (DEC-CIN11-6) added that seen from under or inside a crown (the inner face of its shell) the gaps are fewer (cluster gaps only, a higher threshold): both halves are asserted, never a looser one
  assert.ok(/if \(lc\.x < 0\.5 && \(inside \? cg > 0\.93 : \(rim0 > 0\.62 \|\| cg > 0\.76\)\)\) discard;/.test(src), 'gaps between leaves: from outside rim or cluster gaps only, from inside only the cluster gaps above a higher bar');
  assert.ok(src.includes('float back = max(dot(-N, sun.xyz), 0.0);'), 'transmission uses the face turned away from the sun'); assert.ok(/gl\.uniform1f\(U\.uNearBranch, NEAR_BRANCH_M\)/.test(src), 'the distance is uploaded');
});
test('placement and census are still the data\u2019s: the instance buffer layout is the same (stride and attributes)', () => {
  for (const a of ['layout(location=0) in vec3 m;', 'layout(location=1) in vec4 ia;', 'layout(location=2) in vec4 ib;', 'layout(location=3) in float iu;']) assert.ok(src.includes(a), a);
});
