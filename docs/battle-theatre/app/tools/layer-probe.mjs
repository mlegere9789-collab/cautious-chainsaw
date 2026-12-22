// Where does the real history layer put named units at given minutes (and why)? Node only, no browser.
//   node docs/battle-theatre/app/tools/layer-probe.mjs <unit-id,unit-id,...> <d:h:m,d:h:m,...>     (day of July : hour : minute, LMT)   e.g.  us-5c-1d-vincent-20me 2:16:0,2:17:30
import { nodeWorld } from '../tests/node-world.mjs'; import { makeGeo } from '../src/geo.mjs'; import { loadRawFromDisk, terrainMeta } from './history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs'; import { worldFromUnits } from '../src/world-from-units.mjs'; import { Stage } from '../src/stage.mjs'; import { minOf } from '../src/clock.mjs';
const ids = (process.argv[2] || '').split(',').filter(Boolean), times = (process.argv[3] || '2:17:30').split(',').map(s => s.split(':').map(Number));
const { T } = await nodeWorld(), geo = makeGeo(T), raw = loadRawFromDisk(), TM = terrainMeta();
const layer = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, layer), st = new Stage({ layer, world, T, geo }); st.loadScenario({});
for (const id of ids) { const p = layer.plans.get(id); console.log(`# ${id}: plan status ${p && p.status}; stops ${p && p.stops && p.stops.length}`); }
for (const [d, h, m] of times) {
  st.apply(minOf(7, d, h, m)); const out = [];
  for (const id of ids) { const i = st.index.get(id); out.push(i == null ? `${id}: not in layer` : st.present[i] ? `${id}: x ${st.cx[i].toFixed(0)} z ${st.cz[i].toFixed(0)}` : `${id}: absent`); }
  const pts = ids.map(id => st.index.get(id)).filter(i => i != null && st.present[i]); let spread = 0; for (const a of pts) for (const b of pts) spread = Math.max(spread, Math.hypot(st.cx[a] - st.cx[b], st.cz[a] - st.cz[b]));
  console.log(`${d} Jul ${h}:${String(m).padStart(2, '0')}  ${out.join(' | ')}  spread ${spread.toFixed(0)} m`);
}
if (process.env.PLAN) for (const id of ids) { const p = layer.plans.get(id); console.log(`## ${id}`); for (const s of p.stops || []) console.log(JSON.stringify({ id: s.id, kind: s.kind, place: s.place && (s.place.name || s.place), phrase: s.phrase, row: s.row, cell: s.cell, not_before: s.dep_not_before, arr: s.arrive_t ?? s.t, slot: s.slot, claim: s.claim }).slice(0, 700)); }
