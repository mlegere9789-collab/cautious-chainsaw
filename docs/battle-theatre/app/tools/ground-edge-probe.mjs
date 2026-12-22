// How many drawn units does the real layer hold outside the loaded ground, per minute of the window (node only)?   node docs/battle-theatre/app/tools/ground-edge-probe.mjs [d:h:m,...]
import { nodeWorld } from '../tests/node-world.mjs'; import { makeGeo } from '../src/geo.mjs'; import { loadRawFromDisk, terrainMeta } from './history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs'; import { worldFromUnits } from '../src/world-from-units.mjs'; import { Stage } from '../src/stage.mjs'; import { minOf } from '../src/clock.mjs';
const times = (process.argv[2] || '1:8:0,1:10:0,1:12:0,1:14:0,1:16:0,1:18:0,2:8:0,2:16:30,3:13:0').split(',').map(s => s.split(':').map(Number));
const { T } = await nodeWorld(), geo = makeGeo(T), raw = loadRawFromDisk(), TM = terrainMeta();
const layer = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, layer), st = new Stage({ layer, world, T, geo }); st.loadScenario({});
const W = T.W / 2, H = T.H / 2; console.log(`# loaded ground ${T.W.toFixed(0)} x ${T.H.toFixed(0)} m`);
for (const [d, h, m] of times) {
  st.apply(minOf(7, d, h, m)); let n = 0, out = 0, far = 0, maxd = 0, side = { N: 0, S: 0, E: 0, W: 0 };
  for (let i = 0; i < layer.units.length; i++) { if (!st.present[i] || !layer.units[i].drawn) continue; n++; const ox = Math.max(0, Math.abs(st.cx[i]) - W), oz = Math.max(0, Math.abs(st.cz[i]) - H), dd = Math.hypot(ox, oz); if (dd > 0) { out++; maxd = Math.max(maxd, dd); if (oz > ox) side[st.cz[i] < 0 ? 'N' : 'S']++; else side[st.cx[i] < 0 ? 'W' : 'E']++; if (dd > 500) far++; } }
  console.log(`${d} Jul ${h}:${String(m).padStart(2, '0')}  drawn units present ${n}, outside the loaded ground ${out} (north ${side.N}, south ${side.S}, west ${side.W}, east ${side.E}), more than 500 m outside ${far}, farthest ${maxd.toFixed(0)} m`);
}
