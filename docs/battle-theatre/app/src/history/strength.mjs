// Strengths. The PDF prints a figure only for the 13 corps rows of the B.3 table (Stone Sentinels, a weak source) and for 8 brigades. Those are carried as the printed
// single figures they are (no range is declared by the PDF and none is invented). A leaf unit (regiment, battalion, battery) with no figure of its own gets a PROCEDURAL SHARE:
// the figure of its nearest figured ancestor, less the figures of figured sub-units, shared equally by the leaf units that are on the field. This is not a claim about
// that unit: the basis string says so, the tier is plausible-procedural, the source is weak. Busey and Martin (regimental strengths) are not available.
//
//   strength = { min, max, basis, tier, sources, weak_source, drawn, kind }
//     kind 'printed'   : min = max = the printed figure (a single figure, range not declared); drawn = 0 for aggregates (the leaves carry the figures)
//     kind 'procedural': min = max = null (the record has no figure); drawn = the share, the number of figures the renderer instances
//     kind 'none'      : not on the field (gating rule 2) or no pool; drawn = 0
export const BASIS_PRINTED = 'single figure printed in the PDF B.3 table (Stone Sentinels, caveats in B.1; a weak source); the PDF declares no range, so none is given (C-047)';
// The open register entries that hold the two causes of an open-gap strength: EG-0942 (headquarters, persons and an artillery group with no figure) and EG-D16-03 (listed as not on the field).
export const REG_NO_FIGURE = 'EG-0942', REG_NOT_ON_FIELD = 'EG-D16-03';
export const BASIS_PROCEDURAL = 'plausible-procedural: corps figure shared by regiment count, Busey and Martin not available';
// A printed entry that the roster expands into one unit per battery (Hunt: "Ricketts' (F and G, First Pennsylvania, six 3-inch)") is ONE battery: the units record it as `entry` {members, printed}
// (from kit/verified_oob.json). It takes one share of the pool, not one per member; the members divide that share evenly, the remainder to the first member (order of the unit ids),
// the rule the guns and the rounds of the same entry use. How the entry divides between its batteries is not in the record: the split is plausible-procedural.
export const entryShare = (total, k, at) => Math.floor(total / k) + (at < total % k ? 1 : 0);
export const entryMembers = u => (u && u.entry && Array.isArray(u.entry.members) && u.entry.members.length > 1 ? [...u.entry.members].sort() : null);

const isLeafLevel = u => ['regiment', 'battalion', 'battery', 'company', 'artillery_battalion'].includes(u.level) || (u.level === 'artillery_brigade' && u.children.length === 0 && u.arm === 'artillery') ||
  (u.children.length === 0 && ['brigade'].includes(u.level) && u.status !== 'on_field');
const onField = u => u.status === 'on_field' || u.status === 'partly_on_field';
// DEC-RECON-ROSTER-3 (EG-RECON-ROSTER-8): a person, a headquarters, a command or a group of artillery with nothing under it is not a leaf of the pools above (it takes no share of a formation's figure: a headquarters is not one of the units
// that the corps total is divided among), but it can be DRAWN when the verified record gives it a figure of its own (a documented return, the persons the verified table names for it, or the one man of a person).
export const isStaffLeaf = u => ['person', 'headquarters', 'command', 'artillery_group'].includes(u.level) && u.children.length === 0;
// DEC-GROUND-EXTEND-1 (EG-RECON-ARRIVALS-2-08): the PRESENT PART of a unit. A regiment or battery that is on the field or partly on it and whose only sub-units (a company, a pair of batteries) are all NOT on the field
// is itself a leaf of the pool: the sub-units carry no men on the field, so the men that are there are the unit's. Nothing is subtracted for the absent sub-units: the record prints no strength for them or for the present part, and a
// subtraction would be an invented figure; the share is therefore the same as a sibling's and its basis says that it may include men of the absent part (an upper reading, plausible-procedural, never a count).
export const presentPart = (u, by) => u.children.length > 0 && isLeafLevel(u) && onField(u) && u.children.every(c => by.has(c) && !onField(by.get(c)));

