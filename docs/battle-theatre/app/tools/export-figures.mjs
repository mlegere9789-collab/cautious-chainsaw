// Exports what the shell draws as figures, for tools/bt/check_figures.py (the B.6.12 validator is in Python): for every DRAWN unit its figure count, the kit unit its manifests come from, the date of
// its first day on the field, its default-scenario gate, and a digest of every manifest the shell makes (so Python can check that it makes the same ones).
//   node docs/battle-theatre/app/tools/export-figures.mjs [out.json]      (prints to stdout without an argument)
import fs from 'node:fs'; import crypto from 'node:crypto';
import { loadRawFromDisk, terrainMeta } from './history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { canon } from '../../sim/cache.mjs';
import { fmtShort, parts } from '../src/clock.mjs';
import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { Kit, manifestFor } from '../src/history/manifest.mjs';
import { composition, DAY } from '../src/epilogue-scene.mjs';
const sha = s => crypto.createHash('sha256').update(s).digest('hex').slice(0, 24);
// R22 phase B (DEC-R22-EPILOGUE-KIT-1): the people the epilogue scene draws (app/data/epilogue-scene.json), one record per kit unit, dated 1863-11-19. The scene draws one figure to a person, so the figure count of a kit unit is
// the most persons of its dress class at the largest drawable crowd figure (the manifests are made per index 0..n-1 and a smaller crowd draws the first indices of its unit); the five platform figures
// are the generic civilian class. Their manifests are those of the kit (kit/epilogue_kit.json) on the day, made with the same generator and seed as the battle's. A unit the scene names and does not draw (no count) has no record.
const BT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..'), J = (...f) => JSON.parse(fs.readFileSync(path.join(BT, ...f), 'utf8'));
// the kit, the scene and the most persons of each kit unit over the drawable crowd figures (R22 phase C reads the same counts to bake the dress of every person: tools/build-epilogue-dress.mjs)
export function epilogueMost() {
  const S = J('app', 'data', 'epilogue-scene.json'), ek = J('kit', 'epilogue_kit.json');
  const kit = new Kit({ specs: J('kit', 'kit_specs.json'), weapons: J('kit', 'weapons.json'), artillery: J('kit', 'artillery_batteries.json'), cavalry: J('kit', 'cavalry_units.json'), epilogue: ek });
  const kitOf = Object.fromEntries(S.dress_classes.map(d => [d.id, d.kit_unit])), opts = S.scenarios.crowd.options.filter(o => o.drawable !== false).map(o => o.value);
  const byN = {}, most = {};
  for (const N of opts) { const c = {}; for (const r of composition(S, N)) if (r.count > 0) c[kitOf[r.dress_class]] = (c[kitOf[r.dress_class]] || 0) + r.count; for (const a of S.actors) c[kitOf[a.dress_class]] = (c[kitOf[a.dress_class]] || 0) + 1; byN[N] = c; for (const [k, v] of Object.entries(c)) most[k] = Math.max(most[k] || 0, v); }
  return { S, ek, kit, kitOf, opts, byN, most };
}
export function epilogueUnits() {
  const { S, kit, kitOf, opts, byN, most } = epilogueMost();
  const e = DAY + S.crowd_window.from_min, date = '1863-11-19', out = [];
  for (const ku of Object.keys(most).sort()) {
    const n = most[ku], ent = kit.units[ku], chain = []; for (let k = 0; k < n; k++) chain.push(sha(canon(manifestFor(kit, { soldierId: `${ku}:${String(k).padStart(4, '0')}`, unitId: ku, seed: 1863, date, rank: 'private', role: 'rifleman' }))));
    out.push({ id: ku, bearers: {}, staff: {}, name: ent.name, side: ent.army, arm: 'epilogue', figures: n, kit_unit: ku, how: 'dress class of the epilogue scene (kit/epilogue_kit.json)', default: false, date, earliest_min: e, earliest: fmtShort(e),
      earliest_iso: new Date(Date.UTC(1863, 5, 1) + Math.round(e) * 60000).toISOString().slice(0, 16), disputed: false, variants: null, digest: sha(chain.join('')), epilogue: true, figures_by_crowd_option: Object.fromEntries(opts.map(N => [N, byN[N][ku] || 0])) });
  }
  return out;
}
export function exportFigures() {
  const L = createRealHistory({ raw: loadRawFromDisk(), T: terrainMeta(), helpers: { civilDawn: m => m + 4 * 60 + 3 } }), F = L.figures;
  if (!F) throw new Error('the layer has no figures (kit data missing)');
  const units = [];
  for (const u of L.units.filter(x => x.drawn)) {
    const e = L.enterOf(u.id), p = parts(e), date = `1863-${String(p.month).padStart(2, '0')}-${String(p.dom).padStart(2, '0')}`, ku = F.kitUnitOf(u.id), n = u.strength.drawn, ent = F.kit.units[ku.kit_unit];
    const bearers = {}, staff = {}; for (let k = 0; k < n; k++) { const st = F.staffOf(u.id, k); if (st) { staff[k] = st; continue; } const r = F.roleOf(u.id, k); if (r !== 'rifleman') bearers[k] = r; }       // staff: the commander and the trumpeter of a cavalry unit (DEC-RECON-Q20-1)
    const rec = { id: u.id, bearers, staff, name: u.name, side: u.side, arm: u.arm, figures: n, kit_unit: ku.kit_unit, how: ku.how, default: ku.default, date, earliest_min: e, earliest: fmtShort(e), earliest_iso: new Date(Date.UTC(1863, 5, 1) + Math.round(e) * 60000).toISOString().slice(0, 16), disputed: !!ent.variants, variants: ent.variants ? Object.keys(ent.variants) : null };
    const chain = []; 
    if (ent.variants) { rec.digest = null; rec.variant_digests = {}; for (const v of Object.keys(ent.variants)) { const d = []; for (let k = 0; k < n; k++) d.push(sha(canon(L.figureManifest(u.id, k, e).variants[v]))); rec.variant_digests[v] = sha(d.join('')); } }
    else { for (let k = 0; k < n; k++) chain.push(sha(canon(L.figureManifest(u.id, k, e)))); rec.digest = sha(chain.join('')); }
    units.push(rec);
  }
  units.push(...epilogueUnits());
  const doc = { seed: 1863, soldier_id: '<history unit id>:<index, 4 digits>', rank: 'private', role: 'rifleman', role_note: 'every figure is a rifleman except the figures named in a unit\'s bearers (index -> role, round 11: the colour guard)', units };
  doc.export_digest = sha(units.map(u => `${u.id}|${u.figures}|${u.kit_unit}|${u.date}|${u.digest}|${JSON.stringify(u.bearers)}|${JSON.stringify(u.staff)}|${JSON.stringify(u.variant_digests || null)}`).join('\n'));
  return doc;
}
if (process.argv[1] && process.argv[1].endsWith('export-figures.mjs')) { const doc = exportFigures(), out = process.argv[2]; if (out) { fs.writeFileSync(out, JSON.stringify(doc, null, 1)); console.log(`${doc.units.length} drawn units, ${doc.units.reduce((a, u) => a + u.figures, 0)} figures, digest ${doc.export_digest} -> ${out}`); } else process.stdout.write(JSON.stringify(doc)); }
