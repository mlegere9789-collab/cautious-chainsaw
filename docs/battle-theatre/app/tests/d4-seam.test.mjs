// Software-GL review 2026-12-24, defect D4 (staged patch visual-d4-d7): the seams between two grounds of the vegetation layer. DEC-CIN10-7 feathered the OUTER edge of the cover and left the seam between two grounds hard ("a blend there would
// need the neighbour's colour: a per-unit mask is the next step"): a woodlot floor beside a field was a dark polygon with a straight edge (at night a black slab under a wood; in November a dark-brown mass with a hard tan wedge).
// This is the next step: coverage.mjs buildGroundIds (which ground is on top at each 4 m cell), seamShare (the share of the neighbourhood that is another ground) and the shader that mixes toward the neighbour's colour.
//   node --test docs/battle-theatre/app/tests/d4-seam.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { buildGroundIds, seamShare, SEAM, buildCoverage } from '../src/ext/vegetation/coverage.mjs';
import { LAYER } from '../src/ext/vegetation/mesh.mjs';
const rect = (x0, z0, x1, z1) => [x0, z0, x1, z0, x1, z1, x0, z1], ident = (x, z) => [x, z];
const model = us => ({ units: us.map((u, i) => ({ id: 'u' + i, cls: u.cls || 'field', rings: [u.ring] })) });
const at = (ids, x, z) => ids.tex[Math.floor((z - ids.z0) / ids.cell) * ids.nx + Math.floor((x - ids.x0) / ids.cell)] - 1;
const G = { W: 400, H: 400 };
const src = f => fs.readFileSync(new URL('../src/ext/vegetation/' + f, import.meta.url), 'utf8');

