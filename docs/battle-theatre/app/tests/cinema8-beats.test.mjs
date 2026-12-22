// Round 8 (DEC-CIN8-1): a beat is a close cut-in, so a unit must stand where it is aimed, at its minute. The Little Round Top cut-in of round 7 was aimed at the 20th Maine and the 15th and 47th Alabama, which the
// layer places 1.5 km apart at 17:30 (the march of Law's brigade to that slope is a registered gap), so its centroid was nowhere in particular and the frames looked into trunks. A beat with no placed unit near its aim point
// does not belong in the film; nothing is moved to make it pass.
//   node --test docs/battle-theatre/app/tests/cinema8-beats.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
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
const clauseIds = (row, named, solo) => { const ids = new Set(named || []); if (solo) return ids.size ? ids : null; const E = L.engagements; if (E && E.values) for (const c of E.values()) if (c.row === row) for (const u of c.units || []) ids.add(u); return ids.size ? ids : null; };
function focusOf(s) {
  stage.apply(s.t); const [cx, cz] = placeXZ(s.place), units = []; for (let k = 0; k < L.units.length; k++) { const u = L.units[k]; if (!stage.present[k] || u.drawn === false) continue; units.push({ x: stage.cx[k], z: stage.cz[k], id: u.id, anc: anc[k] }); }
  const f = placedFocus(units, cx, cz, { ids: clauseIds(s.row, s.units, s.solo), minN: s.solo ? 1 : undefined }); f.nearest = Math.min(...units.map(u => Math.hypot(u.x - f.x, u.z - f.z))); return f;
}
test('round 8: every beat is aimed at a point where placed units stand (some placed unit within BEAT_AIM_NEAR_M of the centroid of its focus), not at the middle of units that stand far apart', () => {
  const beats = SHOTS.filter(s => s.beat); assert.ok(beats.length >= 1);
  for (const s of beats) { const f = focusOf(s); assert.ok(f.basis !== 'place', `${s.id}: some placed units are at the place (basis ${f.basis}, n ${f.n})`); assert.ok(f.nearest <= BEAT_AIM_NEAR_M, `${s.id}: the nearest placed unit is ${Math.round(f.nearest)} m from the aim point (basis ${f.basis}, n ${f.n}, spread ${Math.round(f.spread)} m)`); }
});
test('round 8: the Little Round Top cut-in is gone, the chapter before it is kept', () => {
  assert.ok(!SHOTS.some(s => s.id === 'round-top-cutin')); assert.ok(SHOTS.some(s => s.id === 'round-top' && !s.beat));
});

// Round 9 (DEC-CIN9-8): the gap of Little Round Top comes back as a beat that is honest about it: aimed at the one unit the layer places on the hill (the 20th Maine), saying on the picture that the march of the Alabama regiments is a registered gap.
test('round 9: the Little Round Top beat is back as a gap shot: solo on the 20th Maine, a sentence on the picture, no Alabama regiment named, and the layer still places the Alabama regiments far away (nothing was moved to make it pass)', () => {
  const s = SHOTS.find(x => x.id === 'round-top-gap'); assert.ok(s && s.beat && s.solo, 'the beat exists'); assert.deepEqual(s.units, ['us-5c-1d-vincent-20me']);
  // round 10 (DEC-CIN10-3): the eye is over the crowns, not in the wood: the first rig stands at least 40 m over the aim and the last at least 30 m, and the slope west of the line is what the camera looks down on (it looks west: yaw -pi/2 to -0.6 pi)
  assert.ok(s.from.height >= 40 && s.to.height >= 30, 'the eye is over the crowns of the hill'); assert.ok(s.from.dist >= 150 && s.from.dist <= 260, 'far enough back to see the slope in front of the line'); assert.ok(Math.abs(s.from.yaw + Math.PI / 2) < 0.1 && s.to.yaw < s.from.yaw, 'looking west, turning slowly to the south-west');
  assert.match(s.gap, /Registered gap/); assert.match(s.gap, /Alabama/); assert.match(s.gap, /no march/);
  const f = focusOf(s); assert.equal(f.basis, 'clause', 'the aim is the named unit'); assert.equal(f.n, 1); assert.ok(f.nearest <= 1, 'the aim point is where the 20th Maine stands: ' + f.nearest);
  stage.apply(s.t); const ix = id => L.units.findIndex(u => u.id === id), m = ix('us-5c-1d-vincent-20me'), a = ix('cs-1c-hood-law-15al'); assert.ok(stage.present[m]);
  if (stage.present[a]) assert.ok(Math.hypot(stage.cx[a] - stage.cx[m], stage.cz[a] - stage.cz[m]) > 1000, 'the Alabama regiments are where the layer put them, over a kilometre off');
});

// Round 10 (DEC-CIN10-3): the chapter itself (not only its beat) is aimed at the one unit on the hill; with the two Alabama regiments named the centroid lay 1.5 km from every unit, over an empty slope.
test('round 10: the Little Round Top chapter is solo on the 20th Maine: the aim point is where he stands, and the nearest placed unit to it is that unit', () => {
  const s = SHOTS.find(x => x.id === 'round-top'); assert.ok(s && !s.beat && s.solo); assert.deepEqual(s.units, ['us-5c-1d-vincent-20me']); const f = focusOf(s); assert.equal(f.basis, 'clause'); assert.equal(f.n, 1); assert.ok(f.nearest <= 1, 'the aim point is on the 20th Maine: ' + f.nearest);
  assert.ok(/Alabama/.test(s.title) && /not on this ground/.test(s.title), 'the title still says where the Alabama regiments are');
});
test('round 9: the director itself aims a solo shot at its named units alone (the test above keeps its own copy of the rule, so the source is read here)', () => {
  const d = fs.readFileSync(new URL('../src/director.mjs', import.meta.url), 'utf8');
  assert.ok(d.includes('this.ids = s.solo ? new Set(s.units) : this.clauseIds(s.row, s.units);'), 'solo: the named units are the whole focus'); assert.ok(d.includes('minN: this.shot && this.shot.solo ? 1 : MIN_PLACED'), 'one unit is enough for a solo shot');
});
