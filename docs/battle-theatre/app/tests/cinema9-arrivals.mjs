// Round 9: the layer's arrival report of a tree, as a flat JSON (ledger arrivals, day-stop arrivals, offsets, defects), to compare a clean worktree of HEAD with this tree (tests/cinema9-arrivals-diff.py).
//   node tests/cinema9-arrivals.mjs out.json
import fs from 'node:fs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
const raw = loadRawFromDisk(), L = createRealHistory({ raw, T: terrainMeta(), helpers: { civilDawn: m => m + 4 * 60 + 3 } }), r = L.report({ choices: {}, optionText: {} });
const out = { ledger: {}, day: {}, offsets: r.offsets.map(o => ({ unit: o.unit, stop: o.stop, kind: o.kind, late_min: o.late_min, distance_m: o.distance_m })), defects: r.defects, state_offsets: r.state_offsets.length };
for (const g of r.ledger_arrivals) out.ledger[g.unit + '|' + g.stop] = { arrive: g.arrive, documented: g.documented };
for (const d of r.day_stops) out.day[d.unit + '|' + d.id] = { applied: d.applied, arrive: d.arrive, depart: d.depart, distance_m: d.distance_m };
fs.writeFileSync(process.argv[2], JSON.stringify(out));
console.log(JSON.stringify({ ledger: Object.keys(out.ledger).length, day: Object.keys(out.day).length, defects: out.defects.length, offsets: out.offsets.length }));