test('buildGroundIds: each cell holds the index of the unit drawn there (index + 1, 0 where nothing is drawn); two touching grounds meet on the line between them', () => {
  const ids = buildGroundIds(model([{ ring: rect(-100, -100, 0, 100) }, { ring: rect(0, -100, 100, 100) }]), ident, G);
  assert.equal(ids.cell, SEAM.cell); assert.equal(ids.tex.constructor, Uint16Array); assert.equal(at(ids, -50, 0), 0); assert.equal(at(ids, 50, 0), 1); assert.equal(at(ids, -150, 0), -1, 'nothing outside'); assert.equal(at(ids, 50, 150), -1);
  assert.equal(at(ids, -2, 0), 0); assert.equal(at(ids, 2, 0), 1);
});
test('buildGroundIds: where two grounds overlap the one that is drawn on top wins (the higher layer, then the later unit): a woodlot floor over a field, the later of two fields', () => {
  assert.ok(LAYER.woods > LAYER.field);
  const a = buildGroundIds(model([{ ring: rect(-100, -100, 100, 100), cls: 'woods' }, { ring: rect(-50, -50, 50, 50), cls: 'field' }]), ident, G); assert.equal(at(a, 0, 0), 0, 'the wood (layer 3) is over the field (layer 0) whatever the order'); assert.equal(at(a, 80, 0), 0);
  const b = buildGroundIds(model([{ ring: rect(-100, -100, 100, 100) }, { ring: rect(-50, -50, 50, 50) }]), ident, G); assert.equal(at(b, 0, 0), 1, 'same layer: the later unit'); assert.equal(at(b, 80, 0), 0);
});
test('buildGroundIds: only the first ring is the ground (the decal mesh has no hole: mesh.mjs), a degenerate ring adds nothing and does not throw, a unit with no ring is skipped', () => {
  const m = { units: [{ id: 'a', cls: 'field', rings: [rect(-100, -100, 100, 100), rect(-30, -30, 30, 30)] }, { id: 'b', cls: 'field', rings: [[0, 0, 1, 1]] }, { id: 'c', cls: 'field', rings: [] }, { id: 'd', cls: 'field' }] };
  const ids = buildGroundIds(m, ident, G); assert.equal(at(ids, 0, 0), 0, 'the hole is not cut out'); assert.equal(at(ids, 60, 0), 0); assert.equal(ids.tex.filter(v => v === 2).length, 0);
  assert.throws(() => buildGroundIds({ units: new Array(65535).fill({ cls: 'field', rings: [] }) }, ident, G), RangeError);
});
test('seamShare: 0 deep inside a ground, one half on the line between two grounds, never above SEAM.maxShare, 0 again farther than SEAM.far from the other ground; symmetric about the line', () => {
  const ids = buildGroundIds(model([{ ring: rect(-100, -100, 0, 100) }, { ring: rect(0, -100, 100, 100) }]), ident, G);
  const left = x => seamShare(ids, x, 3.3, 0), right = x => seamShare(ids, x, 3.3, 1);
  assert.equal(left(-40).share, 0); assert.equal(left(-SEAM.far - 3).share, 0); assert.equal(right(SEAM.far + 3).share, 0);
  for (const x of [-0.7, -0.2]) { const s = left(x); assert.ok(s.share > 0.38 && s.share <= 0.62, 'at the line ' + JSON.stringify(s)); assert.ok(s.mix > 0.38 && s.mix <= SEAM.maxShare); }
  for (const x of [0.2, 0.7]) { const s = right(x); assert.ok(s.share > 0.38 && s.share <= 0.62, 'from the other side ' + JSON.stringify(s)); }
  let prev = 1; for (let x = -1; x >= -SEAM.far - 1; x -= 1) { const s = left(x).share; assert.ok(s <= prev + 1e-9, 'falls away from the line at ' + x); prev = s; } assert.ok(left(-5).share > 0 && left(-5).share < left(-1).share, 'a ramp, not a step');
  for (const d of [-9, -6, -3, -1, 1, 3, 6, 9]) assert.ok(left(d).mix <= SEAM.maxShare + 1e-12 && right(-d).mix <= SEAM.maxShare + 1e-12);
});
test('seamShare: ground with nothing beside it (the outer edge of the cover: the feather\'s) is not a seam; a small island of one ground inside another goes over to its neighbour by at most SEAM.maxShare', () => {
  const edge = buildGroundIds(model([{ ring: rect(-100, -100, 0, 100) }]), ident, G); for (const x of [-30, -3, -0.5]) assert.equal(seamShare(edge, x, 0, 0).share, 0, 'outer edge at ' + x);
  const isl = buildGroundIds(model([{ ring: rect(-100, -100, 100, 100) }, { ring: rect(-3, -3, 3, 3), cls: 'woods' }]), ident, G); const s = seamShare(isl, 0, 0, 1); assert.ok(s.share > 0.3 && s.mix <= SEAM.maxShare, 'a small island looks mostly toward its neighbour: ' + s.share);
  const all = { tex: new Uint16Array(100 * 100).fill(1), nx: 100, nz: 100, x0: -200, z0: -200, cell: 4 }; const t = seamShare(all, 0, 0, 7); assert.equal(t.share, 1, 'every tap is another ground'); assert.equal(t.mix, SEAM.maxShare, 'capped: an island never turns wholly into its neighbour');
});
test('the colour is continuous across the seam: the mix of the shader (own colour toward the neighbour\'s by seamShare.mix) has no step on the line, where the old hard edge had the whole difference (negative control)', () => {
  const ids = buildGroundIds(model([{ ring: rect(-100, -100, 0, 100), cls: 'woods' }, { ring: rect(0, -100, 100, 100) }]), ident, G), A = 0.12, B = 0.55;       // a woodlot floor beside a field, luminance
  const colour = (x, soften) => { const own = x < 0 ? 0 : 1, c = own === 0 ? A : B, o = own === 0 ? B : A, m = soften ? seamShare(ids, x, 3.3, own).mix : 0; return c + (o - c) * m; };
  let worstNew = 0, worstOld = 0; for (let x = -20; x < 20; x += 0.25) { worstNew = Math.max(worstNew, Math.abs(colour(x + 0.25, true) - colour(x, true))); worstOld = Math.max(worstOld, Math.abs(colour(x + 0.25, false) - colour(x, false))); }
  assert.ok(Math.abs(worstOld - (B - A)) < 1e-9, 'control: the hard edge is a step of the whole difference ' + worstOld); assert.ok(worstNew < 0.35 * (B - A), `the blended seam has no step: largest jump of a quarter metre ${worstNew.toFixed(3)} against ${(B - A).toFixed(3)}`);
  assert.ok(Math.abs(colour(-0.1, true) - colour(0.1, true)) < 0.12 * (B - A), 'the two sides of the line agree');
  const none = buildGroundIds(model([{ ring: rect(-100, -100, 0, 100), cls: 'woods' }]), ident, G); assert.equal(seamShare(none, -1, 0, 0).mix, 0, 'control: with no neighbour recorded nothing is blended');
});
test('the shader repeats the arithmetic of seamShare (the same rings, weights, cap and angles), reads the ids from a usampler2D, and is off while the tier overlay paints or the feather switch is off', () => {
  const g = src('gl.mjs');
  assert.match(g, /uniform highp usampler2D uIds; uniform vec4 uIdG;/); assert.ok(g.includes('0.7853982 + 0.3926991'), 'taps at k * 45 degrees + 22.5'); assert.ok(g.includes('wt = r == 0 ? 0.5 : 1.0'), 'weights 1/2 on the far ring, 1 on the near'); assert.ok(g.includes('min(cnt / 12.0, ${SEAM.maxShare.toFixed(2)})'), 'over the total weight 12, capped');
  assert.ok(g.includes('R = r == 0 ? ${SEAM.far.toFixed(1)} : ${SEAM.near.toFixed(1)}'), 'rings from SEAM'); assert.equal(8 * 0.5 + 8 * 1, 12);
  assert.match(g, /if \(uIdG\.z <= 0\.0 \|\| uOverlay > 0\.5 \|\| dist > \$\{SEAM\.skipBeyond\.toFixed\(1\)\}\) return own;/); assert.match(g, /alb = seamAlb\(u, xz, dist, alb\);/);
  assert.match(g, /vec3 groundAlb\(int u, float dist\)/, 'the neighbour\'s colour comes from the state texture the program already reads');
  assert.match(g, /gl\.texStorage2D\(gl\.TEXTURE_2D, 1, gl\.R16UI, d\.nx, d\.nz\)/); assert.match(g, /gl\.RED_INTEGER, gl\.UNSIGNED_SHORT/); assert.match(g, /gl\.TEXTURE_MIN_FILTER, gl\.NEAREST/);
  assert.match(g, /this\.on\.feather !== false && !o\.overlay \? this\.ids : null/); assert.match(g, /gl\.uniform4f\(U\.uIdG, 0, 0, 0, 0\)/);
  assert.ok(/TEX_IDS = units - 5/.test(g) && /TEX_IDS = 26/.test(g), 'its own texture unit, next to coverage (27), state (28) and visits (29)');
  const ix = src('index.mjs'); assert.match(ix, /groundIds = buildGroundIds\(model, project, ground\)/); assert.match(ix, /\{ ground, shell: wantShell\(\), coverage, groundIds \}/); assert.match(ix, /blend the colour of two grounds that meet/);
});
test('the feather of the outer edge is unchanged (cinema10-feather): the coverage raster is not touched by the id raster', () => {
  const cov = buildCoverage(model([{ ring: rect(-100, -100, 0, 100) }, { ring: rect(0, -100, 100, 100) }]), ident, G); assert.ok(cov.tex[Math.floor((0 - cov.z0) / cov.cell) * cov.nx + Math.floor((0 - cov.x0) / cov.cell)] > 250, 'still one cover over the seam');
});
