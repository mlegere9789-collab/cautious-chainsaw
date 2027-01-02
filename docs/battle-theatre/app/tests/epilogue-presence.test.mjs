// The epilogue chapter (18-19 Nov 1863) draws no July army unit: the record puts none at Gettysburg then (the armies left in July), and a unit with no documented leave is no longer kept on the field for ever. (The November escort, cordon and wounded-soldier figures are scene figures, not units of the order of battle: they are drawn by the epilogue scene, not by the stage, so stage.apply reports 0 units.)
// Measured before the change: 625 placed units, 5 with a documented leave (the last on 5 Jul 17:49), 620 kept on the field on 19 Nov (168,856 figures).
//   node --test docs/battle-theatre/app/tests/epilogue-presence.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { nodeWorld } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs'; import { minOf, BATTLE, EPILOGUE } from '../src/clock.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs'; import { createRealHistory } from '../src/history/real.mjs'; import { worldFromUnits } from '../src/world-from-units.mjs'; import { Stage } from '../src/stage.mjs';
test('units stand where the record puts them through the campaign chapter and none is drawn in the epilogue', async () => {
  const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T);
  const L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo }); stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} });
  const mid = stage.apply(minOf(7, 3, 14, 0)); assert.ok(mid.units > 300, `units on the field in the afternoon of 3 July: ${mid.units}`);
  const end = stage.apply(BATTLE.to - 1); assert.ok(end.units > 0, 'the last campaign minute keeps the units the record has not moved off');
  for (const t of [EPILOGUE.from, EPILOGUE.entry, EPILOGUE.to - 1]) { const e = stage.apply(t); assert.equal(e.units, 0, `units on the field at minute ${t}`); assert.equal(e.soldiers, 0); assert.equal(e.guns, 0); }
});
