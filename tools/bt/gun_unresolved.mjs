// Lists every serving stretch of a gun detachment, in the default scenario, that the product plays WITHOUT a round, a range or a target because the distance to the nearest enemy unit centre lies inside the combined position
// uncertainty of the two ends (gun-slices.mjs: rangeBasis 'unresolved'; EG-GUN-04, EG-RECON-Q14-4). The fire is still played (the record says the unit fired); only the claim of a target is withheld.
//   node tools/bt/gun_unresolved.mjs            writes docs/battle-theatre/GOVERNANCE/gun_fire_unresolved.json
//   node tools/bt/gun_unresolved.mjs --check    exit 1 when the file differs from what the product gives now (writes nothing)
// Reads the product only (the layer and the crowd driver the page runs); idempotent; no gate file is touched.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { build, loadMutation, scenarioList, APP } from './gates/oob_layer_lib.mjs';

const OUT = path.resolve(APP, '..', 'GOVERNANCE', 'gun_fire_unresolved.json');
const imp = rel => import(pathToFileURL(path.join(APP, rel)).href);
const B = await build({ mutate: await loadMutation(undefined), stage: true });
const { raw, T, geo, layer, world, Stage } = B, U = layer.units;
const { CrowdAnim } = await imp('src/crowd/anim.mjs');
const skeleton = JSON.parse(fs.readFileSync(path.join(APP, 'data', 'figures3d', 'skeleton.json'), 'utf8'));
const st = new Stage({ layer, world, T, geo }), D = new CrowdAnim({ skeleton, world, layer, stage: st });
const sc = scenarioList('default', raw, layer)[0];
st.loadScenario({ id: sc.id, choices: sc.choices, optionText: sc.optionText }); D.reset();
const r1 = x => Math.round(x * 10) / 10, rows = [];
for (let ui = U.length; ui < world.units.length; ui++) {
  D._segsOf(ui).forEach((s, si) => {
    const p = s.plan; if (!p || s.activity !== 'serve_guns' || p.round || p.target) return;
    const n = D.scene.nearest(ui, p.startS);
    if (!n || !(n.d < Infinity) || !(n.sig > 0) || !(n.d <= n.sig)) return;               // no enemy on the field, or a range the product does resolve: not this class
    rows.push({ battery: U[world.units[ui].parent].id, piece: D.unitId(ui), seg: si, start_s: p.startS, end_s: Number.isFinite(p.endS) ? p.endS : null, nearest_enemy: U[n.unit].id, distance_m: r1(n.d), sigma_m: r1(n.sig) });
  });
}
rows.sort((a, b) => (a.battery < b.battery ? -1 : a.battery > b.battery ? 1 : a.piece < b.piece ? -1 : a.piece > b.piece ? 1 : a.seg - b.seg));
const byBattery = {}; for (const r of rows) byBattery[r.battery] = (byBattery[r.battery] || 0) + 1;
const doc = { schema: 'bt-gun-fire-unresolved/1', scenario: sc.id, register: 'EG-RECON-Q14-4', rule: 'gun-slices.mjs: the nearest enemy centre lies within the combined 1-sigma position uncertainty of the piece and that unit (distance_m <= sigma_m): no round, no range, no target; the fire is played', pieces: rows.length, batteries: byBattery, rows };
const text = JSON.stringify(doc, null, 1) + '\n';
if (process.argv.includes('--check')) {
  const cur = fs.existsSync(OUT) ? fs.readFileSync(OUT, 'utf8') : null;
  console.log(cur === text ? 'gun_fire_unresolved.json is in step' : 'would change: docs/battle-theatre/GOVERNANCE/gun_fire_unresolved.json'); process.exit(cur === text ? 0 : 1);
}
fs.writeFileSync(OUT, text); console.log('wrote', path.relative(process.cwd(), OUT), rows.length, 'pieces', JSON.stringify(byBattery));
