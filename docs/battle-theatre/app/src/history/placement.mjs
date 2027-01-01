// Placement: where a unit enters the loaded ground, where it goes and where it leaves, from data/placement.json (curated reading of printed ledger cells) and the gazetteer.
// Scenario independent: this module produces GEOMETRY (start, route, stops, departures, slots); real.mjs gives it times. Nothing here invents a coordinate:
//  * the entry is where the NAMED road crosses the edge of the loaded ground;
//  * a stop is a gazetteer place (centre + sigma) with a plausible-procedural slot inside it for each unit;
//  * a unit with no approach is left unresolved (no entry), and a unit with an approach but no stop stays in its column outside the ground (arrival edge only);
//  * a unit leaves only through a departure clause that names the road it leaves by.
// data/placement.json v2 carries, besides `approach` and `positions` (the entries that drive geometry), `departures`, `activities` and `clauses` (EVERY key-position, night-position,
// first-on-field and left-or-moved clause of the 44 ledger rows, each either transcribed or unresolved with its reason). The loader refuses any phrase that is not in the ledger cell.
import { norm, nearestOnLine, sliceLine, boxCrossings, lineLength, distM, bearingDegLL, offsetLL, simplify, polylineLength, insideBox, toXY } from './gazetteer.mjs';
import { separateGroups, shiftedPack } from './separate.mjs';
import { isoToMin } from '../clock.mjs';
import { clockAgrees, printedPeriod } from './claim-clock.mjs';
import { DIM, depthOf, widthOf, slotKind } from '../layout.mjs';
import { dayWindow, HOUR_SHEET, DayPositions, eveningOf, itemsOf } from './daypos.mjs';

export const PLAN = { outsideM: 120, entrySigmaM: 2000, simplifyM: 12, rowGapM: 12 };      // tuning values of this layer (not historical): how far outside the edge the head waits, the along-road uncertainty at the edge, route simplification, spacing of rows of columns
// Named periods the ledger uses in place of a clock. Labelled conventions, NOT historical claims: PDF B.2.2 defines [NIGHT] as after the end of civil twilight (20:04) and [DUSK] as sunset 19:32 to 20:04,
// "from the computed July 2 values"; the PDF prints sunset 19:32 for Jul 1 as well. They are applied to the date the clause prints.
export const PERIODS = { night: '20:04', evening: '19:32', dusk: '19:32' };
export const CELLS = ['key_positions', 'night_positions', 'first_on_field', 'left_or_moved'];
export const CLAIM_FIDELITY_OK = ['passed_full_read', 'corrected'], CLAIM_TIERS_OK = ['documented', 'inferred'];
export const KINDS = ['stop', 'approach', 'departure', 'activity', 'formation', 'record'];

// round 9 (DEC-CIN9-1): a group whose approach is shorter than 30 m has no bearing from where it comes; it faces the way its road runs there (never "north" for want of a bearing, which left each unit to stand with the heading of its own last leg)
/** round 9: a move (dx, dy metres) of a whole group is allowed only if every unit's slot, moved, still stands on the loaded ground with room for its column (half its depth and 10 m) */
export const groupAllow = (ls, pack, box) => { const dep = new Map(ls.map(l => [l.id, l.depth])); return (dx, dy) => ls.every(l => insideBox(offsetLL(pack.get(l.id).slot, dx, dy), box, dep.get(l.id) / 2 + 10)); };
export const tangentDeg = (line, p) => { if (!line || line.length < 2) return 0; const n = nearestOnLine(line, p), i = Math.max(0, Math.min(n.index ?? 0, line.length - 2)); return distM(line[i], line[i + 1]) > 0.5 ? bearingDegLL(line[i], line[i + 1]) : 0; };
const pointAt = (line, s) => { const p = sliceLine(line, s, s); return p.length ? p[0] : { ...line[0] }; };
const MON = { Jun: 0, Jul: 30 };
// is month/day printed in the cell text?  Handles "Jul 1", "Jul 1-2", "Jun 30-Jul 1", "Jul 4-5" (a range covers every day in it)
export function datePrinted(cell, mm, dd) {
  const want = (mm === '06' ? 0 : 30) + dd, re = /\b(Jun|Jul)\s+(\d{1,2})(?:\s*-\s*(?:(Jun|Jul)\s+)?(\d{1,2}))?/g; let m;
  while ((m = re.exec(cell || ''))) { const a = MON[m[1]] + +m[2], b = m[4] ? (MON[m[3] || m[1]] + +m[4]) : a; if (want >= a && want <= b) return true; }
  return false;
}
const clockPrinted = (hhmm, text) => text.includes(hhmm) || (hhmm === '12:00' && /\bnoon\b/i.test(text)) || (hhmm === '00:00' && /\bmidnight\b/i.test(text));

// ---- ROAD CONFLICTS (round 16, DEC-CIN16-ENGINE-1). A conflict about the road of approach is carried as a conflict of the product (CF-ROAD-*): its readings are the roads the sources name, the STARTING reading is a
// delegated choice (labelled as one, reversible), every other reading is selectable and re-draws the unit's path on its own road. Nothing here chooses a road: the starting reading is the data's, the loader re-checks every
// reading's evidence (a claim the loader may use, a phrase found in it; or the documented approach records of the formations the reading is taken from).
export const ROAD_CONFLICT_LABEL = 'Default chosen under delegated authority, reversible by the owner';
export const ROAD_TIERS = ['inferred', 'plausible-procedural'];
// round 17 (DEC-RECON-ARRIVALS-2): the RECONSTRUCTED road of approach (kind 'reconstructed') and the reconstructed place named in a report's words (rule 2 of reconstructions.json, amended by DEC-ARRIVALS-RULE2-1).
// The product marking of both is RECON_LABEL; NAMED_PLACE_SIGMA_M is a TUNING value of this layer (not historical): the least uncertainty given to a place that a report names in words without a distance.
export const RECON_LABEL = 'RECONSTRUCTED, not documented';
export const NAMED_PLACE_SIGMA_M = 200;
const wordsBad = (me, ws, bad, what = 'report words') => { if (!Array.isArray(ws) || !ws.length) { bad.push(`${me}: ${what} are required (report, page, a phrase of at most 15 words, what it says)`); return; } for (const w of ws) if (!w || !w.report || !w.page || !w.phrase || w.phrase.trim().split(/\s+/).length > 15 || !w.says) bad.push(`${me}: a report-words item names its report, its page, a phrase of at most 15 words and what it says`); };
export function roadConflictEntry(r, st, unit, k) {
  const ev = ((st && st.evidence) || []).filter(e => !e.unit || e.unit === unit || (r.formation_of || {})[unit] === e.unit), road = ev.find(e => e.role === 'road') || ev[0] || null;
  return { id: `ARC-${String(k).padStart(2, '0')}`, kind: 'conflict', conflict: r.id, unit, road: st ? st.road : null, reading: r.start, start: r.start, tier: st ? st.tier : null, modelled: !!st && st.basis !== 'claims', register: r.register, decision: r.decision,
    phrase: road ? road.phrase : '', phrase_in: road ? road.phrase_in : null, claim: road ? road.claim : null, claims: ev.map(e => e.claim) };
}

