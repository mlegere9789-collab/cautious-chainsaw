// Runs draft stop claims (read from stdin as JSON: {claims: [...]}) through the placement builder's OWN mechanical stop test (tools/build-claim-placement.mjs stopTest),
// so that tools/bt/law_lrt.py states what the builder does with a clock-and-place quote of a participant account, not what its author thinks it would do.
// Nothing is written; no ledger, curation or placement file is read except data/gazetteer.json and the terrain box. Used by tools/bt/law_lrt.py (stop_candidates).
//   echo '{"claims":[...]}' | node docs/battle-theatre/app/tools/law-bl3-stops.mjs
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { stopTest, isApproachCandidate } from './build-claim-placement.mjs';
import { terrainMeta } from './history-report.mjs';
import { Gazetteer } from '../src/history/gazetteer.mjs';
const here = path.dirname(fileURLToPath(import.meta.url));
const gaz = new Gazetteer(JSON.parse(fs.readFileSync(path.join(here, '../data/gazetteer.json'), 'utf8')));
const byId = new Map(gaz.data.places.map(p => [p.id, p]));
const tm = terrainMeta().meta, box = { lng0: tm.lng0, lng1: tm.lng1, lat0: tm.lat0, lat1: tm.lat1 };
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const out = input.claims.map(c => {
  const r = stopTest(c, gaz, byId, box);
  const place = r.place ? { id: r.place.id, name: r.place.name, kind: r.place.kind, sigma_m: r.place.sigma_m } : null;
  return { claim_id: c.claim_id, ok: !!r.ok, reason: r.ok ? null : r.reason, why: r.ok ? null : r.why, place, time: r.time || null, phrase_in: r.phrase_in || null, approach_candidate: !!isApproachCandidate(c) };
});
process.stdout.write(JSON.stringify({ gazetteer_places: gaz.data.places.length, results: out }));
