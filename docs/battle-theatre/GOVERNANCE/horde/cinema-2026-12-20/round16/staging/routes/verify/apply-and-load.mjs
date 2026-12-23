// R16-6 check: builds the sibling records with the proposed review rows and the nearest-formation rule in the SCRATCH tree,
// writes data/sibling-review.json and data/sibling-approach.json of the scratch tree only, loads the layer (the loader's validate runs) with reconstructions off and on.
//   SCRATCH=<dir> node apply-and-load.mjs ../sibling-review-patch.json
// (ids AP-52 to AP-54 belong to reconstructions.json: this script renumbers the new records +3 for the load; the real build must skip them.)
import fs from 'node:fs';
const SCRATCH = process.env.SCRATCH;      // the scratch tree made by make-scratch.sh; nothing in the repository is written
const B = SCRATCH + '/bt/app/';
const T = await import(B+'tools/history-report.mjs');
const { createRealHistory } = await import(B+'src/history/real.mjs');
const { buildSibling } = await import(B+'tools/build-sibling-approach.mjs');
const helpers = { civilDawn: m => m + 4 * 60 + 3 };
const patch = JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const rpath = B+'data/sibling-review.json';
const review = JSON.parse(fs.readFileSync(rpath,'utf8'));
for (const [k,v] of Object.entries(patch)) review.claims[k]=v;
const r = buildSibling({ review });
console.log('rule errors', r.errors);
fs.writeFileSync(B+'data/sibling-review.json', JSON.stringify(review,null,1)+'\n');
for (const a of r.doc.approach) { const n = +a.id.slice(3); if (n >= 52) a.id = 'AP-' + (n + 3); }
fs.writeFileSync(B+'data/sibling-approach.json', JSON.stringify(r.doc,null,1)+'\n');
for (const recon of [false, true]) {
  const raw = T.loadRawFromDisk({ reconstructions: recon });
  const L = createRealHistory({ raw, T: T.terrainMeta(), helpers });
  const drawn = L.units.filter(u => u.drawn).length;
  const ids = ['cs-2c-johnson-jones-21va','cs-2c-johnson-steuart-10va','cs-2c-johnson-stonewall-2va','cs-2c-johnson-jones-42va','us-cav-1d-devin-6ny'];
  console.log('recon', recon, 'drawn', drawn, ids.map(i => { const u = L.units.find(x=>x.id===i); return i+':'+(u&&u.render&&u.render.status)+':'+(u&&u.drawn); }).join(' '));
}
console.log(r.doc.approach.filter(a=>a.id>='AP-52').map(a=>JSON.stringify({id:a.id,unit:a.unit,formation:a.formation,road:a.road,leaves:a.leaves.length,sibs:a.siblings.map(s=>s.ap)})));
