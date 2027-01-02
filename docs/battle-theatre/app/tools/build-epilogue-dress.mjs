// Bakes the dress of every person of the epilogue crowd (R22 phase C, DEC-R22-EPILOGUE-DRESS-1) into data/epilogue-dress.json: for each kit unit of the scene, person k = the kit manifest `${unit}:${k}` (seed 1863,
// 19 November 1863, the manifests tools/bt/check_figures.py validates), through the battle figures' own outfit resolution (variants.mjs, visuals.mjs), to one dress row per distinct appearance. The browser reads the file; it
// holds no kit. Deterministic: the same kit and visuals give the same bytes.   node docs/battle-theatre/app/tools/build-epilogue-dress.mjs [--check] [out.json]
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { fileURLToPath } from 'node:url';
import { manifestFor } from '../src/history/manifest.mjs';
import { variantFromManifest } from '../src/figures3d/variants.mjs';
import { EPILOGUE_ITEM_VISUALS } from '../src/figures3d/visuals.mjs';
import { dressRowOf, rowKey, personId, DRESS_SCHEMA, DRESS_SEED, DRESS_DATE, DRESS_RANK, DRESS_ROW_BYTES, DRESS_TEXELS } from '../src/figures3d/epilogue-dress.mjs';
import { epilogueMost } from './export-figures.mjs';
const here = path.dirname(fileURLToPath(import.meta.url)), OUT = path.join(here, '..', 'data', 'epilogue-dress.json');
const MARK = 'RECONSTRUCTED, not documented';

export function buildDress() {
  const { S, ek, kit, kitOf, most } = epilogueMost(), classOf = Object.fromEntries(S.dress_classes.map(d => [d.kit_unit, d])), rowsIdx = new Map(), rows = [], units = {};
  for (const ku of Object.keys(ek.units).sort()) {
    const n = most[ku] || 0, idx = new Uint16Array(n), count = {}, tiersSeen = {};
    for (let k = 0; k < n; k++) {
      const m = manifestFor(kit, { soldierId: personId(ku, k), unitId: ku, seed: DRESS_SEED, date: DRESS_DATE, rank: DRESS_RANK, role: 'rifleman' }), V = variantFromManifest(m), { row, drawn } = dressRowOf(m, V), key = rowKey(row);
      let d = rowsIdx.get(key); if (d === undefined) { d = rows.length; rowsIdx.set(key, d); rows.push(row); if (d > 65535) throw new Error('more than 65536 dress rows'); } idx[k] = d;
      for (const [f, fld] of Object.entries(m.fields)) for (const i of fld.items) { (count[i] = count[i] || { persons: 0, drawn: drawn[i] || 'the item is in the manifest; the figure shows it as its field (' + f + ')' }).persons++; tiersSeen[i] = fld.tier; }
    }
    const items = Object.entries(count).sort().map(([id, c]) => { const it = ek.items[id] || kit.items[id], v = EPILOGUE_ITEM_VISUALS[id]; return { id, label: it.label, persons: c.persons, drawn: c.drawn, item_tier: it.validity_tier || it.tier || null, field_tier: tiersSeen[id], evidence: it.evidence || [], gap: it.gap || null, from_kit: ek.items[id] ? 'epilogue' : 'battle catalogue (reused)', stand_in: v && v.stand_in || null, marker: (ek.items[id] && ek.items[id].validity_tier !== 'documented') || !ek.items[id] ? MARK : null }; });
    units[ku] = { class: classOf[ku].id, label: classOf[ku].label, figures: n, drawn: n > 0, index_b64: Buffer.from(idx.buffer).toString('base64'), items, note: n > 0 ? null : 'no count in any held source: not drawn, no person baked (EG-0998)' };
  }
  const flat = Buffer.from(rows.flat());
  const body = { schema: DRESS_SCHEMA, tier: 'plausible-procedural', marker: MARK + ': the colours are tuning values (F-COLOUR-RGB), the forms are the battle figures\' generators where they exist and stand-ins where they do not (each item says which); what a person wore is in no held source (EG-0994, EG-0999)',
    seed: DRESS_SEED, date: DRESS_DATE, rank: DRESS_RANK, texels: DRESS_TEXELS, row_bytes: DRESS_ROW_BYTES, rows: rows.length, rows_b64: flat.toString('base64'), units,
    visual_items: Object.keys(EPILOGUE_ITEM_VISUALS).length, kit_items: Object.keys(ek.items).length };
  body.digest = crypto.createHash('sha256').update(JSON.stringify(body)).digest('hex').slice(0, 24);
  return body;
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2), check = args.includes('--check'), out = args.find(a => !a.startsWith('--')) || OUT, text = JSON.stringify(buildDress()) + '\n';
  if (check) { const have = fs.existsSync(out) ? fs.readFileSync(out, 'utf8') : null; if (have !== text) { console.error('epilogue-dress.json is not what the tool writes now: run node docs/battle-theatre/app/tools/build-epilogue-dress.mjs'); process.exit(1); } console.log('check: ok'); }
  else { fs.writeFileSync(out, text); console.log(`wrote ${out}: ${text.length} bytes`); }
}
