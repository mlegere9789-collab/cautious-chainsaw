// THE FIRE WINDOWS OF THE RECORD, AS A SCENARIO SEES THEM (app/data/gun-fire-record.json; DEC-DELEG-K K8 and K9).
// A pure function of (record, the scenario's choices, the helpers of the layer): no clock but the record's, no state.
//
//  * A window without a `conflict` is one source's reading and is played as it is.
//  * Windows that share a `conflict` and a unit set are the ALTERNATIVES of a source conflict (two reports print different clocks for the fire of the same battery). The scenario's choice names one by its key.
//    An unset choice (or `recommended`, or a key the group does not have) is NOT a pick among the reports: it takes the rule the conflict carries, `range_end`, the rule of the delegated resolution of C-028 (2026-11-16),
//    "not earlier than any source": the alternative with the LATEST start, and of those the EARLIEST end. No battery is shown firing before any report has it begin, or after any report has it stop. Every other
//    alternative stays one choice away (the scenario panel lists them, data.mjs loadConflicts).
//  * "daylight" (from_rule civil_dawn) has no printed clock: it is the CIVIL DAWN of the window's day from the ephemeris of the app (helpers.civilDawn, the same helper the arrival ledger reads for "dawn"), the end that
//    start plus duration_min (or a printed end clock `to_min`, the infantry record); tier inferred. With no civil dawn in the helpers the alternative cannot be placed: it is left out of the rule and a note says so; no clock is invented.
//  * A window with `partial` (the report fires a part of the battery) is returned flagged; the layer records it and does not play it, UNLESS it also carries `play_pieces` (DEC-CIN16-VISUAL-14): then the pieces the report names are played
//    (piecesOf: by the type it prints, or a marked stand-in where it prints a number and not which pieces) and the others stand.
export const RULE_RANGE_END = 'range_end';
const ORDER = ['documented', 'inferred', 'plausible-procedural'];
export const weakestTier = (...t) => t.reduce((a, b) => (ORDER.indexOf(b) > ORDER.indexOf(a) ? b : a));
const dayBase = day => (30 + day - 1) * 1440;                      // minutes from 1863-06-01 00:00 to 00:00 of 1863-07-<day>
const dayIso = day => '1863-07-' + String(day).padStart(2, '0');

// the window with its clocks as numbers, or null (and a note) where a convention cannot be placed
function place(w, helpers, notes) {
  if (w.from_rule !== 'civil_dawn') return { ...w };
  const d = helpers && typeof helpers.civilDawn === 'function' ? helpers.civilDawn(dayBase(w.day)) : null;
  if (d == null || !Number.isFinite(d)) { notes.push({ id: w.id, units: w.units, why: `the start is "daylight" = the civil dawn of ${dayIso(w.day)}, and the layer has no civil dawn to read: the window is not placed (no clock is invented)` }); return null; }
  return { ...w, from_min: d, to_min: w.to_min != null ? w.to_min : d + w.duration_min, from_basis: `civil dawn of ${dayIso(w.day)} from the ephemeris` };       // the end is a printed clock (infantry record) or the start plus the printed duration
}

export function resolveFireWindows(record, choices = {}, helpers = {}) {
  const notes = [], out = [], groups = new Map(), rules = new Map(((record && record.conflicts) || []).map(c => [c.id, c.rule]));
  for (const w of (record && record.windows) || []) {
    if (!w.conflict) { const p = place(w, helpers, notes); if (p) out.push({ ...p, view: 'printed' }); continue; }
    const k = w.conflict + '|' + w.units.join(','), g = groups.get(k) || { conflict: w.conflict, alts: [] }; g.alts.push(w); groups.set(k, g);
  }
  for (const g of groups.values()) {
    const placed = g.alts.map(w => place(w, helpers, notes)).filter(Boolean); if (!placed.length) continue;
    const want = choices && choices[g.conflict], chosen = want && placed.find(w => w.alt === want);
    if (chosen) { out.push({ ...chosen, view: 'chosen' }); continue; }
    const rule = rules.get(g.conflict) || RULE_RANGE_END;               // the only rule there is; a record that names another is not read as this one
    if (rule !== RULE_RANGE_END) { notes.push({ id: g.alts[0].id, units: g.alts[0].units, why: `conflict ${g.conflict}: unknown rule ${rule}; no alternative is played` }); continue; }
    const best = placed.reduce((a, b) => (b.from_min > a.from_min || (b.from_min === a.from_min && b.to_min < a.to_min) ? b : a));
    out.push({ ...best, view: 'rule' });
  }
  out.sort((a, b) => a.from_min - b.from_min || a.to_min - b.to_min || (a.id < b.id ? -1 : 1));
  return { windows: out, notes };
}

