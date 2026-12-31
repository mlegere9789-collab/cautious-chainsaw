// Round 8 (DEC-CIN8-8) in the real layer: two positions of 3 July that CROSSED before (the 5th Ohio of Candy's brigade, TM3-014, across the 111th Pennsylvania of Kane's, TM3-015, at Culp's Hill, 41 m apart) no longer cross;
// a unit moved by the rule carries the note that says so (plausible-procedural, how far, at most 90 percent of the position's stated uncertainty); units whose positions no other position touches did not move.
// Red first: the pair crossed (the measure here is the stage's own footprints). Heavy (builds the layer): run through tools/horde/bench.sh with the rest of the suite.
//   node --test docs/battle-theatre/app/tests/cinema8-separate-layer.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { nodeWorld } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs';
import { Stage } from '../src/stage.mjs';
import { stripsOverlap } from '../src/history/separate.mjs';
const DAWN = m => m + 4 * 60 + 3, TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T);
const raw = loadRawFromDisk(), L = createRealHistory({ raw, T: TM, helpers: { civilDawn: DAWN } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo });
stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} });
const idx = id => L.units.findIndex(u => u.id === id), T3 = (30 + 3 - 1) * 1440 + 4 * 60 + 30;
const strip = i => { const f = stage.footprint(i, { x: 0, z: 0, c: 1, s: 0, b: null }), b = f.b; return { cx: f.x + f.s * (b[2] + b[3]) / 2, cy: f.z + f.c * (b[2] + b[3]) / 2, ux: f.s, uy: f.c, half: (b[3] - b[2]) / 2, thick: (b[1] - b[0]) / 2 }; };
test('the 5th Ohio and the 111th Pennsylvania, two positions of 3 July at Culp’s Hill, do not cross at 04:30 (their plates stand clear)', () => {
  stage.apply(T3); const a = idx('us-12c-2d-candy-5oh'), b = idx('us-12c-2d-kane-111pa'); assert.ok(a >= 0 && b >= 0 && stage.present[a] && stage.present[b]);
  assert.ok(!stripsOverlap(strip(a), strip(b), 0), 'the plates of the two regiments do not overlap');
});
test('a unit moved by the rule says so on its day position: how far, inside 90 percent of the position’s stated uncertainty; the 111th Pennsylvania is one; most units are not moved', () => {
  const rows = []; for (const u of L.units) for (const d of ((u.day_positions && u.day_positions.days) || [])) for (const it of (d.items || [])) if (it.separation && it.separation.moved) rows.push([u.id, it.separation]);
  // the old literal bound (120) went stale as more units were placed (136 moved day positions of 739 units, 131 distinct units, 18 percent, 2026-12-31); the claim of the test, that most units are not moved, is now stated as a share of the units
  assert.ok(rows.length >= 3 && rows.length < 0.25 * L.units.length, 'units moved by the rule: ' + rows.length + ' of ' + L.units.length); assert.ok(rows.some(([id]) => /kane-111pa/.test(id)));
  for (const [id, sp] of rows) { assert.equal(sp.moved, true); assert.ok(Math.hypot(sp.dx, sp.dy) <= 0.9 * 500 + 1e-6, id + ' moved ' + Math.hypot(sp.dx, sp.dy)); assert.ok(Math.hypot(sp.dx, sp.dy) > 0); }
});