export class Placement {
  // `claimsDoc` (data/placement-claims.json, optional): entries read from the OR27 position ledgers. They are merged after the entries of the PDF ledger rows and carry `claim` (the ledger claim)
  // where the others carry `row`/`cell`; the loader checks each against the digest of its claim (validateClaimEntry), as it checks the others against the printed cell.
  constructor({ doc, claimsDoc, siblingDoc, reconDoc, dayClaims, gaz, units, rows, box, gateOf }) {
    this.doc = doc; this.cdoc = claimsDoc || null; this.gaz = gaz; this.units = units; this.by = new Map(units.map(u => [u.id, u])); this.rows = new Map(rows.map(r => [r.id, r])); this.box = box;
    const c = this.cdoc || {}; this.claims = c.claims || {};
    this.absent = c.documented_absent || [];                                              // leaf units the record places away from the field for the whole battle (history layer v8, DEC-023E): not drawn, not counted
    // round 16 (DEC-CIN16-ENGINE-1): ROAD CONFLICTS (placement-claims.json `road_conflicts`): a source conflict about the road of approach of a unit (the reports name different roads, or a report names the formation the unit
    // went with and not the road). Each unit of a conflict gets one approach entry of kind 'conflict' on the STARTING reading (a delegated choice, labelled as one); every other reading is selectable and draws the unit's path on its road.
    // A unit with such an entry is not blocked by `approach_block` (the block is what the conflict carries as readings: `supersedes_block`) and is never a "documented sibling" of the sibling rule.
    // DEC-RECON-ROSTER-2: a conflict may name a FORMATION whose batteries or regiments the roster holds as children (`formation_units`: an explicit, per-conflict opt-in list, each id also in `units`); the conflict then applies to the
    // LEAVES of that formation (expandRoadConflict). A conflict that names a formation without that opt-in is still refused (validateRoadConflicts: "is not a leaf unit"), as is an opt-in for an id that is a leaf, is not in `units`, or is unknown.
    this.rc = [...(c.road_conflicts || []), ...((reconDoc && reconDoc.road_conflicts) || [])].map(r => this.expandRoadConflict(r)); this.rcBy = new Map(this.rc.map(r => [r.id, r]));
    const rcUnits = new Set(this.rc.filter(r => r.supersedes_block).flatMap(r => r.units_authored || r.units));
    this.block = (c.approach_block || []).filter(b => !rcUnits.has(b.unit));                // units that take no approach from a formation above (the reports disagree: DEC-014); listed, never resolved
    this.blockSuperseded = (c.approach_block || []).filter(b => rcUnits.has(b.unit));
    this.sib = siblingDoc || null;                                                          // data/sibling-approach.json (v6, DEC-015): MODELLED roads of approach taken from the sibling formations of a corps
    this.rcEntries = []; { let k = 0; for (const r of this.rc) { const st = (r.readings || []).find(x => x.key === r.start); for (const u of r.units || []) this.rcEntries.push(roadConflictEntry(r, st, u, ++k)); } }
    this.ap = [...doc.approach, ...(c.approach || []), ...this.rcEntries, ...(siblingDoc ? siblingDoc.approach : [])]; this.po = [...doc.positions, ...(c.positions || [])]; this.dep = [...(doc.departures || []), ...(c.departures || [])]; this.act = [...(doc.activities || []), ...(c.activities || [])]; this.cl = doc.clauses || [];
    this.gateOf = gateOf || (() => -Infinity);
    // round 12 (DEC-CIN12-1): RECONSTRUCTED stops (data/reconstructions.json): a unit whose record places it nowhere single is drawn at places read from the sheets and reports that the record does hold, at times that the
    // reports bound; plausible-procedural, marked on the card, registered (EG-0071). The stops join the ledger stops (`po`) as entries with `recon: true`; their places are Bachelder day labels registered as places of the gazetteer.
    this.recon = reconDoc || null; this.dayClaims = dayClaims || {}; this.reconPlaces = new Map();
    if (this.recon) {
      for (const p of this.recon.places || []) { if (p.named) { const pl = { id: p.id, name: p.name, center: { lng: p.lng, lat: p.lat }, sigma_m: p.sigma_m, line: null, kind: p.kind || 'reconstructed position', reconstructed: true, named: true, claim: null, unit: p.unit }; this.reconPlaces.set(p.id, pl); gaz.addPlace(pl); continue; }
        const c = this.dayClaims[p.claim]; if (!c) throw new Error(`reconstructions.json: place ${p.id}: claim ${p.claim} is not in daypositions.json`); const pl = { id: p.id, name: p.name, center: { lng: c.lng, lat: c.lat }, sigma_m: c.sigma_m, line: null, kind: p.kind || 'reconstructed position', reconstructed: true, claim: p.claim, unit: c.unit }; this.reconPlaces.set(p.id, pl); gaz.addPlace(pl); }
      this.po = [...this.po, ...(this.recon.positions || []).map(e => ({ ...e, recon: true }))]; this.ap = [...this.ap, ...(this.recon.approach || []), ...(this.recon.roads || [])];      // the modelled roads of the reconstructed units (kind sibling, the rule of DEC-015)
    }
  }
  // ---- an entry read from a ledger claim: every field is re-checked against the claim's own digest (id, unit, verified, fidelity, tier, quote, printed words, printed clock)
  validateClaimEntry(e, what) {
    const bad = [], me = `${e.id}`, C = this.claims, c = C[e.claim], unitsOf = e.units || [e.unit];
    if (!c) return [`${me}: claim ${e.claim} is not in placement-claims.json`];
    for (const id of e.claims || [e.claim]) { const k = C[id]; if (!k) bad.push(`${me}: claim ${id} is not in placement-claims.json`); else if (k.verified !== true || !CLAIM_FIDELITY_OK.includes(k.fidelity) || !CLAIM_TIERS_OK.includes(k.tier)) bad.push(`${me}: claim ${id} may not be used (verified ${k.verified}, fidelity ${k.fidelity}, tier ${k.tier})`); }
    for (const u of unitsOf) { if (!this.by.has(u)) bad.push(`${me}: unknown unit ${u}`); else if (what !== 'activity' && u !== c.unit) bad.push(`${me}: unit ${u} is not the unit of claim ${e.claim} (${c.unit})`); }
    if (!['inferred', 'plausible-procedural'].includes(e.tier)) bad.push(`${me}: tier ${e.tier}`);
    if (!e.phrase || e.phrase.trim().split(/\s+/).length > 15) bad.push(`${me}: a phrase of at most 15 words is required`);
    else if (e.phrase_in === 'record') { if (!e.record || e.record !== c.report) bad.push(`${me}: a record phrase names the record of its claim (${c.report})`); }
    else {
      const f = { quote: c.quote, 'place.printed': c.place.printed, direction_or_road: c.place.direction_or_road }[e.phrase_in];
      if (f == null || /\[/.test(f) && e.phrase_in === 'direction_or_road') bad.push(`${me}: phrase_in ${e.phrase_in} is not a printed field of claim ${e.claim}`);
      else if (!norm(f).includes(norm(e.phrase))) bad.push(`${me}: the phrase “${e.phrase}” is not in the ${e.phrase_in} of claim ${e.claim}: “${f}”`);
    }
    if (what === 'approach' || what === 'departure') { const g = this.gaz.resolve(e.road); if (!g || !g.line) bad.push(`${me}: road "${e.road}" is not a gazetteer line`); }
    if (what === 'position') {
      const pl = this.gaz.resolve(e.place); if (!pl) bad.push(`${me}: place "${e.place}" does not resolve`); else { if (pl.stream || (!pl.line && pl.sigma_m > 1500)) bad.push(`${me}: place "${e.place}" is too broad to stand a unit in`); if (e.sigma_m !== pl.sigma_m) bad.push(`${me}: sigma_m ${e.sigma_m} is not the gazetteer's ${pl.sigma_m}`); if (c.place.gazetteer_ref !== pl.id) bad.push(`${me}: ${pl.id} is not the gazetteer place the ledger references for claim ${e.claim} (${c.place.gazetteer_ref})`); }
    }
    if (what === 'position' || what === 'departure') {
      if (!e.t || isoToMin(e.t) == null) bad.push(`${me}: bad time ${e.t}`);
      else if (e.t_basis === 'printed') { if (e.t !== c.when.t_iso) bad.push(`${me}: ${e.t} is not the t_iso of claim ${e.claim} (${c.when.t_iso})`); else if (!clockAgrees(c.when.printed, e.t).ok) bad.push(`${me}: the printed words “${c.when.printed}” do not give ${e.t}`); }
      else if (e.t_basis === 'convention') {
        const per = printedPeriod(c.when.printed); if (!per || per !== e.period || !(e.period in PERIODS)) bad.push(`${me}: the period “${e.period}” is not printed in “${c.when.printed}”`); else if (e.t !== `${c.when.date}T${PERIODS[per]}`) bad.push(`${me}: ${e.t} is not the ${per} convention of ${c.when.date}`);
      } else bad.push(`${me}: t_basis ${e.t_basis}`);
    }
    return bad;
  }
  // ---- a MODELLED road of approach (v6, DEC-015, kind 'sibling'): the road is the one every documented sibling formation of the corps names. Nothing here reads a claim: the record names the approach
  // records it rests on, and the loader recomputes the set of documented siblings and refuses the record unless it is complete, unanimous and crosses the loaded ground.
  validateSibling(e) {
    const bad = [], me = e.id, own = this.ap.filter(a => a.kind !== 'sibling' && a.kind !== 'conflict' && a.kind !== 'reconstructed');      // a modelled or conflicted road is never a documented sibling (round 16)
    if (e.modelled !== true || e.tier !== 'plausible-procedural') bad.push(`${me}: a sibling road is modelled and plausible-procedural`);
    if (!this.by.has(e.unit)) { bad.push(`${me}: unknown unit ${e.unit}`); return bad; }
    const road = this.gaz.resolve(e.road); if (!road || !road.line) { bad.push(`${me}: road "${e.road}" is not a gazetteer line`); return bad; }
    const cu = this.chain(e.unit);
    if (!this.by.has(e.formation) || e.formation === e.unit || !cu.includes(e.formation)) bad.push(`${me}: ${e.formation} is not a formation above ${e.unit}`);
    if (this.by.has(e.formation) && ['corps', 'army'].includes(this.by.get(e.unit).level)) bad.push(`${me}: a modelled road is never attached at corps or army level`);
    if (cu.some(x => own.some(a => a.unit === x))) bad.push(`${me}: a road is printed for a formation on the line of command of ${e.unit}; the nearer printed road is used and no road is modelled`);
    if (cu.some(x => this.block.some(b => b.unit === x))) bad.push(`${me}: the reports of the line of command disagree (approach_block); no road is modelled`);
    const docs = own.filter(a => this.by.has(a.unit) && a.unit !== e.formation && this.chain(a.unit).includes(e.formation) && !cu.includes(a.unit) && !this.entryOf(a).error);
    // round 16 (DEC-CIN16-ENGINE-1): a formation whose own reports contradict the sibling roads (sibling-review.json own_route_formations, copied to the file) is never given a sibling road; and a road taken from a formation BELOW the
    // corps (the nearest formation with documented formations, DEC-CIN16-ROUTES-1) rests on documented records of at least two of that formation's own sub-formations: one record cannot draw the rest of its division
    const guard = (this.sib && this.sib.own_route_formations) || {}, gf = cu.find(x => guard[x]);
    if (gf) bad.push(`${me}: ${gf} has its own route (own_route_formations): no sibling road is modelled for a unit under it`);
    if (this.by.has(e.formation) && !['corps', 'army'].includes(this.by.get(e.formation).level)) {
      const kids = new Set(docs.map(a => { const ac = this.chain(a.unit); return ac[ac.indexOf(e.formation) - 1]; }));
      if (kids.size < 2 && !((this.sib && this.sib.nearest_formation_corroborated) || {})[e.formation]) bad.push(`${me}: a road taken from ${e.formation}, a formation below the corps, rests on records of at least two of its sub-formations, or on the corroboration named in sibling-review.json nearest_formation_corroborated (found: ${[...kids].join(', ') || 'none'})`);
    }
    const want = docs.map(a => a.id).sort().join(','), have = (e.siblings || []).map(s => s.ap).sort().join(',');
    if (!docs.length) bad.push(`${me}: no documented sibling formation under ${e.formation}`);
    if (want !== have) bad.push(`${me}: the documented siblings under ${e.formation} are ${want || 'none'}, the record lists ${have || 'none'}`);
    for (const a of docs) if (this.gaz.resolve(a.road).id !== road.id) bad.push(`${me}: sibling ${a.id} names ${a.road}, not ${e.road}: the siblings disagree, so no road is modelled`);
    for (const s of e.siblings || []) { const a = own.find(x => x.id === s.ap); if (!a || a.unit !== s.unit || a.road !== s.road || a.phrase !== s.phrase) bad.push(`${me}: sibling ${s.ap} is not copied from its approach record`); }
    for (const id of e.claims || []) if (!this.claims[id]) bad.push(`${me}: claim ${id} is not in placement-claims.json`);
    const en = this.entryOf(e); if (en.error) bad.push(`${me}: ${en.error}`);
    for (const l of e.leaves || []) if (!this.by.has(l) || !this.chain(l).includes(e.unit)) bad.push(`${me}: leaf ${l} is not under ${e.unit}`);
    if (!(e.leaves || []).length) bad.push(`${me}: no leaf unit`);
    if (e.decision !== 'DEC-015' || !e.register) bad.push(`${me}: the decision and the register entry are named`);
    return bad;
  }
  // ---- the own (documented, non-modelled) approach records at or below the formations a road reading is taken from: { ap, unit, unit_name, road, tier, source, claim/row, page, phrase ... } (the card lists them with page and words)
  roadDocs(rc, rd) {
    const own = this.ap.filter(a => a.kind !== 'sibling' && a.kind !== 'conflict' && a.kind !== 'reconstructed' && this.by.has(a.unit)), cu = new Set(rc.units.flatMap(u => this.chain(u).slice(1)));
    const out = [];
    for (const f of rd.from || []) for (const a of own) {
      const ac = this.chain(a.unit); if (!ac.includes(f)) continue;
      if (rc.units.some(u => ac.includes(u))) continue;                                  // a record under the conflicted unit itself is not a reading of the formation
      if (out.some(x => x.ap === a.id)) continue;
      const c = a.claim ? (this.claims[a.claim] || null) : null;
      out.push({ ap: a.id, unit: a.unit, unit_name: this.by.get(a.unit).name, formation: f, ancestor: cu.has(f), road: a.road, tier: a.tier, source: a.claim ? 'claim' : 'ledger_row', ...(a.claim ? { claim: a.claim, claims: a.claims, report: c && c.report, ...(c && c.source_kind ? { source_kind: c.source_kind, work: c.work } : {}), page: c && c.page, ledger: c && c.ledger, claim_tier: a.claim_tier } : { row: a.row, cell: a.cell }),
        phrase: a.phrase, phrase_in: a.phrase_in || 'ledger_cell', ...(a.concordance ? { concordance: a.concordance.id, printed_name: a.concordance.printed_name } : {}), ...(a.identification ? { identification: a.identification } : {}) });
    }
    return out;
  }
  // DEC-RECON-ROSTER-2. The leaves under the formations a conflict opts in (`formation_units`). Returns the conflict itself when it opts in nothing; otherwise a COPY (the loaded document is never mutated) whose `units` are the authored
  // units with each opted-in formation replaced by its leaf descendants, `units_authored` the list as the data wrote it and `formation_of` the map leaf -> formation. An id that cannot be expanded (unknown, a leaf, not in `units`) is left
  // in `units` as authored so that validateRoadConflicts refuses it with its own words: nothing is silently dropped or widened here.
  expandRoadConflict(r) {
    const F = Array.isArray(r.formation_units) ? r.formation_units : null; if (!F || !F.length) return r;
    const leavesOf = id => { const u = this.by.get(id); return !u ? [] : u.children.length ? u.children.flatMap(leavesOf) : [id]; };
    const ok = f => (r.units || []).includes(f) && this.by.has(f) && this.by.get(f).children.length > 0 && leavesOf(f).length > 0;
    const units = []; for (const u of r.units || []) for (const x of (F.includes(u) && ok(u) ? leavesOf(u) : [u])) if (!units.includes(x)) units.push(x);
    const formation_of = {}; for (const f of F) if (ok(f)) for (const l of leavesOf(f)) formation_of[l] = f;
    return { ...r, units, units_authored: r.units, formation_of };
  }
  // does the evidence item of a reading speak for this unit? (the unit's own, one that names no unit, or the one of the formation the conflict applies to the unit through)
  static evidenceFor(r, e, unit) { return !e.unit || e.unit === unit || (r.formation_of || {})[unit] === e.unit; }
  // checks of the road conflicts (the data's own words are never trusted): units, readings, starting view, every claim and phrase, every formation reading
  validateRoadConflicts() {
    const bad = [], ids = new Set(), usedUnits = new Map(), CODE = /^CF-ROAD-[A-Z0-9-]+$/;
    for (const r of this.rc) {
      const me = r.id || '(road conflict)'; if (!CODE.test(r.id || '')) bad.push(`${me}: the id of a road conflict is CF-ROAD-...`); if (ids.has(r.id)) bad.push(`${me}: duplicate`); ids.add(r.id);
      if (!r.topic || r.topic.length < 20 || !r.register || !r.decision) bad.push(`${me}: a topic, the register entry and the decision are named`);
      if (r.edge_only_ok !== undefined && (r.edge_only_ok !== true || !(r.readings || []).every(x => x.basis === 'reconstructed'))) bad.push(`${me}: edge_only_ok is true only for a conflict all of whose readings rest on the words of reports (basis reconstructed)`);
      if (!['weighted', 'irreducible'].includes(r.class) || !r.class_why || r.class_why.length < 30) bad.push(`${me}: the class of the conflict (weighted or irreducible: a road is drawn, so never settled or gap) and the reason for it are required (CF-9)`);
      if (!(r.units || []).length) bad.push(`${me}: no unit`);
      if (r.formation_units !== undefined) {                                                  // DEC-RECON-ROSTER-2: the opt-in is checked on the data as authored
        const au = r.units_authored || r.units || [];
        if (!Array.isArray(r.formation_units) || !r.formation_units.length) bad.push(`${me}: formation_units is a non-empty list of unit ids`);
        else for (const f of r.formation_units) { const fu = this.by.get(f); if (!fu) bad.push(`${me}: formation_units names unknown unit ${f}`); else if (!fu.children.length) bad.push(`${me}: formation_units names ${f}, which is a leaf unit (a leaf needs no opt-in)`); if (!au.includes(f)) bad.push(`${me}: formation_units names ${f}, which is not one of the units of the conflict`); }
      }
      for (const u of r.units || []) { const un = this.by.get(u); if (!un) bad.push(`${me}: unknown unit ${u}`); else if (un.children.length) bad.push(`${me}: ${u} is not a leaf unit`); if (usedUnits.has(u)) bad.push(`${me}: ${u} is also in ${usedUnits.get(u)}`); usedUnits.set(u, me);
        if (un && this.ap.some(a => (a.unit === u || a.unit === (r.formation_of || {})[u]) && a.kind !== 'conflict' && a.kind !== 'sibling')) bad.push(`${me}: ${u} has an approach record of its own: a road conflict is for a unit with none`);
        if (this.block.some(b => b.unit === u || b.unit === (r.formation_of || {})[u])) bad.push(`${me}: ${u} has an approach_block that this conflict does not supersede`); }      // DEC-RECON-ROSTER-2: a block named on the formation the conflict applies through counts for each of its leaves
      const au = r.units_authored || r.units || [];                                           // the approach_block names the unit as the data wrote it (a formation, DEC-RECON-ROSTER-2)
      for (const b of this.blockSuperseded) if (au.includes(b.unit) && !r.supersedes_block) bad.push(`${me}: ${b.unit}: supersedes_block is required`);
      if (r.supersedes_block && !au.some(u => this.blockSuperseded.some(b => b.unit === u))) bad.push(`${me}: supersedes_block names no approach_block`);
      const rs = r.readings || [], keys = rs.map(x => x.key);
      if (rs.length < 2 || new Set(keys).size !== keys.length) bad.push(`${me}: at least two readings with distinct keys`);
      if (!keys.includes(r.start)) bad.push(`${me}: the starting reading ${r.start} is not one of the readings`);
      for (const rd of rs) {
        const rm = `${me}/${rd.key}`, road = this.gaz.resolve(rd.road);
        if (!road || !road.line) { bad.push(`${rm}: road "${rd.road}" is not a gazetteer line`); continue; }
        if (!boxCrossings(road.line, this.box).some(c => c.inward) && !boxCrossings(road.line.slice().reverse(), this.box).some(c => c.inward)) bad.push(`${rm}: road "${rd.road}" does not cross into the loaded ground`);
        if (!ROAD_TIERS.includes(rd.tier)) bad.push(`${rm}: tier ${rd.tier} (a road reading is inferred or plausible-procedural: the tier of a claim is on the claim)`);
        if (!['claims', 'formations', 'reconstructed'].includes(rd.basis)) bad.push(`${rm}: basis ${rd.basis}`);
        if (rd.basis === 'reconstructed') wordsBad(rm, rd.words, bad);                       // round 17 (DEC-RECON-ARRIVALS-2): a reading whose road is a division-level statement of a report (no claim of the unit's own): the words, never a claim
        if (!rd.label || !rd.why || rd.why.length < 30) bad.push(`${rm}: a label and a why are required`);
        if (rd.key !== r.start && (!rd.why_not_default || rd.why_not_default.length < 30)) bad.push(`${rm}: why this reading is not the starting view is required`);
        // evidence: ledger claims the reading reads (a claim the loader may use and a phrase of at most 15 words found in it). A reading 'claims' is carried by evidence of role road for every unit; a reading 'formations' may add
        // evidence of the attachment (never a road: its road is the documented records of the formations)
        if (rd.basis === 'claims' && !(rd.evidence || []).length) bad.push(`${rm}: no evidence`);
        if (rd.basis === 'claims') for (const u of r.units || []) if (!(rd.evidence || []).some(e => e.role === 'road' && Placement.evidenceFor(r, e, u))) bad.push(`${rm}: ${u} has no evidence of role road`);
        for (const e of rd.evidence || []) {
          if (!['road', 'attachment', 'position'].includes(e.role)) bad.push(`${rm}: evidence role ${e.role}`);
          if (rd.basis === 'formations' && e.role === 'road') bad.push(`${rm}: a reading taken from formations has no evidence of role road of its own`);
          if (e.unit && !(r.units_authored || r.units).includes(e.unit)) bad.push(`${rm}: evidence unit ${e.unit} is not a unit of the conflict`);
          if (e.role === 'road' && (!e.identification || e.identification.length < 30)) bad.push(`${rm}: ${e.claim}: a road evidence names its identification (what the printed words say about the road)`);
          bad.push(...this.validateClaimEntry({ id: `${rm}:${e.claim}`, claim: e.claim, unit: e.unit || (this.claims[e.claim] || {}).unit, phrase: e.phrase, phrase_in: e.phrase_in, record: e.record, tier: 'inferred' }, 'attachment'));
        }
        if (rd.basis === 'formations') {
          const docs = this.roadDocs(r, rd);
          if (!(rd.from || []).length || !(rd.from || []).every(f => this.by.has(f))) bad.push(`${rm}: the formations a reading is taken from exist`);
          if (!docs.length) bad.push(`${rm}: no documented approach record at or below ${(rd.from || []).join(', ')}`);
          for (const d of docs) if (this.gaz.resolve(d.road).id !== road.id) bad.push(`${rm}: ${d.ap} (${d.unit}) names ${d.road}, not ${rd.road}: the formation's records disagree`);
        }
      }
    }
    return bad;
  }
  // the conflict that bears on a unit, and the reading a choice names; a choice that names no reading of the conflict (the delegated default, 'recommended', 'range', anything else) is the starting view
  roadConflictOf(unit) { return this.rc.find(r => (r.units || []).includes(unit)) || null; }
  readingFor(rc, key) { return (rc.readings || []).find(x => x.key === key) || rc.readings.find(x => x.key === rc.start); }
  // a view of this placement in which the named road conflicts take the named readings (sel: Map conflict id -> reading key). Same data, other roads for the entries of those conflicts; the entry cache is its own.
  variant(sel) {
    const v = Object.create(this); v._entry = new Map();
    v.ap = this.ap.map(a => { if (a.kind !== 'conflict') return a; const rc = this.rcBy.get(a.conflict), rd = this.readingFor(rc, sel.get(a.conflict)); return rd.key === a.reading ? a : { ...a, road: rd.road, reading: rd.key, tier: rd.tier, modelled: rd.basis !== 'claims' }; });
    return v;
  }
  // ---- the reconstructed stops of round 12 (DEC-CIN12-1). Everything that can be checked from the page's own data is checked here (the ledger quotes are re-found in the ledgers by tests/cinema12-reconstruction.test.mjs, which
  // reads the position ledgers from disk): the places are Bachelder labels of the unit's own line of command whose coordinates and sigma are the claim's own; every stop is plausible-procedural or inferred, carries its basis
  // (at least one report or sheet claim, each with a phrase of at most 15 words), a time window that its time lies in, and names the conflict of the register that bounds its time when the reports disagree.
  validateRecon() {
    const bad = [], R = this.recon; if (!R) return bad;
    if (R.decision !== 'DEC-CIN12-1' || !R.register) bad.push('reconstructions.json: the decision and the register entry are named');
    for (const p of R.places || []) {
      if (p.named) {                                                                  // rule 2, amended (DEC-ARRIVALS-RULE2-1): a place a report names in words; the centre is a gazetteer place's own or a structure the repository holds (checked against the file by tests), the uncertainty is never less than the stated distance or the tuning minimum
        const me = `place ${p.id}`; if (!this.by.has(p.unit)) bad.push(`${me}: unknown unit ${p.unit}`);
        if (!p.anchor || !['gazetteer', 'structure'].includes(p.anchor.kind) || !p.anchor.name) bad.push(`${me}: a named place names its anchor (a gazetteer place or a structure of the repository)`);
        else if (p.anchor.kind === 'gazetteer') { const g = this.gaz.resolve(p.anchor.name); if (!g || !g.center || g.kind === 'line' || g.stream) bad.push(`${me}: anchor "${p.anchor.name}" is not a point or area of the gazetteer`); else { if (p.lng !== g.center.lng || p.lat !== g.center.lat) bad.push(`${me}: the centre is the anchor's own (${g.center.lng}, ${g.center.lat})`); if (p.sigma_m !== Math.max(NAMED_PLACE_SIGMA_M, g.sigma_m || 0, p.distance_m || 0)) bad.push(`${me}: the uncertainty is the greatest of the tuning minimum, the anchor's and the stated distance`); } }
        else if (!p.anchor.file || !p.anchor.id) bad.push(`${me}: a structure anchor names its file and id`); else if (p.sigma_m !== Math.max(NAMED_PLACE_SIGMA_M, p.distance_m || 0)) bad.push(`${me}: the uncertainty is the greater of the tuning minimum and the stated distance`);
        if (p.distance_m != null && !(p.distance_m > 0)) bad.push(`${me}: distance_m`);
        wordsBad(me, p.words, bad); if (!p.identification || p.identification.length < 30) bad.push(`${me}: the identification of the words with the anchor is stated`);
        if (p.tier !== 'plausible-procedural' || !p.register || !p.decision) bad.push(`${me}: a named place is plausible-procedural and names its register entry and decision`);
        if (!(p.lng >= this.box.lng0 && p.lng <= this.box.lng1 && p.lat >= this.box.lat0 && p.lat <= this.box.lat1)) bad.push(`${me}: the place lies outside the loaded ground`);
        continue;
      }
      const c = this.dayClaims[p.claim], me = `place ${p.id}`; if (!c) { bad.push(`${me}: claim ${p.claim} is not in daypositions.json`); continue; }
      if (c.tier !== 'documented' || c.verified !== true || c.ocr_uncertain) bad.push(`${me}: claim ${p.claim} may not be used (tier ${c.tier}, verified ${c.verified})`);
      if (p.lng !== c.lng || p.lat !== c.lat || p.sigma_m !== c.sigma_m) bad.push(`${me}: the coordinates and the sigma are the claim's own (${c.lng}, ${c.lat}, ${c.sigma_m})`);
      if (!this.by.has(p.unit) || c.unit !== p.unit) bad.push(`${me}: unit ${p.unit} is not the unit of claim ${p.claim} (${c.unit})`);
      if (p.role && !['start', 'end', 'arrow', 'intermediate', 'evening', 'day'].includes(p.role)) bad.push(`${me}: role ${p.role}`);
    }
    for (const a of R.approach || []) { if (a.kind !== 'sibling' || a.modelled !== true) bad.push(`${a.id}: a road of a reconstructed unit is a modelled sibling road`); const us = new Set((R.positions || []).flatMap(e => e.units)); if (!us.has(a.unit)) bad.push(`${a.id}: ${a.unit} has no reconstructed stop`); }
    for (const r of R.roads || []) {                                              // round 17 (DEC-RECON-ARRIVALS-2): a RECONSTRUCTED road of approach: the road a division-level statement of a report supports, for a unit whose own line of command prints none
      const me = r.id || '(reconstructed road)', un = this.by.get(r.unit);
      if (r.kind !== 'reconstructed' || r.modelled !== true || !ROAD_TIERS.includes(r.tier)) bad.push(`${me}: a reconstructed road is modelled, inferred or plausible-procedural`);
      if (r.label !== RECON_LABEL) bad.push(`${me}: the product marking is "${RECON_LABEL}"`);
      if (!r.decision || !r.register || !r.why || r.why.length < 40) bad.push(`${me}: the decision, the register entry and a why are named`);
      wordsBad(me, r.words, bad);
      if (!un) { bad.push(`${me}: unknown unit ${r.unit}`); continue; }
      const road = this.gaz.resolve(r.road); if (!road || !road.line) bad.push(`${me}: road "${r.road}" is not a gazetteer line`); else { const en = this.entryOf(r); if (en.error) bad.push(`${me}: ${en.error}`); }
      if (['corps', 'army'].includes(un.level) && !r.allow_corps_level) bad.push(`${me}: a reconstructed road is attached below the corps unless the record says why not (allow_corps_level)`);
      const cu = this.chain(r.unit), printed = this.ap.filter(a => a.kind !== 'sibling' && a.kind !== 'conflict' && a.kind !== 'reconstructed' && this.by.has(a.unit));
      if (cu.some(x => printed.some(a => a.unit === x))) bad.push(`${me}: a road is printed for a formation on the line of command of ${r.unit}; no road is reconstructed`);
      if ([...cu, ...(r.leaves || [])].some(x => this.rc.some(c => (c.units || []).includes(x) || (c.units_authored || []).includes(x)))) bad.push(`${me}: a road conflict already carries ${r.unit}`);
      if (cu.slice(1).some(x => (R.roads || []).some(o => o !== r && o.unit === x))) bad.push(`${me}: a reconstructed road is already attached above ${r.unit}`);
      if (!(r.leaves || []).length) bad.push(`${me}: no leaf unit`); for (const l of r.leaves || []) if (!this.by.has(l) || !this.chain(l).includes(r.unit)) bad.push(`${me}: leaf ${l} is not under ${r.unit}`);
      if (r.attached_to) {                                                           // the single-reading ATTACHMENT record (round 17): the road is the one the documented approach records of the formation the reports attach the unit to name; the loader re-reads them
        if (!this.by.has(r.attached_to)) bad.push(`${me}: unknown formation ${r.attached_to}`);
        else { const docs = this.roadDocs({ units: r.leaves || [r.unit] }, { from: [r.attached_to] }), rd = road && road.line ? road : null; if (!docs.length) bad.push(`${me}: no documented approach record at or below ${r.attached_to}`); for (const d of docs) if (rd && this.gaz.resolve(d.road).id !== rd.id) bad.push(`${me}: ${d.ap} (${d.unit}) names ${d.road}, not ${r.road}: the formation's records disagree`); }
      }
    }
    const ids = new Set(), placeIds = new Set((R.places || []).map(p => p.name));
    for (const e of R.positions || []) {
      const me = e.id; if (ids.has(me)) bad.push(`${me}: duplicate`); ids.add(me);
      if (!['inferred', 'plausible-procedural'].includes(e.tier)) bad.push(`${me}: tier ${e.tier}`);
      for (const u of e.units || []) if (!this.by.has(u)) bad.push(`${me}: unknown unit ${u}`);
      if (!(e.units || []).length) bad.push(`${me}: no unit`);
      const pl = this.gaz.resolve(e.place); if (!pl) bad.push(`${me}: place "${e.place}" does not resolve`); else if (!pl.reconstructed) bad.push(`${me}: place "${e.place}" is not a reconstructed place`); else for (const u of e.units || []) if (!this.chain(pl.unit).includes(u) && !this.chain(u).includes(pl.unit)) bad.push(`${me}: the place ${pl.id} belongs to ${pl.unit}, not to ${u}`);
      for (const v of e.via || []) { const vp = this.gaz.resolve(v); if (!vp) bad.push(`${me}: via "${v}" does not resolve`); }
      if (e.formation && !['line', 'column_fours'].includes(e.formation)) bad.push(`${me}: formation ${e.formation}`);
      if (e.face_to) { const f = this.gaz.resolve(e.face_to); if (!f || !f.reconstructed) bad.push(`${me}: face_to "${e.face_to}" is not a reconstructed place`); }
      const tm = isoToMin(e.t); if (tm == null) bad.push(`${me}: bad time ${e.t}`);
      if (e.t_basis !== 'reconstructed') bad.push(`${me}: t_basis ${e.t_basis}`);
      if (!e.window || isoToMin(e.window.from) == null || isoToMin(e.window.to) == null || !(isoToMin(e.window.from) <= tm && tm <= isoToMin(e.window.to))) bad.push(`${me}: the time ${e.t} is not inside its window ${JSON.stringify(e.window)}`);
      if (e.depart && !(isoToMin(e.depart) < tm)) bad.push(`${me}: departure ${e.depart} is not before ${e.t}`);
      if (e.step_off && (!e.depart || !e.conflict)) bad.push(`${me}: a step-off stop names its clock (depart) and the conflict that bounds it`);
      if (e.heading_deg != null && (!(e.heading_deg >= 0 && e.heading_deg < 360) || !e.heading_basis || String(e.heading_basis).length < 40)) bad.push(`${me}: heading_deg is a bearing from 0 to under 360 and names its basis (heading_basis, at least a sentence)`);   // DEC-GROUND-EXTEND-1: a fixed heading, so that the unit's slot does not depend on the road it came by (a road conflict would otherwise move the slots of the other units that stand at the same field)
      if (e.echelon_back_m != null) {
        const pe = this.gaz.resolve(e.place), cap = pe ? 0.9 * pe.sigma_m : 0;
        if (!(e.echelon_back_m > 0) || !(e.echelon_back_m <= cap + 1e-9)) bad.push(`${me}: echelon_back_m ${e.echelon_back_m} is not inside 90 percent of the place's uncertainty (${cap.toFixed(1)} m)`);
        if (!(e.echelon_basis || []).length || !(e.echelon_basis || []).every(b => b && b.report && b.phrase && b.says)) bad.push(`${me}: an echelon distance names the report phrases it rests on (report, phrase, says)`);
      }
      if (!Array.isArray(e.basis) || !e.basis.length) bad.push(`${me}: a basis is required`);
      for (const b of e.basis || []) {
        if (!['ledger_claim', 'bachelder', 'conflict', 'report_words', 'convention'].includes(b.kind)) bad.push(`${me}: basis kind ${b.kind}`);
        if (b.kind === 'ledger_claim' && (!b.claim || !b.phrase || b.phrase.trim().split(/\s+/).length > 15 || !b.report || !b.page)) bad.push(`${me}: a ledger basis names the claim, the report, the page and a phrase of at most 15 words`);
        if (b.kind === 'bachelder' && !this.dayClaims[b.claim]) bad.push(`${me}: basis claim ${b.claim} is not in daypositions.json`);
        if (b.kind === 'report_words') wordsBad(me, [b], bad);
      }
      if (!e.note || e.note.length < 40) bad.push(`${me}: a note is required`);
    }
    return bad;
  }
  // ---- validation against the printed cells and the gazetteer. Returns a list of problems (empty when every entry holds).
  validate() {
    const bad = [], cellOf = (e, cell = e.cell) => { const r = this.rows.get(e.row); return r ? String((r.raw || {})[cell] ?? '') : null; };
    const inCell = (e, text) => { const c = cellOf(e); return c != null && norm(c).includes(norm(text)); };
    const phrase = e => { if (!this.rows.has(e.row)) bad.push(`${e.id}: unknown ledger row ${e.row}`); else if (!CELLS.includes(e.cell) || !inCell(e, e.phrase)) bad.push(`${e.id}: phrase is not in the printed ${e.cell} cell of ${e.row}: "${e.phrase}"`); };
    const placeOk = (e, key = 'place') => { const pl = this.gaz.resolve(e[key]); if (!pl) bad.push(`${e.id}: place "${e[key]}" does not resolve in the gazetteer`); else if (pl.stream || (!pl.line && pl.sigma_m > 1500)) bad.push(`${e.id}: place "${e[key]}" is too broad to stand a unit in (${pl.stream ? 'a stream' : 'sigma ' + pl.sigma_m + ' m'})`); else if (e.sigma_m != null && e.sigma_m !== pl.sigma_m) bad.push(`${e.id}: sigma_m ${e.sigma_m} is not the gazetteer's ${pl.sigma_m} for "${e[key]}"`); };
    const times = e => {
      const text = e.phrase || '', dc = cellOf(e, e.date_cell || e.cell) ?? '', dcAll = cellOf(e) ?? '';
      if (e.t_basis === 'convention') {
        if (!(e.period in PERIODS)) bad.push(`${e.id}: unknown period ${e.period}`);
        else {
          const word = e.period === 'night' ? (e.cell === 'night_positions' || /night/i.test(text)) : new RegExp(e.period, 'i').test(text) || (e.period === 'dusk' && /evening/i.test(text));
          if (!word) bad.push(`${e.id}: the period "${e.period}" is not printed`);
          if (e.t && e.t.slice(11, 16) !== PERIODS[e.period]) bad.push(`${e.id}: ${e.t} is not the ${e.period} convention ${PERIODS[e.period]}`);
        }
      }
      for (const k of ['t', 'depart', 't_to']) if (e[k]) {
        const m = isoToMin(e[k]); if (m == null) { bad.push(`${e.id}: bad ${k} ${e[k]}`); continue; }
        const hhmm = e[k].slice(11, 16); if (!(e.t_basis === 'convention' && k === 't') && !clockPrinted(hhmm, e.time_context ? dcAll : text)) bad.push(`${e.id}: ${k} ${hhmm} is not printed in the phrase`);
        const d = +e[k].slice(8, 10), mon = e[k].slice(5, 7); if (!datePrinted(dc, mon, d)) bad.push(`${e.id}: the date ${mon === '06' ? 'Jun' : 'Jul'} ${d} is not printed in the ${e.date_cell || e.cell} cell`);
      }
      if (e.d && !datePrinted(dc, e.d.slice(0, 2), +e.d.slice(3, 5))) bad.push(`${e.id}: the date ${e.d} is not printed in the ${e.date_cell || e.cell} cell`);
    };
    for (const e of this.ap) {
      if (e.kind === 'sibling') { bad.push(...this.validateSibling(e)); continue; }
      if (e.kind === 'reconstructed') continue;                                          // checked with the reconstructions (validateRecon)
      if (e.kind === 'conflict') continue;                                             // checked with its conflict (validateRoadConflicts)
      if (e.claim) { bad.push(...this.validateClaimEntry(e, 'approach')); continue; }
      if (!this.by.has(e.unit)) bad.push(`${e.id}: unknown unit ${e.unit}`);
      phrase(e);
      const g = this.gaz.resolve(e.road); if (!g || !g.line) bad.push(`${e.id}: road "${e.road}" is not a gazetteer line`);
    }
    bad.push(...this.validateRoadConflicts());
    bad.push(...this.validateRecon());
    for (const e of this.po) {
      if (e.recon) { for (const v of e.via || []) if (!this.gaz.resolve(v)) bad.push(e.id + ': via does not resolve'); continue; }
      if (e.claim) { bad.push(...this.validateClaimEntry(e, 'position')); for (const v of e.via || []) if (!this.gaz.resolve(v)) bad.push(e.id + ': via does not resolve'); continue; }
      for (const u of e.units) if (!this.by.has(u)) bad.push(`${e.id}: unknown unit ${u}`);
      phrase(e); placeOk(e); for (const v of e.via || []) if (!this.gaz.resolve(v)) bad.push(`${e.id}: via "${v}" does not resolve`); times(e);
    }
    for (const e of this.dep) {
      if (e.claim) { bad.push(...this.validateClaimEntry(e, 'departure')); continue; }
      for (const u of e.units) if (!this.by.has(u)) bad.push(`${e.id}: unknown unit ${u}`);
      phrase(e); times(e); if (e.cell !== 'left_or_moved') bad.push(`${e.id}: a departure comes from a left_or_moved clause`);
      const g = this.gaz.resolve(e.road); if (!g || !g.line) bad.push(`${e.id}: road "${e.road}" is not a gazetteer line`);
      if (!e.t) bad.push(`${e.id}: a departure needs a printed time`);
    }
    for (const e of this.act) {
      if (e.claim) { bad.push(...this.validateClaimEntry(e, 'activity')); continue; }
      for (const u of e.units) if (!this.by.has(u)) bad.push(`${e.id}: unknown unit ${u}`);
      phrase(e); times(e); if (e.place) placeOk(e);
    }
    for (const b of this.block) { if (!this.by.has(b.unit)) bad.push(`approach_block: unknown unit ${b.unit}`); for (const id of b.claims || []) if (!this.claims[id]) bad.push(`approach_block ${b.unit}: claim ${id} is not in placement-claims.json`); if (!b.reason || b.reason.length < 20) bad.push(`approach_block ${b.unit}: a reason is required`); }
    // documented absences (v8): each names its unit (a leaf of the roster), at least two claims that the loader may use and that are the unit's own (at least one documented), and no entry places the unit
    for (const a of this.absent) {
      const u = this.by.get(a.unit); if (!u || u.children.length) { bad.push(`documented_absent: ${a.unit} is not a leaf unit of the roster`); continue; }
      if (a.tier !== 'documented' || !a.register || !a.decision || !a.summary || a.summary.length < 60) bad.push(`documented_absent ${a.unit}: tier documented, register, decision and a summary are required`);
      if ((a.claims || []).length < 2) bad.push(`documented_absent ${a.unit}: at least two claims are required`);
      for (const id of a.claims || []) { const k = this.claims[id]; if (!k) bad.push(`documented_absent ${a.unit}: claim ${id} is not in placement-claims.json`); else { if (k.verified !== true || !CLAIM_FIDELITY_OK.includes(k.fidelity) || !CLAIM_TIERS_OK.includes(k.tier)) bad.push(`documented_absent ${a.unit}: claim ${id} may not be used`); if (k.unit !== a.unit) bad.push(`documented_absent ${a.unit}: claim ${id} is the claim of ${k.unit}`); if (!k.quote || k.quote.trim().split(/\s+/).length > 14) bad.push(`documented_absent ${a.unit}: claim ${id} has no quote of under 15 words`); } }
      if (!(a.claims || []).some(id => this.claims[id] && this.claims[id].tier === 'documented')) bad.push(`documented_absent ${a.unit}: a documented claim is required`);
      if ([...this.ap, ...this.po, ...this.dep, ...this.act].some(e => (e.units || [e.unit]).includes(a.unit))) bad.push(`documented_absent ${a.unit}: an entry also places the unit`);
    }
    { const ids = new Set(); for (const e of [...this.ap, ...this.po, ...this.dep, ...this.act]) { if (ids.has(e.id)) bad.push(e.id + ': duplicate entry id'); ids.add(e.id); } }
    const seen = new Set(), driven = new Set([...this.ap, ...this.po, ...this.dep, ...this.act].map(e => e.id));
    for (const c of this.cl) {
      if (seen.has(c.id)) bad.push(`${c.id}: duplicate clause id`); seen.add(c.id);
      for (const u of c.units || []) if (!this.by.has(u)) bad.push(`${c.id}: unknown unit ${u}`);
      phrase(c); times(c);
      if (c.status === 'unresolved') { if (!c.reason || c.reason.length < 8) bad.push(`${c.id}: an unresolved clause needs its reason`); if (c.drives && c.drives.length) bad.push(`${c.id}: an unresolved clause drives nothing`); }
      else if (c.status === 'transcribed') {
        if (!KINDS.includes(c.kind)) bad.push(`${c.id}: unknown kind ${c.kind}`);
        if (c.place) placeOk(c); for (const q of c.places || []) { const pl = this.gaz.resolve(q.place); if (!pl) bad.push(`${c.id}: place "${q.place}" does not resolve in the gazetteer`); else if (q.sigma_m !== pl.sigma_m) bad.push(`${c.id}: sigma_m ${q.sigma_m} is not the gazetteer's ${pl.sigma_m} for "${q.place}"`); }
        if (c.road && !(this.gaz.resolve(c.road) || {}).line) bad.push(`${c.id}: road "${c.road}" is not a gazetteer line`);
        if (!c.place && !(c.places || []).length && !c.road && !c.activity && !c.formation) bad.push(`${c.id}: a transcribed clause names a place, a road, an activity or a formation`);
        if (!(c.units || []).length) bad.push(`${c.id}: a transcribed clause names its units`);
        if (c.tier == null || !['inferred', 'plausible-procedural'].includes(c.tier)) bad.push(`${c.id}: tier`);
        if (!Array.isArray(c.sources)) bad.push(`${c.id}: sources`);
        if (!(c.drives && c.drives.length) && !c.not_driving) bad.push(`${c.id}: a transcribed clause that drives nothing says why (not_driving)`);
      } else bad.push(`${c.id}: status ${c.status}`);
      for (const d of c.drives || []) if (!driven.has(d)) bad.push(`${c.id}: drives unknown entry ${d}`);
    }
    return bad;
  }
  chain(id) { const out = []; let u = this.by.get(id); while (u) { out.push(u.id); u = u.parent ? this.by.get(u.parent) : null; } return out; }
  // the nearest approach entry on the unit's own line of command: { e, owner (unit id the entry is attached to), depth (0 = the unit itself), ownerLevel } or null
  approachInfo(id) { const ch = this.chain(id); for (let i = 0; i < ch.length; i++) { const e = this.ap.find(a => a.unit === ch[i]); if (e) return { e, owner: ch[i], depth: i, ownerLevel: this.by.get(ch[i]).level }; if (this.block.some(b => b.unit === ch[i])) return null; } return null; }
  // the block row (if any) that stops a unit from taking the road of a formation above, and the formation whose road it would have taken
  blockOf(id) { const ch = this.chain(id); for (let i = 0; i < ch.length; i++) { if (this.ap.find(a => a.unit === ch[i])) return null; const b = this.block.find(x => x.unit === ch[i]); if (b) { const up = ch.slice(i + 1).find(x => this.ap.find(a => a.unit === x)); return { ...b, inherited_from: up || null, road: up ? this.ap.find(a => a.unit === up).road : null }; } } return null; }
  approachOf(id) { const i = this.approachInfo(id); return i ? i.e : null; }
  // entries of kind `list` (positions, activities, departures) bearing on a unit: its own and its ancestors', time ordered. A unit is not given an entry that falls before its own ledger gate (it was not on the field yet).
  entriesOf(list, id, { gate = true } = {}) {
    const ch = this.chain(id), out = [], g = this.gateOf(id);
    ch.forEach((x, depth) => { for (const e of list) if (e.units.includes(x)) { const tm = isoToMin(e.t); if (gate && tm + 1e-6 < g) continue; out.push({ e, depth, tm }); } });
    out.sort((a, b) => a.tm - b.tm || a.depth - b.depth);
    return out;
  }
  // positions bearing on a unit: entries of itself and its ancestors, in time order; an entry of a nearer unit replaces a farther one that falls within 90 minutes of it
  positionsOf(id) {
    const out = this.entriesOf(this.po, id);
    return out.filter(p => !out.some(q => q.depth < p.depth && Math.abs(q.tm - p.tm) < 90)).map(p => p.e);
  }
  // activities bearing on a unit. A clause that a formation above names for its infantry (a march or the double quick of an attack, no unit named) is not the activity of an artillery unit under it: the gait of an
  // artillery battalion is its path's, and the clause would replace its own printed opening of fire when both fall on the same instant (cs-1c-mclaws-cabell: AC-24 serve_guns 16:00 against AC-15 double_quick 16:30)
  activitiesOf(id) { const arty = (this.by.get(id) || {}).arm === 'artillery'; return this.entriesOf(this.act, id).filter(p => !(arty && p.depth > 0 && (p.e.activity === 'double_quick' || p.e.activity === 'march'))).map(p => p.e); }
  // printed changes of formation bearing on a unit (contract 1.3): transcribed clauses that carry a `formation` (kind formation, or a stop whose phrase also says “deploys”), for the unit or a
  // formation above it, not before the unit's own gate. { id, formation, t (iso), tm (minutes), stop (the PO entry the clause drives, or null: then the change is at the clause time) }
  formationsOf(id) {
    const ch = this.chain(id), g = this.gateOf(id), out = [];
    ch.forEach((x, depth) => { for (const c of this.cl) if (c.status === 'transcribed' && c.formation && (c.units || []).includes(x)) { const tm = isoToMin(c.t); if (tm == null || tm + 1e-6 < g) continue; out.push({ c, depth, tm }); } });
    ch.forEach((x, depth) => { for (const e of this.po) if (e.recon && e.formation && e.units.includes(x)) { const tm = isoToMin(e.t); if (tm == null || tm + 1e-6 < g) continue; out.push({ c: { id: e.id + '-F', formation: e.formation, t: e.t, phrase: (e.basis.find(b => b.phrase && /lines/.test(b.phrase)) || e.basis.find(b => b.phrase) || {}).phrase || '', drives: [e.id], tier: 'plausible-procedural', sources: ['EG-0071'], note: e.note }, depth, tm }); } });      // round 12: a reconstructed stop that deploys the unit
    out.sort((a, b) => a.tm - b.tm || a.depth - b.depth);
    return out.map(o => ({ id: o.c.id, formation: o.c.formation, t: o.c.t, tm: o.tm, phrase: o.c.phrase, stop: (o.c.drives || [])[0] || null, tier: o.c.tier, sources: o.c.sources || [], note: o.c.note || '' }));
  }
  departuresOf(id) { return this.entriesOf(this.dep, id).map(p => p.e); }

  // ---- road entry of an approach: the first place the named road comes into the loaded ground. -> { line (oriented outside->inside), crossing: {point, s}, sigma, road } or { error }
  entryOf(ap) {
    if (!this._entry) this._entry = new Map(); if (this._entry.has(ap.id)) return this._entry.get(ap.id);
    const road = this.gaz.resolve(ap.road); let line = road.line, res;
    let cs = boxCrossings(line, this.box);
    if (!cs.some(c => c.inward)) { const rev = line.slice().reverse(); const c2 = boxCrossings(rev, this.box); if (c2.some(c => c.inward)) { line = rev; cs = c2; } }
    const first = cs.find(c => c.inward);
    res = first ? { road, line, crossing: first, sigma: road.sigma_m, outsideLength: first.s } : { error: `the road "${ap.road}" does not cross into the loaded ground`, road };
    this._entry.set(ap.id, res); return res;
  }
  // the way out along a named road from a point: [{lng,lat}...] from `from` to the point where the road leaves the loaded ground (plus `beyondM` farther along), or null
  exitRoute(roadName, from, beyondM = 0) {
    const road = this.gaz.resolve(roadName); if (!road || !road.line) return null; const line = road.line, L = lineLength(line), j = nearestOnLine(line, from);
    let best = null;
    for (const [ln, flip] of [[line, false], [line.slice().reverse(), true]]) for (const c of boxCrossings(ln, this.box)) if (!c.inward) {
      const s = flip ? L - c.s : c.s, d = flip ? j.s - s : s - j.s;                    // path length along the road from the join point to this crossing, in the direction of travel
      if (d >= -1 && (!best || d < best.d)) best = { d, s, flip, c };
    }
    if (!best) return null;
    const s1 = best.flip ? Math.max(0, best.s - beyondM) : Math.min(L, best.s + beyondM), seg = sliceLine(line, j.s, s1);
    return { route: [{ ...from }, ...(seg.length ? seg : [j.point])], road, join: j.point, d: best.d };
  }
}

// -------------------------------------------------------------------------------------------------------------------------------------------------
// planTracks: geometry for every drawable leaf.
//   leaves: [{ id, index, depth(m), kind }] in roster order.  -> Map(unitId -> plan)
//   dayPos (optional, daypos.mjs DayPositions): the day-level positions of the troop maps (contract 1.5). A plan then also carries `days` (one entry per day the unit has a usable single-label position, plus the
//   hour-sheet stop where it may be used) and the ledger stops that AGREE with a day position (the ledger place and the position overlap within their stated sigmas) take the slot inside the position.
//   The times of a day entry belong to real.mjs; here only geometry and the rules that do not depend on a scenario. startOf(id): the default-scenario start of the unit (for the status only).
export function planTracks({ leaves, placement, gaz, box, unitById, dayPos = null, startOf = null, marchMps = 1.25, headingPlans = null }) {
  const plans = new Map(), groups = new Map();                                    // approach id -> leaves in column order
  // DEC-RECON-Q06-1: the facing of a group at its place (and so the lay-out of its pack and the separation of the groups that cross) is read from the road of the STARTING reading of a road conflict, not from the reading a scenario chooses:
  // `headingPlans` are the plans of the starting views. The road a unit came by is a choice of the scenario; where the group stands and how it faces is not (plausible-procedural, EG-RECON-Q06-1).
  const headPlan = (ls, own) => { if (!headingPlans) return own; const h = ls.map(l => headingPlans.get(l.id)).find(p => p && p.line); return h || own; };
  // round 12 (DEC-CIN12-10): a regiment with a printed or reconstructed change to a line is packed at the width of its line, not of its column: laid out side by side at column width, its deployed lines crossed (cinema9-placement counted 67 crossing pairs once the plate followed the deployment, 57 of them with such a regiment)
  for (const L of leaves) L.deployKind = placement.formationsOf(L.id).some(f => f.formation === 'line') ? 'line' : null;
  for (const L of leaves) {
    const info = placement.approachInfo(L.id);
    if (!info) { const b = placement.blockOf(L.id); plans.set(L.id, { unit: L.id, status: 'unresolved', reason: b ? `a road of approach is printed for ${b.inherited_from || 'a formation above'}${b.road ? ' (' + b.road + ')' : ''}, but reports of this unit print another (${(b.values || []).join('; ')}) and disagree: none is chosen (${(b.claims || []).join(', ')})` : 'no road or direction of approach is printed in the ledger for this unit or any unit above it', stops: [], ...(b ? { blocked: true } : {}) }); continue; }
    const ap = info.e, en = placement.entryOf(ap);
    if (en.error) { plans.set(L.id, { unit: L.id, status: 'unresolved', reason: en.error + `; ${ap.id} prints it for ${info.owner}`, approach: ap.id, stops: [] }); continue; }
    if (!groups.has(ap.id)) groups.set(ap.id, []); groups.get(ap.id).push(L);
  }
  // columns of different approaches on the SAME road queue one behind the other, earliest gate first (a unit that only waits at the edge never moves, so a later column must not stand on it)
  const roadId = apId => gaz.resolve(placement.ap.find(a => a.id === apId).road).id, groupGate = group => Math.min(...group.map(L => { const g = placement.gateOf(L.id); return Number.isFinite(g) ? g : Infinity; }));
  // round 16 (DEC-CIN16-ENGINE-1): the columns of a road conflict queue behind every other column of their road (and behind each other in the order of the conflict ids), whichever reading is chosen, so that choosing a
  // reading moves no unit of any other column: a unit changes with a conflict only if it is one of the conflict's units (or queued after them: unitDeps lists those)
  const isRc = apId => { const a = placement.ap.find(x => x.id === apId); return a && a.kind === 'conflict' ? a.conflict : ''; };
  const ordered = [...groups].sort(([a, ga], [b, gb]) => roadId(a).localeCompare(roadId(b)) || (isRc(a) ? 1 : 0) - (isRc(b) ? 1 : 0) || isRc(a).localeCompare(isRc(b)) || groupGate(ga) - groupGate(gb) || a.localeCompare(b)), roadOff = new Map();
  for (const [apId, group] of ordered) {
    const ap = placement.ap.find(a => a.id === apId), en = placement.entryOf(ap), rid = roadId(apId); let off = roadOff.get(rid) || 0, k = 0;
    for (const L of group) {                                                      // column order = roster order (the ledger's order); the head waits PLAN.outsideM outside the edge
      const mid = off + L.depth / 2, s0 = en.crossing.s - PLAN.outsideM - mid; off += L.depth + DIM.columnGapM;
      const clamped = s0 < 0, start = pointAt(en.line, Math.max(0, s0)), info = placement.approachInfo(L.id);
      plans.set(L.id, { unit: L.id, status: 'edge_only', reason: 'a road of approach is printed; no place after arrival is printed for this unit', approach: apId, road: ap.road, line: en.line, crossingS: en.crossing.s, sAtStart: Math.max(0, s0), start, startSigma: PLAN.entrySigmaM, queueOffsetM: Math.round(mid), clamped, stops: [], depth: L.depth,
        approachOwner: info.owner, approachDepth: info.depth, approachOwnerLevel: info.ownerLevel, columnIndex: ++k, columnSize: group.length, ...(ap.kind === 'conflict' ? { roadConflict: ap.conflict, reading: ap.reading } : {}) });
    }
    roadOff.set(rid, off + PLAN.rowGapM);
  }
  // stops, in the order of the entries; slots are packed per entry among the leaves that carry it
  const carried = new Map();                                                     // po id -> leaves, roster order
  const stopsOf = new Map();                                                     // unit -> [po]
  for (const L of leaves) {
    const plan = plans.get(L.id); if (!plan || plan.status === 'unresolved') continue;
    const list = placement.positionsOf(L.id); stopsOf.set(L.id, list);
  }
  // requires_positioned entries apply only to units that have an earlier entry that does not require it; an entry at the place the unit already stands is dropped (it has not moved)
  for (const L of leaves) {
    const plan = plans.get(L.id); if (!plan || plan.status === 'unresolved') continue;
    const keep = []; plan.skipped = []; let positioned = false, lastPlace = null;
    for (const e of stopsOf.get(L.id)) {
      if (e.requires_positioned && !positioned) { plan.skipped.push({ entry: e.id, reason: 'requires an earlier placed position' }); continue; }
      const pid = gaz.resolve(e.place).id; if (pid === lastPlace) { plan.skipped.push({ entry: e.id, reason: 'already at this place' }); continue; }
      keep.push(e); positioned = true; lastPlace = pid;
    }
    stopsOf.set(L.id, keep);
  }
  // ---- day positions (contract 1.5). Leaves that share one troop-map claim form a group; the group is laid out inside the claim's position (plausible-procedural slots, as for a place).
  // A ledger stop of the same date that AGREES with the position (the ledger place and the position overlap within their stated sigmas: distance <= sigma of the place + sigma of the claim)
  // takes its slot inside the position (the ledger keeps the time, the troop map gives the finer place); the other leaves of the place keep the slots they had (a vacated row stays empty); a stop that does not agree is kept as it is and both are listed (distance on the card).
  // Contract 1.7 (DEC-018): a claim has one or more STATE ITEMS (its line state read by eye; a single label with no readable state has one item with state null; a mixed label standing alone has one item 'mixed';
  // a state-ordered sequence of several labels has one item per claim and state, in the order first, intermediate(s), evening). Each item becomes a day entry of the plan with the rule for its window; the times are made per scenario by real.mjs.
  const dgroups = new Map(), retarget = new Map();                               // claim id -> group; `${po}|${leaf}` -> { group, distance_m, sigma_sum }
  for (const L of leaves) { const plan = plans.get(L.id); if (plan && plan.status !== 'unresolved') { plan.days = []; plan.day_notes = []; } }
  if (dayPos) {
    for (const L of leaves) {
      const plan = plans.get(L.id); if (!plan || plan.status === 'unresolved') continue;
      const r = dayPos.forUnit(L.id);
      const add = (res, kind, items) => { for (const it of items) { const c = it.claim; if (!dgroups.has(c.id)) dgroups.set(c.id, { id: 'DAY-' + c.id, claim: c, kind, sheet: res.sheet, owner: res.owner, via: res.via, status: res.status, order_why: res.order_why, leaves: [], items: [], compare: new Map() }); const g = dgroups.get(c.id); if (!g.leaves.includes(L)) g.leaves.push(L); if (!g.items.some(x => x.eid === it.eid)) g.items.push({ eid: it.eid, state: it.state, states: it.states, clock: it.clock, index: it.index, of: it.of, prev: it.prev, next: it.next }); } };
      for (const res of r.days) if (res.status === 'single' || res.status === 'sequence') add(res, 'day', itemsOf(res));
      if (r.hour.eligible) {
        const w1 = dayWindow(dayPos.sheets[HOUR_SHEET].date), timed = (stopsOf.get(L.id) || []).filter(e => { const tm = isoToMin(e.t); return tm >= w1.from && tm < w1.to; });
        if (!timed.length) add(r.hour, 'hour', [{ claim: r.hour.used, eid: 'DAY-' + r.hour.used.id, state: null, states: [], clock: null, index: 0, of: 1, prev: null, next: null }]); else plan.day_notes.push({ kind: 'hour', claim: r.hour.used.id, why: `the unit has a timed stop of the ledgers dated 1 Jul (${timed.map(e => e.id).join(', ')}): the hour sheet is used only where nothing else places the unit` });
      }
    }
    const firstIndex = g => Math.min(...g.items.map(x => x.index));
    const ordered = [...dgroups.values()].sort((a, b) => dayWindow(a.claim.date).from - dayWindow(b.claim.date).from || (a.kind === b.kind ? 0 : a.kind === 'day' ? -1 : 1) || firstIndex(a) - firstIndex(b) || a.claim.id.localeCompare(b.claim.id)), lastDaySlot = new Map();
    for (const g of ordered) {
      const c = g.claim, ctr = { lng: c.lng, lat: c.lat }, ls = g.leaves, depthMax = Math.max(...ls.map(l => l.depth));
      Object.assign(g, { center: ctr, sigma: c.sigma_m, window: dayWindow(c.date), feasible: false, why_not: null, heading: 0, pack: null });
      if (!DayPositions.fits(c, box, 60 + depthMax / 2)) { g.why_not = 'the position lies outside the loaded ground, or too close to its edge for the column'; continue; }
      const p0 = headPlan(ls, plans.get(ls[0].id)), from = lastDaySlot.get(ls[0].id) || pointAt(p0.line, Math.min(lineLength(p0.line), nearestOnLine(p0.line, ctr).s));
      g.heading = distM(from, ctr) > 30 ? bearingDegLL(from, ctr) : tangentDeg(p0.line, ctr); g.pack = packGroup({ target: ctr, sigma: c.sigma_m, hd: g.heading, ls });
      if (ls.some(l => !insideBox(g.pack.get(l.id).slot, box, l.depth / 2 + 10))) { g.why_not = 'part of the laid-out column would stand outside the loaded ground'; g.pack = null; continue; }
      g.feasible = true; for (const l of ls) lastDaySlot.set(l.id, g.pack.get(l.id).slot);
      if (g.kind !== 'day') continue;
      for (const l of ls) {
        const cmp = [];
        for (const e of stopsOf.get(l.id)) {
          const tm = isoToMin(e.t); if (!(tm >= g.window.from && tm < g.window.to)) continue;
          const pr = gaz.resolve(e.place), tgt = pr.line ? nearestOnLine(pr.line, ctr).point : pr.center, d = distM(tgt, ctr), sum = pr.sigma_m + c.sigma_m;
          cmp.push({ stop: e.id, place: e.place, t: e.t, distance_m: Math.round(d), sigma_place: pr.sigma_m, sigma_day: c.sigma_m, agree: d <= sum });
          if (d <= sum) { const k = `${e.id}|${l.id}`, cur = retarget.get(k); if (!cur || d < cur.distance_m) retarget.set(k, { group: g, distance_m: Math.round(d), sigma_sum: Math.round(sum) }); }   // several positions of one unit-day: the nearest one takes the ledger stop
        }
        g.compare.set(l.id, cmp);
      }
    }
  }
  for (const L of leaves) { const plan = plans.get(L.id); if (!plan || plan.status === 'unresolved') continue; for (const e of stopsOf.get(L.id)) { if (!carried.has(e.id)) carried.set(e.id, []); carried.get(e.id).push(L); } }
  const slotOf = new Map();                                                      // `${po}|${unit}` -> { slot, headingDeg, center, sigma }
  const ledgerGroups = [];                                                       // round 9 (DEC-CIN9-1): the packs of the ledger places, to be cleared of the lines of other places and positions that stand at the same time
  for (const [poId, ls] of carried) {
    const e = placement.po.find(p => p.id === poId), place = gaz.resolve(e.place);
    // heading: the way the group approaches the place (from the end of its road / from where it stood), else the bearing from the road's crossing
    const L0 = ls[0], p0 = headPlan(ls, plans.get(L0.id)); let from = p0.start;
    const prev = stopsOf.get(L0.id).findIndex(x => x.id === poId);
    if (prev > 0) from = slotOf.get(`${stopsOf.get(L0.id)[prev - 1].id}|${L0.id}`)?.slot || from; else if (p0.line) from = pointAt(p0.line, Math.min(lineLength(p0.line), nearestOnLine(p0.line, place.center).s));
    let target = place.center;
    if (place.line) { target = nearestOnLine(place.line, from).point; }
    const prevHd = prev > 0 ? slotOf.get(`${stopsOf.get(L0.id)[prev - 1].id}|${L0.id}`)?.headingDeg : 0, hd0 = distM(from, target) > 30 ? bearingDegLL(from, target) : (prevHd || tangentDeg(p0.line, target)), fto = e.face_to ? gaz.resolve(e.face_to) : null, hd = fto ? bearingDegLL(place.center, fto.center) : (e.recon && Number.isFinite(e.heading_deg) ? e.heading_deg : hd0), pack = packGroup({ target: echelonTarget(e, target, hd), sigma: place.sigma_m, hd, ls, abreast: !!e.abreast });      // round 12: a reconstructed first line faces the line it will advance to, its regiments abreast
    for (const l of ls) { const v = pack.get(l.id); slotOf.set(`${poId}|${l.id}`, { slot: v.slot, headingDeg: hd, center: place.center, sigma: place.sigma_m, row: v.row, col: v.col }); }
    // the window in which the group can stand here: from the ledger time to the next printed stop of any of its units (open at the end)
    let w0 = Infinity, w1 = -Infinity;
    for (const l of ls) { const lst = stopsOf.get(l.id), k = lst.findIndex(x => x.id === poId), t0 = isoToMin(e.t), t1 = k + 1 < lst.length ? isoToMin(lst[k + 1].t) : Infinity; w0 = Math.min(w0, t0); w1 = Math.max(w1, t1); }
    const own = ls.filter(l => !retarget.has(`${poId}|${l.id}`));             // a unit whose stop lies inside a troop-map position stands in that position's pack (a day group), not here
    if (own.length && Number.isFinite(w0)) ledgerGroups.push({ poId, place, hd, ls: own, all: ls, pack, sigma: place.sigma_m, from: w0, to: w1 });
  }
  // Round 8 (DEC-CIN8-8), generalised in round 9 (DEC-CIN9-1): the lines of different positions that stand at the same time and cross are moved apart inside each position's own uncertainty (separate.mjs). One pass over every group that stands somewhere:
  // the day positions of the troop maps first (in the order of the claim's date and id, so the result does not depend on the state items a build reads), then the positions of the hour sheet, then the ledger places (in the order of their printed time).
  // The earlier group stands, the later one moves, as a whole, by the smallest translation that clears the lines, by at most 90 percent of its own sigma_m, never off the loaded ground; left where it is and marked `unresolved` if nothing clears them.
  // Two groups can touch when their windows overlap: a position stands from the start of its day until its units go to their next place (a unit with no later place stands to the end of the record), a ledger place from its printed time to the next printed stop.
  if (dayPos || ledgerGroups.length) {
    const dayFeas = [...dgroups.values()].filter(g => g.feasible && g.pack), cmpId = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
    const first = dayFeas.length ? dayFeas[0].center : ledgerGroups.length ? ledgerGroups[0].place.center : { lng: 0, lat: 0 }, ref = toXY(first);
    const meters = p => { const q = toXY(p); return [q[0] - ref[0], q[1] - ref[1]]; }, stripsOf = (ls, pack, hd) => ls.map(l => { const v = pack.get(l.id), a = hd * Math.PI / 180, c = meters(v.slot); return { cx: c[0], cy: c[1], ux: Math.cos(a), uy: -Math.sin(a), half: Math.max(widthOf(l.kind, l.count), l.deployKind ? widthOf(l.deployKind, l.count) : 0) / 2, thick: l.depth / 2 + 1.5 }; });
    // when the units of a position stop standing in it: the end of the day of the next entry of the unit (a later position, a later printed place); open if there is none
    const entriesOf = id => [...dayFeas.filter(g => g.leaves.some(l => l.id === id)).map(g => ({ from: g.kind === 'day' ? g.window.from : isoToMin(g.claim.t_start_iso), to: g.kind === 'day' ? g.window.to : isoToMin(g.claim.t_end_iso), key: g.id })), ...(stopsOf.get(id) || []).filter(e => !retarget.has(`${e.id}|${id}`)).map(e => ({ from: isoToMin(e.t), to: isoToMin(e.t), key: e.id }))];   // a ledger stop that lies inside a position is that position's own
    const endOf = (id, from, ownKey) => { let best = null; for (const x of entriesOf(id)) if (x.key !== ownKey && x.from > from + 1e-9 && (!best || x.from < best.from)) best = x; return best ? Math.max(best.from, best.to) : Infinity; };
    const dayOrdered = dayFeas.filter(g => g.kind === 'day').sort((a, b) => cmpId(a.claim.date, b.claim.date) || cmpId(a.claim.id, b.claim.id)), hourOrdered = dayFeas.filter(g => g.kind !== 'day').sort((a, b) => cmpId(a.claim.id, b.claim.id));
    ledgerGroups.sort((a, b) => a.from - b.from || cmpId(a.poId, b.poId));
    const insideOf = (ls, pack) => groupAllow(ls, pack, box);
    const list = [
      ...[...dayOrdered, ...hourOrdered].map(g => { const w = g.kind === 'day' ? g.window : { from: isoToMin(g.claim.t_start_iso), to: isoToMin(g.claim.t_end_iso) }; return { id: g.id, sigma: g.sigma, from: w.from, to: Math.max(w.to, ...g.leaves.map(l => endOf(l.id, w.from, g.id))), allow: insideOf(g.leaves, g.pack), strips: stripsOf(g.leaves, g.pack, g.heading), ref: g }; }),
      ...ledgerGroups.map(g => ({ id: g.poId, sigma: g.sigma, from: g.from, to: Math.max(g.from, ...g.ls.map(l => endOf(l.id, g.from, g.poId))), allow: insideOf(g.ls, g.pack), strips: stripsOf(g.ls, g.pack, g.hd), ref: g }))];
    const res = separateGroups(list);
    for (const it of list) {
      const g = it.ref, r = res.get(it.id), isLedger = g.poId != null, leaves = isLedger ? g.ls : g.leaves, sep = { dx: 0, dy: 0, moved: false, unresolved: r.unresolved };
      let mv = null; if (r.moved) { mv = shiftedPack(g.pack, leaves.map(l => l.id), r.dx, r.dy, (slot, dx, dy) => offsetLL(slot, dx, dy), () => true); Object.assign(sep, { dx: Math.round(r.dx * 10) / 10, dy: Math.round(r.dy * 10) / 10, moved: true }); }
      if (isLedger) { for (const l of g.ls) { const k = `${g.poId}|${l.id}`, cur = slotOf.get(k); slotOf.set(k, { ...cur, ...(mv ? { slot: mv.get(l.id).slot } : {}), separation: sep.moved || sep.unresolved ? sep : null }); } continue; }
      g.separation = sep; if (mv) g.pack = new Map([...g.pack, ...mv]);
      if (sep.moved) for (const l of g.leaves) plans.get(l.id).day_notes.push({ kind: 'separation', claim: g.claim.id, dx_m: sep.dx, dy_m: sep.dy, why: `the lines of this position crossed those of another position that stands at the same time: the whole group is moved ${Math.round(Math.hypot(r.dx, r.dy))} m (at most 90 percent of its stated uncertainty of ${Math.round(g.sigma)} m)${r.unresolved ? '; the lines still touch' : ''} (plausible-procedural)` });
    }
  }
  const dayPlace = g => ({ id: g.id, name: g.claim.printed, center: g.center, sigma_m: g.sigma, line: null, day: true });
  for (const L of leaves) {
    const plan = plans.get(L.id); if (!plan || plan.status === 'unresolved') continue;
    const list = stopsOf.get(L.id); if (list.length) { plan.status = 'moving'; plan.reason = ''; } plan.stops = [];
    let last = null;                                                             // end of the previous leg {lng,lat}
    list.forEach((e, k) => {
      const rt = retarget.get(`${e.id}|${L.id}`), sl = rt ? (() => { const v = rt.group.pack.get(L.id); return { slot: v.slot, headingDeg: rt.group.heading, row: v.row, col: v.col }; })() : slotOf.get(`${e.id}|${L.id}`), place = rt ? dayPlace(rt.group) : gaz.resolve(e.place);
      const route = legRoute(plan, k === 0 ? null : last, { slot: sl.slot, place, via: e.via }, gaz); last = sl.slot;
      plan.stops.push({ po: e.id, separation: rt ? null : (sl.separation || null), place: e.place, placeObj: place, via: e.via || [], placeSigma: place.sigma_m, mode: e.mode, t_doc: isoToMin(e.t), depart_doc: e.depart ? isoToMin(e.depart) : null, conflict: e.conflict || null, ...(e.step_off ? { step_off: true } : {}), ...(e.recon ? { recon: true } : {}), route, slot: sl.slot, headingDeg: sl.headingDeg, row: sl.row, col: sl.col,
        ...(rt ? { refined_by: rt.group.claim.id, refined: { distance_m: rt.distance_m, sigma_sum_m: rt.sigma_sum } } : {}) });
    });
    // the day entries of this unit (geometry only; the times are made per scenario by real.mjs): one per claim and state item (contract 1.7)
    for (const g of dgroups.values()) {
      if (!g.leaves.some(l => l.id === L.id)) continue;
      const c = g.claim, v = g.pack ? g.pack.get(L.id) : null, hour = g.kind === 'hour', EV = hour ? null : eveningOf(c.date);
      for (const it of [...g.items].sort((a, b) => a.index - b.index)) {
        const st = it.state, clock = it.clock, sameRun = !hour && c.t_iso && c.clock_attachment === 'same_run' ? isoToMin(c.t_iso) : null;
        // the rule of the window for this state (DEC-018): how the modelled arrival is aimed ('asap' = as soon as the record allows; 'clock' = at the usable printed clock; 'midpoint' = the middle of the open window; 'evening' = the evening convention,
        // provided the unit has a known daytime place to stand at before) and by when the state says the unit should be there (`arr_by`, soft: a late arrival is a reported offset, never a moved gate)
        const rule = hour || st == null || st === 'all_day' || st === 'mixed' ? 'asap' : clock != null ? 'clock' : st === 'intermediate' ? 'midpoint' : st === 'evening' ? 'evening' : 'asap';
        const arr_by = hour ? null : clock ?? sameRun ?? (st === 'first' || st === 'intermediate' || st === 'evening' ? EV : null);
        const d = {
          id: it.eid, kind: g.kind, claim: c.id, sheet: g.sheet, date: c.date, owner: g.owner, via: g.via, feasible: g.feasible, why_not: g.why_not, place: dayPlace(g), placeSigma: g.sigma, tier: c.tier, group_size: g.leaves.length,
          slot: v ? v.slot : null, headingDeg: g.heading, row: v ? v.row : null, col: v ? v.col : null, window: g.window, separation: g.separation || null,
          dep_not_before: hour ? -Infinity : g.window.from, arr_not_before: hour ? isoToMin(c.t_start_iso) : -Infinity, arr_not_after: hour ? isoToMin(c.t_end_iso) : g.window.to,
          required_by: sameRun,
          // contract 1.7: the line state and its window rule
          state: st, states: it.states, state_basis: c.line_state_basis ?? null, state_crop: c.line_state_crop ?? null, state_read: c.line_state_read ?? null, clock_text: c.printed_clock_near_line ?? null, line_clock: c.line_clock ?? null,
          state_clock: clock, arr_rule: rule, arr_target: rule === 'clock' ? clock : rule === 'evening' ? EV : null, arr_by, evening: EV,
          seq: { status: g.status, index: it.index, of: it.of, prev: it.prev, next: it.next, why: g.order_why },
          state_tier: st == null ? null : 'documented', state_time_tier: st == null ? null : clock != null ? 'documented' : 'modelled',
          compare: g.compare.get(L.id) || [], refined_stops: [...retarget].filter(([k, r]) => r.group === g && k.endsWith('|' + L.id)).map(([k]) => k.split('|')[0]) };
        if (d.feasible && startOf) {                                             // status only: can the unit, from its default start, reach the position before the window closes at the march rate
          const len = polylineLength(legRoute(plan, null, { slot: d.slot, place: d.place }, gaz)), s = startOf(L.id);
          d.reachable_default = s == null ? null : s + len / marchMps / 60 <= d.arr_not_after; d.length_m = Math.round(len);
        } else d.reachable_default = null;
        plan.days.push(d);
      }
    }
    plan.days.sort((a, b) => a.window.from - b.window.from || (a.kind === 'hour') - (b.kind === 'hour') || ((a.seq ? a.seq.index : 0) - (b.seq ? b.seq.index : 0)) || a.id.localeCompare(b.id));   // the order of the day: first, intermediate, evening
    if (plan.status === 'edge_only' && plan.days.some(d => d.feasible && d.reachable_default !== false)) { plan.status = 'moving'; plan.reason = ''; }
  }
  // round 16: a unit whose road is carried as a conflict of sources and whose record gives it no place on the loaded ground is NOT drawn: a column standing at the edge of the ground on a road the sources dispute would be a
  // place that no source gives it ("what has no place cannot be drawn on the map without inventing one"); it stays an open gap, with the road conflict named
  for (const L of leaves) {
    const plan = plans.get(L.id), info = plan && plan.status === 'edge_only' ? placement.approachInfo(L.id) : null; if (!info || info.e.kind !== 'conflict') continue;
    if ((placement.rcBy.get(info.e.conflict) || {}).edge_only_ok === true) continue;               // round 17 (DEC-RECON-ARRIVALS-2): a RECONSTRUCTED conflict (readings that rest on the words of reports) states that its units are shown at the edge of the ground on the chosen reading's road: the place is a marked gap, not a coordinate
    plans.set(L.id, { unit: L.id, status: 'unresolved', reason: `a road of approach is carried as a conflict of sources (${info.e.conflict}), but the record gives this unit no place on the loaded ground that it can reach: nothing is drawn where no place exists`, approach: info.e.id, stops: [], road_conflict: info.e.conflict, no_place: true });
  }
  // departures: from where the unit last stood, along the named road to the place where it leaves the loaded ground. A unit with no stop and no entry into the ground just ends (it never was on the ground).
  for (const L of leaves) {
    const plan = plans.get(L.id); if (!plan || plan.status === 'unresolved') continue;
    const ds = placement.departuresOf(L.id); plan.departures = [];
    for (const d of ds) {
      const from = plan.stops.length ? plan.stops[plan.stops.length - 1].slot : null;
      if (!from) { plan.departures.push({ id: d.id, t_doc: isoToMin(d.t), road: d.road, route: null, note: 'the unit is not on the loaded ground; it just ends' }); continue; }
      const x = placement.exitRoute(d.road, from, PLAN.outsideM + L.depth);
      if (!x) { plan.departures.push({ id: d.id, t_doc: isoToMin(d.t), road: d.road, route: null, error: `the road "${d.road}" does not leave the loaded ground from where the unit stood` }); continue; }
      plan.departures.push({ id: d.id, t_doc: isoToMin(d.t), road: d.road, route: simplify(x.route, PLAN.simplifyM), join: x.join, distance_m: Math.round(x.d) });
    }
  }
  return plans;
}
// Slots of a group of leaves inside one place or position: rows across the place (2 sigma wide, or the width of the first column if that is more), roster order, each row centred; facing `hd`.
// -> Map(leafId -> { slot, row, col })   (the packing of a ledger place and of a troop-map position is the same plausible-procedural rule)
// Round 13 (DEC-CIN13-1): a reconstructed stop of a line that stood BEHIND another (Peyton, OR27-2-R441 p. 386: Kemper "some 50 or 60 yards behind and to the right" of Garnett, Armistead "in rear"; the plan's row T3-101: Armistead
// "second line a few yd behind") is laid out that far behind the label's own place, along the group's own heading; never farther than 90 percent of the place's own uncertainty (the same bound the separation rule keeps), so the line is still inside the
// circle in which the record puts the place. Plausible-procedural; the distance is the reconstruction's, bounded by the reports; validateRecon checks the bound.
export function echelonTarget(e, target, hd) {
  const d = e && e.echelon_back_m; if (!(d > 0)) return target; const a = hd * Math.PI / 180;
  return offsetLL(target, -Math.sin(a) * d, -Math.cos(a) * d);
}
export function packGroup({ target, sigma, hd, ls, abreast = false }) {
  const a = hd * Math.PI / 180, fwd = [Math.sin(a), Math.cos(a)], right = [Math.cos(a), -Math.sin(a)], n = ls.length;
  const width = ls.map(l => Math.max(widthOf(l.kind, l.count), l.deployKind ? widthOf(l.deployKind, l.count) : 0) + DIM.laneM), depthMax = Math.max(...ls.map(l => l.depth));
  const span = Math.max(2 * sigma, width[0]), perRow = abreast ? n : Math.max(1, Math.min(n, Math.floor(span / Math.max(...width)))), rows = Math.ceil(n / perRow), rowPitch = depthMax + PLAN.rowGapM, out = new Map();
  ls.forEach((l, i) => {
    const r = Math.floor(i / perRow), c = i % perRow, inRow = Math.min(perRow, n - r * perRow), lat = (c - (inRow - 1) / 2) * Math.max(...width), back = (r - (rows - 1) / 2) * rowPitch;
    out.set(l.id, { slot: offsetLL(target, right[0] * lat - fwd[0] * back, right[1] * lat - fwd[1] * back), row: r, col: c });
  });
  return out;
}
// The way from where a unit stands to a slot: from the column at the edge (prev null) along the approach road to the nearest point of the place, then to the slot; later legs go straight from the
// previous slot, through the named `via` places. stop = { slot, place (gazetteer entry or { center, line: null }), via }.   -> route [{lng,lat}...]
export function legRoute(plan, prev, stop, gaz) {
  const pts = [];
  if (!prev) {
    pts.push({ ...plan.start });
    const cs = plan.crossingS, tgt = stop.place.line ? stop.slot : stop.place.center, sNear = nearestOnLine(plan.line, tgt).s;   // along the road from the start to the edge, into the ground, then toward the place
    const end = Math.max(cs, sNear), seg = sliceLine(plan.line, plan.sAtStart, end); if (seg.length) pts.push(...seg.slice(1));
    pts.push({ ...stop.slot });
  } else {
    pts.push({ ...prev });
    for (const v of stop.via || []) { const vp = gaz.resolve(v); pts.push({ ...(vp.line ? nearestOnLine(vp.line, prev).point : vp.center), via: v }); }
    pts.push({ ...stop.slot });
  }
  return simplify(pts, PLAN.simplifyM);
}
export { pointAt };
