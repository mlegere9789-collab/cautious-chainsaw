// Builds docs/battle-theatre/app/data/conflict-defaults.json, the file the theatre reads, from GOVERNANCE/decisions/conflict_defaults.json.
//   node tools/bt/build_conflict_defaults.mjs [--check]
// Keeps, per conflict: the topic, the plan's recommended value, the default scenario, its tier and basis, every scenario, the rationale and the product label.
// Drops the working notes (internal row references, the preamble, the status strings). --check exits 1 when the committed file differs (no write).
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), BT = path.resolve(here, '../../docs/battle-theatre');
const SRC = path.join(BT, 'GOVERNANCE/decisions/conflict_defaults.json'), OUT = path.join(BT, 'app/data/conflict-defaults.json');
const REF = /\s*\((?:r\d{2}-\d\s+)?R\d{2}\.C-\d{3}(?:[^()]*)\)/g;               // "(R03.C-004; T1-199, ...)" row references
const clean = s => String(s).replace(/Basis declared per CLAUDE\.md\./, 'Basis declared with each figure.').replace(REF, '').replace(/^R\d{2}\.C-\d{3}(?:, [^;]*)?; /, '').replace(/\s+;/g, ';').replace(/\s{2,}/g, ' ').trim();
const SOURCE = { 'shard evidence (added, nothing deleted)': 'added from the primary record (nothing deleted)', 'delegated decision': 'default chosen under delegated authority' };
const sc = s => (s == null ? s : clean(s));
// R16-2 (Q23.8): every option of a conflict whose tier is `open gap` (a value no source gives) names the open register entries that hold that conflict's gap in `register`. Each entry was read for the conflict
// it is listed under: it names the conflict or the value (EG-0105: C-004 22:30, C-009 11:15, C-020 19:30; EG-0241: C-001 04:00 (EPP); EG-0106: Lee's attack order C-008; EG-0107, -0108, -0109, -0111, -0114, -0115, -0118, -0119: the conflict
// of the same topic; EG-0245: Pickett's 06:00 departure C-021; EG-0290: the return of Geary's division C-025; EG-0347: Sherfy barn C-026; EG-0333: the end of the cannonade C-029; EG-0377: Williamsport C-036; EG-0198, -0470: Lee's
// arrival C-042; EG-0379: Camp Letterman C-044; EG-FX-G09, -0257: wind C-045; EG-D16-04: C-019 (written for it)). The registry check of the gate (Q23.8) fails an id that is not open or has no file.
export const CONFLICT_REGISTER = {
  'C-001': ['EG-0241', 'EG-0226'], 'C-004': ['EG-0105'], 'C-008': ['EG-0106'], 'C-009': ['EG-0105'], 'C-012': ['EG-0107'], 'C-013': ['EG-0108'], 'C-014': ['EG-0109'], 'C-015': ['EG-0109'], 'C-018': ['EG-0111'],
  'C-019': ['EG-D16-04'], 'C-020': ['EG-0105'], 'C-021': ['EG-0245'], 'C-025': ['EG-0290'], 'C-026': ['EG-0347'], 'C-029': ['EG-0333'], 'C-036': ['EG-0377'], 'C-037': ['EG-0114'], 'C-038': ['EG-0550', 'EG-0485'],
  'C-040': ['EG-0115'], 'C-042': ['EG-0198', 'EG-0470'], 'C-044': ['EG-0379'], 'C-045': ['EG-FX-G09', 'EG-0257'], 'C-046': ['EG-0118'], 'C-047': ['EG-0119'],
};
// DEC-RECON-Q02Q19-4 (Q02.5): an option whose tier is plausible-procedural states how its value stands, from its own label, source and reason, and names the open register entry EG-RECON-Q02Q19-5.
// The statement begins with the repo path of the file that holds the value (the pack removes a maker member whose value is a path; the copy audit finds none in the shipped copy).
const PROC_REG = 'EG-RECON-Q02Q19-5';
const proc = (id, o) => {
  const label = o.label || o.default_label || '', what = o.id ? id + ' option ' + o.id : id + ' ' + (o.date ? 'previous default of ' + o.date : 'conflict-level default');
  o.procedural = { generator: 'docs/battle-theatre/app/data/conflict-defaults.json: ' + what + ' is carried as written in GOVERNANCE/decisions/conflict_defaults.json by tools/bt/build_conflict_defaults.mjs (value "' + label + '"' + (o.source ? ', source field "' + o.source + '"' : '') + ')',
    seed: 'no random draw: a fixed value written in this record', distribution: 'none applies: one value, or one selectable option',
    documented_context: o.reason_not_chosen ? 'the record\'s own reason: ' + o.reason_not_chosen : 'the record\'s own label' + (o.basis ? ' and basis "' + o.basis + '"' : '') + ': ' + label,
    substitute: 'the value is carried marked plausible-procedural and selectable; the record\'s own tier statement is that it is not documented, and it is never read as documented', recorded_by: 'DEC-RECON-Q02Q19-4' };
  o.register_ids = [PROC_REG];
};
const reg = (id, o) => { if (o.tier === 'open gap') { if (!CONFLICT_REGISTER[id]) throw new Error(id + ': an open-gap option and no register entry in CONFLICT_REGISTER'); o.register = CONFLICT_REGISTER[id].slice(); } if (o.tier === 'plausible-procedural') proc(id, o); return o; };
const reasonOf = r => (r && (r.text || r)) || null;
export function build(src) {
  const out = { label: src.label, version: src.version || 1, conflicts: {} };
  for (const id of Object.keys(src.conflicts).sort()) {
    const c = src.conflicts[id];
    const e = { topic: c.topic, pdf_recommended_default: c.pdf_recommended_default, default_scenario_id: c.default_scenario_id, default_label: c.default_label, tier: c.tier, basis: c.basis,
      scenarios: c.scenarios.map(s => { const o = { id: s.id, label: s.label, source: SOURCE[s.source] || s.source }; if (s.stance) o.stance = s.stance; if (s.tier) o.tier = s.tier; const rn = reasonOf(s.reason_not_chosen); if (rn) o.reason_not_chosen = sc(rn); return reg(id, o); }),
      rationale: clean(c.rationale), product_label: c.product_label };
    if (c.class) {                                   // version 2: resolved by research (2026-11-16); the viewer shows the class, the window or gap, the drawn instant and every other value with its reason
      Object.assign(e, { class: c.class, mode: c.mode, event_date: c.event_date || null, window: c.window || null, drawn_text: c.drawn_text || null, source_panel_text: sc(c.source_panel_text),
        animation: c.animation ? { at: c.animation.at || null, rule: c.animation.rule || null, note: sc(c.animation.note || '') } : { at: null, rule: null, note: '' },
        holds: { pdf_default: { holds: c.holds.pdf_default.holds, note: sc(c.holds.pdf_default.note) }, first_delegated: { holds: c.holds.first_delegated.holds, note: sc(c.holds.first_delegated.note) } },
        positions: c.positions.map(p => { const o = { id: p.id, label: sc(p.label), kind: p.kind, tier: p.tier, stance: p.stance, scenario_ids: p.scenario_ids || [] }; const rn = reasonOf(p.reason_not_chosen); if (rn) o.reason_not_chosen = sc(rn); return reg(id, o); }),
        previous_default: reg(id, { date: c.previous_default.date, default_label: c.previous_default.default_label, tier: c.previous_default.tier }),
        what_would_change_it: sc(c.what_would_change_it), failed_searches_count: c.failed_searches_count, resolution_file: c.resolution_file });
      if (c.range) e.range = c.range;
      if (c.drawn_clamped) e.drawn_clamped = c.drawn_clamped;
      if (c.owner_note) e.owner_note = sc(c.owner_note);
    }
    if (e.tier === 'plausible-procedural') proc(id, e);
    out.conflicts[id] = e;
  }
  return out;
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const txt = JSON.stringify(build(JSON.parse(fs.readFileSync(SRC, 'utf8'))), null, 1) + '\n';
  if (process.argv.includes('--check')) { const same = fs.existsSync(OUT) && fs.readFileSync(OUT, 'utf8') === txt; console.log(same ? 'conflict-defaults.json is current' : 'conflict-defaults.json differs'); process.exit(same ? 0 : 1); }
  fs.writeFileSync(OUT, txt); console.log('wrote', path.relative(process.cwd(), OUT), txt.length, 'bytes');
}