// the windows of one unit as stretches of service: windows that touch or overlap are one stretch; the start tier is the first window's, the end tier the one that ends last
export function stretchesOf(windows) {
  const ws = [...windows].sort((a, b) => a.from_min - b.from_min), out = [];
  for (const w of ws) {
    const last = out[out.length - 1];
    if (last && w.from_min <= last.to_min) { if (w.to_min > last.to_min) { last.to_min = w.to_min; last.end_tier = w.end_tier; last.end_window = w.id; } last.ids.push(w.id); continue; }
    out.push({ from_min: w.from_min, to_min: w.to_min, start_tier: w.start_tier, end_tier: w.end_tier, start_window: w.id, end_window: w.id, ids: [w.id] });
  }
  return out;
}

// Round 8 (DEC-CIN8-3): the window of the infantry record that holds a unit at a minute (minutes of the app clock, as from_min and to_min are), or null. Pure; the overlay reads the tier of the fire from it.
export const infantryWindowAt = (windows, unitId, tMin) => (windows || []).find(w => w.units && w.units.includes(unitId) && tMin >= w.from_min - 1e-9 && tMin < w.to_min - 1e-9) || null;

// DEC-CIN16-VISUAL-14: the pieces of a battery that a window plays. `guns` is the layer unit's `guns` ({ count, types: [{ count, type_id }] }); the result is { k: [piece numbers] | null (every piece present), n, of, stand_in, tier, basis } or null
// (no pieces named, or the layer draws no guns for the unit). select 'type': the pieces of the type the report prints, numbered in the order of the layer's type list (a window that names a type the unit does not hold plays no piece);
// select 'count_first': the report prints how many pieces and not which: the first n by number STAND IN (plausible-procedural, marked); select 'all_present': the report names the battery and the time, every piece the layer shows present serves; select 'type_not': every piece but those of the named type.
export function piecesOf(w, guns) {
  const p = w && w.play_pieces, N = guns && guns.count > 0 ? guns.count : 0; if (!p || !N) return null;
  if (p.select === 'all_present') return { k: null, n: N, of: N, stand_in: false, tier: p.tier, basis: p.basis };
  if (p.select === 'count_first') { const n = Math.min(p.count, N); return { k: Array.from({ length: n }, (_, i) => i), n, of: N, stand_in: true, tier: p.tier, basis: p.basis }; }
  if (p.select === 'type') { const k = []; let i = 0; for (const t of (guns.types || [])) for (let c = 0; c < t.count; c++, i++) if (t.type_id === p.type_id) k.push(i); return { k, n: k.length, of: N, stand_in: false, tier: p.tier, basis: p.basis }; }
  // DEC-RECON-ROSTER-3, select 'type_not': the pieces of every type but the one named (Ross' battery: the five pieces at the position, the howitzer being with Wilcox's brigade); a piece of a type the layer leaves open (type_id null) is served: only a piece KNOWN to be of the excluded type stands.
  if (p.select === 'type_not') { const k = []; let i = 0; for (const t of (guns.types || [])) for (let c = 0; c < t.count; c++, i++) if (t.type_id !== p.type_id) k.push(i); return { k, n: k.length, of: N, stand_in: false, tier: p.tier, basis: p.basis }; }
  return null;
}
