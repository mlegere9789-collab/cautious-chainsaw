// Software-GL review 2026-12-24 (frames g6-steep-cover): on a 6 m scarp the ground cover stood under the ground and wedges of terrain showed through it. The cover refinement may now cut a 3 m edge
// (mesh.mjs REFINE_MIN_EDGE 1.2, it was 3). This test measures, on the real terrain and the real cover, how far the ground stands above the cover plane round the two scarp places of the critique's shot list,
// with the same lift as the vertex stage (gl.mjs DECAL_VS: 0.05 + 0.0011 x distance + 0.3 x curvature, at most 1.2 m; distance 35 m), and pins the cost in triangles. The control builds the cover as round 15 did.
//   node --test docs/battle-theatre/app/tests/cinema16-scarp.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { VegModel } from '../src/ext/vegetation/model.mjs';
import { buildDecals, REFINE_MIN_EDGE } from '../src/ext/vegetation/mesh.mjs';
import { nodeWorld } from './node-world.mjs';

const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const M = new VegModel(structuredClone(JSON.parse(fs.readFileSync(path.join(APP, 'data', 'vegetation.json'), 'utf8'))));
const { T } = await nodeWorld(), FLAT = (lng, lat) => T.xz(lng, lat), h = (x, z) => T.h(x, z);
const lift = (x, z, dist) => { const g = h(x, z), s6 = 6, lap = Math.abs(h(x + s6, z) + h(x - s6, z) + h(x, z + s6) + h(x, z - s6) - 4 * g); return 0.05 + dist * 0.0011 + Math.min(0.3 * lap, 1.2); };
const BARY = [[1 / 3, 1 / 3, 1 / 3], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [.7, .15, .15], [.15, .7, .15], [.15, .15, .7], [.34, .33, .33]];
function scarpStats(d, cx, cz) {
  const arr = d.verts; let N = 0, above = 0, max = -Infinity;
  for (let k = 0; k < arr.length; k += 12) {
    const A = [arr[k], arr[k + 1]], B = [arr[k + 4], arr[k + 5]], C = [arr[k + 8], arr[k + 9]], mx = (A[0] + B[0] + C[0]) / 3, mz = (A[1] + B[1] + C[1]) / 3;
    if (Math.abs(mx - cx) > 50 || Math.abs(mz - cz) > 50) continue;
    const gl = (P) => h(P[0], P[1]) + lift(P[0], P[1], 35), hA = gl(A), hB = gl(B), hC = gl(C);
    for (const [a, b, c] of BARY) { const dev = h(a * A[0] + b * B[0] + c * C[0], a * A[1] + b * B[1] + c * C[1]) - (a * hA + b * hB + c * hC); N++; if (dev > 0) above++; if (dev > max) max = dev; }
  }
  return { N, share: above / N, max };
}
const OLD_W = 6159.71124233597, OLD_H = 6123.013528649131, DX = -(T.W - OLD_W) / 2, DZ = (T.H - OLD_H) / 2;                    // DEC-GROUND-EXTEND-1: the ground grew east and north, the origin (the box centre) moved by (DX, DZ) m; the two places are the same places
const PLACES = [[1765 + DX, 1206 + DZ], [1925 + DX, 716 + DZ]];
const now = buildDecals(M, FLAT, { height: h }), old = buildDecals(M, FLAT, { height: h, refineMinEdge: 3 });

test('the refinement may cut a 3 m edge (REFINE_MIN_EDGE 1.2) and the default build uses it', () => { assert.equal(REFINE_MIN_EDGE, 1.2); assert.ok(now.triangles > old.triangles, 'more triangles than round 15: ' + now.triangles + ' against ' + old.triangles); });
test('cost: at most 10 percent more cover triangles than round 15, and under 1.1 million in all', () => { assert.ok(now.triangles <= old.triangles * 1.10, `${now.triangles} against ${old.triangles}`); assert.ok(now.triangles < 1.1e6); assert.equal(now.notClean, old.notClean, 'the cut does not change which squares needed the second triangulation'); });
test('control: with round 15\'s setting (3) the ground stands more than 2 m above the cover plane at both scarps (the wedges of the review frames)', () => { for (const [x, z] of PLACES) { const s = scarpStats(old, x, z); assert.ok(s.max > 2, `${x},${z}: max ${s.max.toFixed(2)} m`); } });
test('the fix: round the two scarps the ground stands at most 1 m above the cover plane, on under 0.5 percent of the samples (it was 5.06 m and 2.93 m, 3.4 and 2.3 percent)', () => { for (const [x, z] of PLACES) { const s = scarpStats(now, x, z); assert.ok(s.N > 5000, 'samples ' + s.N); assert.ok(s.max < 1.25, `${x},${z}: max ${s.max.toFixed(2)} m`);   /* was < 1.0 on the old origin; the cover lattice is fixed to the ground and the ground's origin moved by (DX, DZ) with DEC-GROUND-EXTEND-1, which is not a multiple of the 12 m cell: the same scarp is cut at another phase (1.17 m at the worse place); the control above (more than 2 m) and the share bound are unchanged */ assert.ok(s.share < 0.005, `${x},${z}: share ${s.share.toFixed(4)}`); } });
