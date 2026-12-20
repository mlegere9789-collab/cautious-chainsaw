// Round 6 (cinema): the table of first visits is read smoothly, so the trampled ground has an organic edge instead of the 8 m lattice. The JS function is the reference, the GLSL in gl.mjs and shell.mjs the port.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { makeGrid, NEVER, visitSoft, cellTrampled, VISIT_SOFT } from '../src/ext/vegetation/plan.mjs';
const HERE = path.dirname(fileURLToPath(import.meta.url)), SRC = f => fs.readFileSync(path.join(HERE, '../src/ext/vegetation', f), 'utf8');
const grid = () => makeGrid(800, 800, 8);
const set = (g, i, j, v) => { g.visit[j * g.nx + i] = v; };
const sample = (g, t, x, z) => visitSoft(g, t, x, z);
test('a cell nobody walked on is 0, a cell walked on long ago is 1, and the ramp is the old smoothstep over 25 minutes', () => {
  assert.equal(cellTrampled(NEVER, 1e6), 0); assert.equal(cellTrampled(100, 100), 0); assert.equal(cellTrampled(100, 125), 1); assert.equal(cellTrampled(100, 112.5), 0.5); assert.equal(cellTrampled(100, 50), 0);
  const g = grid(); assert.equal(sample(g, 1e5, 3, 3), 0, 'an empty table tramples nothing'); g.visit.fill(10); assert.equal(sample(g, 1e5, 3, 3), 1); assert.equal(sample(g, 5, 3, 3), 0, 'not yet');
});
test('at the centre of a cell whose neighbours agree the value is the cell\'s own; the value is always inside [0, 1]', () => {
  const g = grid(); g.visit.fill(10); const cx = g.x0 + 20.5 * g.cell, cz = g.z0 + 30.5 * g.cell;
  for (const t of [0, 10, 15, 22, 40]) { const v = sample(g, t, cx, cz); assert.ok(Math.abs(v - cellTrampled(10, t)) < 1e-12); }
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647; for (let k = 0; k < g.visit.length; k++) g.visit[k] = rnd() < 0.5 ? NEVER : rnd() * 100;
  for (let k = 0; k < 2000; k++) { const v = visitSoft(g, rnd() * 130, g.x0 + rnd() * g.W, g.z0 + rnd() * g.H, (rnd() - .5) * 9, (rnd() - .5) * 9); assert.ok(v >= 0 && v <= 1); }
});
test('the extent is kept: across a straight edge between walked and unwalked cells the value is 0.5 on the edge itself, rises monotonically and is never outside the two cells\' values', () => {
  const g = grid(); for (let j = 0; j < g.nz; j++) for (let i = 50; i < g.nx; i++) set(g, i, j, 0); const edgeX = g.x0 + 50 * g.cell, z = 0;
  assert.ok(Math.abs(sample(g, 1e5, edgeX, z) - 0.5) < 1e-9, 'half way on the edge: ' + sample(g, 1e5, edgeX, z));
  let last = -1; for (let d = -12; d <= 12; d += 0.5) { const v = sample(g, 1e5, edgeX + d, z); assert.ok(v >= last - 1e-12, 'monotone'); last = v; }
  assert.equal(sample(g, 1e5, edgeX - 8, z), 0); assert.equal(sample(g, 1e5, edgeX + 8, z), 1, 'a whole cell inside the walked side is fully trampled, so the front moves at most half a cell');
});
test('the staircase is gone: along a diagonal edge of 8 m steps the nearest-cell read jumps by the whole value, the soft read by a small fraction of it between points 1 m apart', () => {
  const g = grid(); for (let j = 0; j < g.nz; j++) for (let i = 0; i < g.nx; i++) if (i + j > 100) set(g, i, j, 0);
  let maxSoft = 0, maxNearest = 0; const near = (x, z) => cellTrampled(g.visit[Math.floor((z - g.z0) / g.cell) * g.nx + Math.floor((x - g.x0) / g.cell)], 1e5);
  for (let x = -60; x < 60; x += 1) for (let z = -60; z < 60; z += 1) { maxSoft = Math.max(maxSoft, Math.abs(sample(g, 1e5, x + 1, z) - sample(g, 1e5, x, z)), Math.abs(sample(g, 1e5, x, z + 1) - sample(g, 1e5, x, z))); maxNearest = Math.max(maxNearest, Math.abs(near(x + 1, z) - near(x, z)), Math.abs(near(x, z + 1) - near(x, z))); }
  assert.equal(maxNearest, 1); assert.ok(maxSoft < 0.25, 'soft read steps at most ' + maxSoft.toFixed(3) + ' per metre');
});
test('what the table says is not changed: the read depends on the table only through its cells, and a time before every first visit gives exactly 0 everywhere', () => {
  const g = grid(); for (let k = 0; k < g.visit.length; k += 3) g.visit[k] = 500 + (k % 97);
  for (let k = 0; k < 500; k++) assert.equal(visitSoft(g, 400, g.x0 + (k * 13.7) % g.W, g.z0 + (k * 29.3) % g.H, 2, -3), 0);
});
test('the GLSL is the port: the decal and shell programs read the table through visitSoft with the same ramp and bend, and neither reads it without filtering any more', () => {
  const gl = SRC('gl.mjs'), shell = SRC('shell.mjs');
  assert.doesNotMatch(gl, /textureLod\(uVisit/); assert.doesNotMatch(shell, /textureLod\(uVisit/);
  assert.match(gl, /float trV = \(uVisitOn > 0\.5 && ground\) \? visitSoft\(uVisit, uGrid, uT, xz\) : 0\.0;/); assert.match(shell, /float trV = \(uVisitOn > 0\.5\) \? visitSoft\(uVisit, uGrid, uT, xz\) : 0\.0;/);
  assert.match(gl, new RegExp(`smoothstep\\(v, v \\+ ${VISIT_SOFT.ramp}\\.0, t\\)`)); assert.match(gl, new RegExp(`vn2\\(xz \\* ${VISIT_SOFT.bendFreq}\\)`)); assert.match(gl, new RegExp(`- 0\\.5\\) \\* ${VISIT_SOFT.bendM}\\.0`));
  assert.match(gl, /v < 1\.0e8 \?/, 'a cell nobody walked on counts as 0');
  assert.match(gl, /f = f \* f \* \(3\.0 - 2\.0 \* f\);/, 'the cubic blend, as the JS'); assert.match(gl, /\* vec2\(sz\) - 0\.5;/, 'cell centres, as the JS'); assert.match(gl, /visitCell\(tex, i0 \+ ivec2\(1, 1\), sz, t\)/, 'all four cells');
});
test('at and beyond the edge of the table the read is the nearest cell (clamped), never undefined or NaN', () => {
  const g = grid(); g.visit.fill(10);
  for (const [x, z] of [[g.x0, g.z0], [g.x0 + g.W - 0.01, g.z0 + g.H - 0.01], [g.x0 - 20, 0], [0, g.z0 + g.H + 20], [g.x0 + g.W + 5, g.z0 - 5]]) { const v = visitSoft(g, 1e5, x, z, 4, -4); assert.equal(v, 1, `(${x}, ${z})`); }
});
