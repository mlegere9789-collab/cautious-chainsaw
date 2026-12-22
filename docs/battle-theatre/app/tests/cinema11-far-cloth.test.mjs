// Round 11 (DEC-CIN11-2): the far cloth of a bearer, beyond the figure levels. A strip of FAR_CLOTH.cols quads displaced by the near cloth's own flagCloth(), coloured by flagAlb() (the real pattern), a staff quad, the impostor's own dither for the
// hand-over, the baked slab dropped from the impostor; the same numbers in the WebGL2 and the WebGPU programs.
//   node --test docs/battle-theatre/app/tests/cinema11-far-cloth.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { FAR_CLOTH, farClothVertices, bearerList } from '../src/crowd/far-cloth.mjs';
import { CLOTH_VS, CLOTH_FS, IMP_FS, HEAD } from '../src/crowd/shaders-gl.mjs';
import { wgsl } from '../src/crowd/shaders-wgsl.mjs';
import { MAT } from '../src/figures3d/palette.mjs';
import fs from 'node:fs';
const W = wgsl('/*common*/'), GPU = fs.readFileSync(new URL('../src/crowd/gpu.mjs', import.meta.url), 'utf8'), GL = fs.readFileSync(new URL('../src/crowd/gl.mjs', import.meta.url), 'utf8');

test('the list of bearers: exactly the figures whose variant has a flag kind', () => {
  const inst = new Uint32Array(4 * 6), varInfo = new Uint16Array(4 * 3); varInfo[1 * 4 + 3] = 1 << 8; varInfo[2 * 4 + 3] = (4 << 8) | 1;      // variant 1: national colour, variant 2: battle flag of an army-1 unit
  [0, 1, 2, 0, 1, 0].forEach((v, i) => { inst[i * 4] = v | (7 << 16); });
  assert.deepEqual([...bearerList(inst, varInfo, 6)], [1, 2, 4]); assert.deepEqual([...bearerList(inst, varInfo, 0)], []);
  assert.equal(farClothVertices(), FAR_CLOTH.cols * 6 + 6); assert.ok(FAR_CLOTH.cols >= 4 && FAR_CLOTH.top === 2.6);
});
test('both programs use the near cloth\'s own functions, the same strip, the same hand-over dither and the same staff', () => {
  for (const [name, t] of [['glsl', CLOTH_VS + CLOTH_FS], ['wgsl', W.slice(W.indexOf('vs_cloth') - 20)]]) {
    assert.match(t, /flagCloth\(/, name); assert.match(t, /flagAlb\(/, name); assert.match(t, new RegExp(`\\b${FAR_CLOTH.cols * 6}u?\\b`), name + ' the cloth vertices'); assert.match(t, /ign\(/, name); assert.match(t, new RegExp(String(MAT.WOOD)), name + ' staff material');
    assert.ok(t.includes(FAR_CLOTH.top.toFixed(2)) && t.includes(FAR_CLOTH.staffW.toFixed(3)), name + ' the numbers');
  }
});
test('the impostor drops the baked slab of a bearer in both programs (the national, the battle and the gap cloth), and nothing else', () => {
  assert.match(IMP_FS, new RegExp(`mat == ${MAT.FLAG_WHITE} \\|\\| mat == ${MAT.FLAG_RED} \\|\\| mat == ${MAT.GAP}`)); assert.match(IMP_FS, /\(vW\.w >> 16u\) & 255u\) > 0u/);
  const i = W.indexOf('fn fs_imp'); assert.match(W.slice(i, W.indexOf('struct COut')), new RegExp(`mat == ${MAT.FLAG_WHITE} \\|\\| mat == ${MAT.FLAG_RED} \\|\\| mat == ${MAT.GAP}`));
});
test('the passes are wired: GL binds the bearer texture and draws one instance per bearer after the impostors; WebGPU adds binding 9 to the layout and every group, a pipeline and the draw', () => {
  assert.match(GL, /bear: 24/); assert.match(GL, /drawArraysInstanced\(gl\.TRIANGLES, 0, farClothVertices\(\), this\.nBear\)/); assert.match(GL, /set\('uBear', U\.bear\)/);
  assert.match(GPU, /e\(9, G\.VERTEX/); assert.match(GPU, /binding: 9, resource: this\.tex\.bear/); assert.match(GPU, /entryPoint: 'vs_cloth'/); assert.match(GPU, /p\.draw\(farClothVertices\(\), this\.S\.bear\.length\)/);
  assert.match(W, /@group\(1\) @binding\(9\) var bearT: texture_2d<u32>/);
});
test('the hoist and fly the far cloth uses are the near cloth\'s (the owner\'s 6 ft by 6 ft for the infantry colours): it reads FL_HOIST and FL_FLY of the kind', () => {
  assert.match(CLOTH_VS, /FL_HOIST\[fk\]/); assert.match(CLOTH_VS, /FL_FLY\[fk\]/); assert.match(W, /FL_HOIST\[fk\]/); assert.match(HEAD, /FL_HOIST/);
});