// -> Map(unitId -> strength) for every unit, and a report of the pools
export function allocateStrengths(units) {
  const by = new Map(units.map(u => [u.id, u])); const kids = id => by.get(id).children.map(c => by.get(c));
  const out = new Map(), pools = [];
  // a present part is a leaf AND its (absent) sub-units are still walked, so they stay claimed, not on the field, as before
  const leavesUnder = id => { const r = []; const walk = u => { if (u.children.length === 0) { if (isLeafLevel(u)) r.push(u); } else { if (presentPart(u, by)) r.push(u); for (const c of kids(u.id)) walk(c); } }; walk(by.get(id)); return r; };
  const figure = u => (u.strength && Number.isFinite(u.strength.strength) ? u.strength.strength : null);
  // every leaf is claimed by its nearest figured ancestor (a figured brigade before a figured corps)
  const claimed = new Map();
  const figured = units.filter(u => figure(u) != null).map(u => u.id);
  const depth = id => { let d = 0, u = by.get(id); while (u.parent) { d++; u = by.get(u.parent); } return d; };
  for (const id of figured.sort((a, b) => depth(b) - depth(a))) for (const l of leavesUnder(id)) if (!claimed.has(l.id)) claimed.set(l.id, id);   // deepest figured ancestor first
  const members = new Map(figured.map(id => [id, []])); for (const [leaf, owner] of claimed) members.get(owner).push(by.get(leaf));
  const printed = id => { const s = by.get(id).strength; return { figure: figure(by.get(id)), label: s.label, lost: s.lost, basis_printed: s.basis_printed }; };
  for (const id of figured) {
    const ms = members.get(id).filter(onField), fig = figure(by.get(id));
    // figures of figured sub-units are inside this unit's figure already; the pool is what is left for the leaves it claims directly
    const sub = figured.filter(o => o !== id && isDescendant(by, o, id) && !figured.some(p => p !== o && p !== id && isDescendant(by, o, p) && isDescendant(by, p, id)));   // figured units directly inside (no figured unit between)
    const subFig = sub.reduce((s, o) => s + figure(by.get(o)), 0), pool = fig - subFig;
    const share = ms.length ? Math.round(pool / ms.length) : 0;
    const entryOn = new Map(); for (const l of ms) { const g = entryMembers(l); if (g) { const k = g.join('|'); if (!entryOn.has(k)) entryOn.set(k, []); entryOn.get(k).push(l.id); } }     // printed entry -> its members on the field in this pool
    const mine = l => { const g = entryMembers(l); if (!g || !onField(l)) return null; const on = entryOn.get(g.join('|')).slice().sort(); return { members: g, on_field: on, share: entryShare(share, on.length, on.indexOf(l.id)), printed: l.entry.printed }; };
    pools.push({ owner: id, figure: fig, sub_figured: sub, pool, leaves_on_field: ms.length, leaves_not_on_field: members.get(id).length - ms.length, share, ...printed(id) });
    for (const l of members.get(id)) { const e = mine(l); out.set(l.id, onField(l) ? { min: null, max: null, drawn: e ? e.share : share, kind: 'procedural', ...(presentPart(l, by) ? { present_part: { absent_children: [...l.children], note: 'only the sub-units named here are off the field; no strength is printed for the unit, its present part or the absent sub-units; one pool share is drawn, as for a sibling, and it may include men of the absent part (nothing is subtracted: that would be an invented figure)', tier: 'plausible-procedural', register: 'EG-RECON-ARRIVALS-2-08' } } : {}), basis: `${BASIS_PROCEDURAL}${presentPart(l, by) ? '; PRESENT PART of a unit partly on the field (its sub-units ' + l.children.join(', ') + ' were not at Gettysburg or not on the field, no figure is printed for them, none is subtracted)' : ''}. Share ${share} = ${fmt(pool)} (${by.get(id).name_printed || by.get(id).name} figure${subFig ? ` less ${fmt(subFig)} printed for its sub-units` : ''}) / ${ms.length} leaf units on the field.${e ? ` One figure for ${e.members.length} roster units: "${e.printed}" is printed once, as one battery, so it takes this one share between its members (${e.members.join(', ')}); ${e.share} of ${share} are drawn for this unit (an even split, the remainder to the first member: plausible-procedural).` : ''}`, tier: 'plausible-procedural', sources: ['SS-B3', 'PDF-B3'], weak_source: true, pool_owner: id,
        ...(e ? { shared_entry: { members: e.members, printed: e.printed, entry_share: share, share: e.share, split: 'even, the remainder to the first member (order of the unit ids)', split_tier: 'plausible-procedural', entry_figure_tier: 'plausible-procedural (the pool share); the table\'s figures of the entry are in `alternatives`' } } : {}) }
      : { min: null, max: null, drawn: 0, kind: 'none', basis: 'not on the field (PDF B.2.4 gating rule 2): no figure is drawn', tier: 'inferred', sources: ['PDF-B24'], weak_source: false, pool_owner: id }); }
  }
  // printed figures on the units that carry them
  for (const id of figured) { const u = by.get(id), p = printed(id); out.set(id, { min: p.figure, max: p.figure, drawn: 0, kind: 'printed', basis: `${BASIS_PRINTED}; "${p.label}", lost ${fmt(p.lost)}`, tier: 'inferred', sources: ['SS-B3', 'PDF-B3'], weak_source: true, lost: p.lost }); }
  // everything else: aggregates and leaves with no pool
  for (const u of units) if (!out.has(u.id)) {
    if (u.children.length && !presentPart(u, by)) out.set(u.id, { min: null, max: null, drawn: 0, kind: 'none', basis: 'aggregate: its leaf units carry the figures; no figure is printed for this unit', tier: 'inferred', sources: ['PDF-B3'], weak_source: true });
    else out.set(u.id, { min: null, max: null, drawn: 0, kind: 'none', basis: onField(u) ? 'no figure and no figured ancestor in the record' : 'not on the field (PDF B.2.4 gating rule 2): no figure is drawn', tier: 'open gap', sources: ['PDF-B24'], weak_source: false, register: onField(u) ? REG_NO_FIGURE : REG_NOT_ON_FIELD });
  }
  return { strengths: out, pools, claimed };
}
function isDescendant(by, id, anc) { let u = by.get(id); while (u && u.parent) { if (u.parent === anc) return true; u = by.get(u.parent); } return false; }
const fmt = n => Number(n).toLocaleString('en-US');
export { isLeafLevel, onField };
