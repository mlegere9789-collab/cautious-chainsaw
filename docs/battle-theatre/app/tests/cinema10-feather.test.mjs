// Round 10 (DEC-CIN10-7, gap G6): the hard edges of the ground cover. The ploughed fields and woodlot floors of the vegetation layer are opaque polygons with the hard edge of the unit's outline (round 9 found they are the "dark polygons" of November).
// The decision (delegated, reversible): a PRESENTATION-ONLY feather inside the outline. A coverage raster of the union of the ground-cover outlines (4 m cells, blurred about 12 m) tells every fragment how deep inside the cover it is; the fragment's opacity
// rises from 0 at the outline to 1 about 10 m inside it. No area is added (nothing is drawn outside an outline), no colour, state or outline of the data changes, the tier overlay draws the polygons exactly, and the layer says so.
//   node --test docs/battle-theatre/app/tests/cinema10-feather.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { buildCoverage, featherAlpha, FEATHER } from '../src/ext/vegetation/coverage.mjs';
const rect = (x0, z0, x1, z1) => [x0, z0, x1, z0, x1, z1, x0, z1];       // the model's ring: x, z pairs (project is the identity here)
const model = rings => ({ units: rings.map((r, i) => ({ id: 'u' + i, cls: 'field', rings: Array.isArray(r[0]) ? r : [r] })) }), ident = (x, z) => [x, z];
const at = (cov, x, z) => { const i = Math.floor((x - cov.x0) / cov.cell), j = Math.floor((z - cov.z0) / cov.cell); return cov.tex[j * cov.nx + i] / 255; };
test('one square unit: 1 deep inside, about one half at its outline, 0 well outside; the ramp inside is monotone; the feather is about 10 m', () => {
  const cov = buildCoverage(model([rect(-100, -100, 100, 100)]), ident, { W: 400, H: 400 }); assert.equal(cov.cell, FEATHER.cell); assert.equal(cov.nx, 100);
  assert.ok(at(cov, 0, 0) > 0.99, 'centre'); const edge = at(cov, 99, 0); assert.ok(edge > 0.35 && edge < 0.65, 'at the outline ' + edge); assert.ok(at(cov, -150, 0) < 0.01 && at(cov, 150, 0) < 0.01, 'far outside'); assert.ok(at(cov, 105, 0) < 0.15 && at(cov, 112, 0) < 0.02, 'just outside');
  let prev = -1; for (let d = 0; d <= 30; d += 2) { const c = at(cov, 100 - 2 - d, 0); assert.ok(c >= prev - 1e-9, 'monotone inwards at ' + d); prev = c; }
  const a = d => featherAlpha(at(cov, 98 - d, 0)); assert.ok(a(0) < 0.3, 'alpha 2 m inside the outline ' + a(0)); assert.ok(a(14) > 0.97, 'alpha 14 m inside ' + a(14)); assert.ok(a(6) > 0.05 && a(6) < 0.97, 'in the ramp at 6 m ' + a(6));
});
test('featherAlpha: 0 at and under the outline value, 1 above the inside value, smooth and monotone between; the same function as the shader\'s smoothstep(edge0, edge1, cov)', () => {
  assert.equal(featherAlpha(0), 0); assert.equal(featherAlpha(FEATHER.edge0), 0); assert.equal(featherAlpha(FEATHER.edge1), 1); assert.equal(featherAlpha(1), 1); let p = 0; for (let c = 0; c <= 1.0001; c += 0.01) { const v = featherAlpha(c); assert.ok(v >= p - 1e-12); p = v; }
  const src = fs.readFileSync(new URL('../src/ext/vegetation/gl.mjs', import.meta.url), 'utf8'); assert.ok(src.includes(`smoothstep(${FEATHER.edge0.toFixed(2)}, ${FEATHER.edge1.toFixed(2)}, cov)`), 'the shader uses the same edges');
});
test('two units that share an edge are one cover: no dip at the seam (the feather is only at the outer edge of the union, never between two grounds)', () => {
  const cov = buildCoverage(model([rect(-100, -100, 0, 100), rect(0, -100, 100, 100)]), ident, { W: 400, H: 400 }); for (const x of [-4, -1, 0, 1, 4]) assert.ok(featherAlpha(at(cov, x, 0)) > 0.97, 'seam at ' + x);
});
test('two units that overlap are one cover too: no hole where both are (the raster is a union, not a count)', () => {
  const cov = buildCoverage(model([rect(-100, -100, 20, 100), rect(-20, -100, 100, 100)]), ident, { W: 400, H: 400 }); for (const x of [-30, -10, 0, 10, 30]) assert.ok(featherAlpha(at(cov, x, 0)) > 0.97, 'overlap at ' + x);
});
test('a hole is not covered (even-odd): the ring inside another is outside the cover', () => {
  const cov = buildCoverage(model([[rect(-100, -100, 100, 100), rect(-30, -30, 30, 30)]]), ident, { W: 400, H: 400 }); assert.ok(at(cov, 0, 0) < 0.01, 'inside the hole'); assert.ok(at(cov, 60, 0) > 0.99, 'in the ring');
});
test('a unit that is not ground cover (a building, a road class not in the classes) adds nothing; a degenerate ring adds nothing and does not throw', () => {
  const m = { units: [{ id: 'a', cls: 'building', rings: [rect(-50, -50, 50, 50)] }, { id: 'b', cls: 'field', rings: [[0, 0, 1, 1]] }, { id: 'c', cls: 'field', rings: [] }] }; const cov = buildCoverage(m, ident, { W: 200, H: 200 }); assert.equal(cov.tex.reduce((a, b) => a + b, 0), 0);
});
test('the product wires it: the coverage is built with the decals, uploaded as an R8 texture on its own unit, read by the decal program (feather off while the tier overlay paints the polygons), drawn blended, and the vegetation notice says so', () => {
  const g = fs.readFileSync(new URL('../src/ext/vegetation/gl.mjs', import.meta.url), 'utf8'), ix = fs.readFileSync(new URL('../src/ext/vegetation/index.mjs', import.meta.url), 'utf8');
  assert.ok(/uniform sampler2D uCov; uniform vec4 uCovG;/.test(g)); assert.ok(/if \(uOverlay > 0\.5\) a = 1\.0;/.test(g), 'the tier overlay is exact'); assert.ok(/if \(a < 0\.01\) discard;/.test(g)); assert.ok(/gl\.enable\(gl\.BLEND\); gl\.blendFunc\(gl\.SRC_ALPHA, gl\.ONE_MINUS_SRC_ALPHA\)/.test(g), 'blended'); assert.ok(/R8/.test(g));
  assert.ok(/coverage = buildCoverage\(model, project, ground\);/.test(ix), 'built with the decals'); assert.ok(/\{ ground, shell: wantShell\(\), coverage, groundIds \}/.test(ix), 'and given to the layer (with the raster of which ground is on top: round 17, tests/d4-seam.test.mjs)'); assert.ok(/feather/i.test(ix), 'said in the layer\'s own words');
});
