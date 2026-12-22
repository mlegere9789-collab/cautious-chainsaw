// Round 12 (DEC-CIN12-1): a regiment that deploys into line (Pickett's, at its first line) has its footprint follow the men: the plate and the marks of the overlay are read from `stage.footprint`, which stayed the column's box round a line of men.
//   node --test docs/battle-theatre/app/tests/cinema12-footprint.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { nodeWorld } from './node-world.mjs'; import { makeGeo } from '../src/geo.mjs'; import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs'; import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs'; import { Stage } from '../src/stage.mjs'; import { minOf } from '../src/clock.mjs';
const { T } = await nodeWorld(), geo = makeGeo(T), L = createRealHistory({ raw: loadRawFromDisk(), T: terrainMeta(), helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo });
stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} });
const i = L.units.findIndex(u => u.id === 'cs-1c-pickett-garnett-18va'), box = () => { const f = stage.footprint(i, { x: 0, z: 0, c: 1, s: 0, b: null }); return { w: f.b[1] - f.b[0], d: f.b[3] - f.b[2] }; };
test('the footprint of a regiment that deploys follows the blend: a column before, a line after (width and depth swap), halfway in between', () => {
  stage.apply(minOf(7, 3, 11, 0)); const col = box(); assert.ok(col.d > 2.5 * col.w, `a column of fours is deeper than wide: ${col.w.toFixed(0)} x ${col.d.toFixed(0)} m`);
  stage.apply(minOf(7, 3, 12, 30)); const line = box(); assert.ok(line.w > 2.5 * line.d, `a line is wider than deep: ${line.w.toFixed(0)} x ${line.d.toFixed(0)} m`); assert.ok(line.w > 60 && line.w < 140, `a regiment of 292 men in two ranks: ${line.w.toFixed(0)} m`);
  stage.apply(minOf(7, 3, 12, 0) + 0.75); const mid = box(); assert.ok(mid.w > col.w && mid.w < line.w, `halfway: ${mid.w.toFixed(0)} m`);
});
test('a unit with no change of formation keeps its box', () => {
  const j = L.units.findIndex(u => u.id === 'cs-1c-pickett-dearing'), f = a => stage.footprint(j, { x: 0, z: 0, c: 1, s: 0, b: null }).b.slice(); stage.apply(minOf(7, 3, 11, 0)); const a = f(); stage.apply(minOf(7, 3, 12, 30)); assert.deepEqual(f(), a);
});
