// Round 8 (DEC-CIN8-1): a beat is a close cut-in, so a unit must stand where it is aimed, at its minute. The Little Round Top cut-in of round 7 was aimed at the 20th Maine and the 15th and 47th Alabama, which the
// layer places 1.5 km apart at 17:30 (the march of Law's brigade to that slope is a registered gap), so its centroid was nowhere in particular and the frames looked into trunks. A beat with no placed unit near its aim point
// does not belong in the film; nothing is moved to make it pass.
//   node --test docs/battle-theatre/app/tests/cinema8-beats.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { nodeWorld } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs';
import { Stage } from '../src/stage.mjs';
import { SHOTS, placedFocus } from '../src/director.mjs';
export const BEAT_AIM_NEAR_M = 150;      // some placed unit stands within this distance of the point the beat is aimed at (the centroid of the placed focus)
const DAWN = m => m + 4 * 60 + 3, TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T);
const raw = loadRawFromDisk(), L = createRealHistory({ raw, T: TM, helpers: { civilDawn: DAWN } }), world = worldFromUnits(T, geo, L), stage = new Stage({ layer: L, world, T, geo });
stage.loadScenario({ id: 'pdf-recommended', choices: {}, optionText: {} });
const by = new Map(L.units.map(u => [u.id, u])), anc = L.units.map(u => { const a = []; let p = u.parent && by.get(u.parent), g = 0; while (p && g++ < 8) { a.push(p.id); p = p.parent && by.get(p.parent); } return a; });
const gz = JSON.parse((await import('node:fs')).readFileSync(new URL('../data/gazetteer.json', import.meta.url))).places;
const placeXZ = n => { const c = gz.find(p => p.name === n).center; return geo.xz(c.lng, c.lat); };
const clauseIds = (row, named) => { const ids = new Set(named || []), E = L.engagements; if (E && E.values) for (const c of E.values()) if (c.row === row) for (const u of c.units || []) ids.add(u); return ids.size ? ids : null; };
function focusOf(s) {
  stage.apply(s.t); const [cx, cz] = placeXZ(s.place), units = []; for (let k = 0; k < L.units.length; k++) { const u = L.units[k]; if (!stage.present[k] || u.drawn === false) continue; units.push({ x: stage.cx[k], z: stage.cz[k], id: u.id, anc: anc[k] }); }
  const f = placedFocus(units, cx, cz, { ids: clauseIds(s.row, s.units) }); f.nearest = Math.min(...units.map(u => Math.hypot(u.x - f.x, u.z - f.z))); return f;
}
test('round 8: every beat is aimed at a point where placed units stand (some placed unit within BEAT_AIM_NEAR_M of the centroid of its focus), not at the middle of units that stand far apart', () => {
  const beats = SHOTS.filter(s => s.beat); assert.ok(beats.length >= 1);
  for (const s of beats) { const f = focusOf(s); assert.ok(f.basis !== 'place', `${s.id}: some placed units are at the place (basis ${f.basis}, n ${f.n})`); assert.ok(f.nearest <= BEAT_AIM_NEAR_M, `${s.id}: the nearest placed unit is ${Math.round(f.nearest)} m from the aim point (basis ${f.basis}, n ${f.n}, spread ${Math.round(f.spread)} m)`); }
});
test('round 8: the Little Round Top cut-in is gone, the chapter before it is kept', () => {
  assert.ok(!SHOTS.some(s => s.id === 'round-top-cutin')); assert.ok(SHOTS.some(s => s.id === 'round-top' && !s.beat));
});
