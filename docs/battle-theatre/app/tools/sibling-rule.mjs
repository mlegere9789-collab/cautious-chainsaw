// The sibling-road rule (history layer v6, DEC-015): which undrawn leaf units are drawn by a MODELLED road of approach, and why each of the others stays an open gap.
//   node docs/battle-theatre/app/tools/build-sibling-approach.mjs      writes data/sibling-approach.json (this module computes it; tests re-run it and compare)
//
// The rule (every clause is tested; nothing in it invents a road, a time or a coordinate):
//   1. A leaf unit that is an open gap in v5 (no road of approach anywhere on its line of command) takes the road documented for the OTHER formations of its corps ONLY IF
//        a. every documented sibling formation names the same gazetteer road. A sibling is an approach record of v5 (a PDF-ledger row or a re-read claim, never a modelled record) attached to
//           a formation that stands strictly under the unit's corps (the formation directly under the army for the cavalry division) and is not on the unit's own line of command;
//           at least one must exist; the road must cross the loaded ground;
//        b. no report for the unit or any formation above it names a road that the repository cannot place (the road from Scotland, the route by Horner's Mill, a railroad), another road of
//           approach, or a road that does not cross the loaded ground (Black Horse Tavern Road); and the reports of the chain do not disagree (approach_block). Every claim of the audit
//           (APPROACH-AUDIT.md) that names a road on the chain carries a class in data/sibling-review.json (read by hand; a claim without a class stops the build);
//        c. the unit has a gate and a single-label day position (a Bachelder sheet), or (round 12, DEC-CIN12-1) a reconstructed stop (data/reconstructions.json); a unit without one is not drawn (it would only stand in a column at the edge).
//   2. Stuart's cavalry (cs-cav-*): the sibling rule is not applied to it at all. It is drawn only by a road documented for its own brigade or division; none of the 16 units has a day position.
//   3. The record is attached at the highest formation below the corps all of whose leaf units are either drawn by it or already have a nearer road; the tier is plausible-procedural, the record is
//      marked modelled, and it names every sibling it rests on (report, page, printed words).
import { boxCrossings } from '../src/history/gazetteer.mjs';

export const RULE_ID = 'DEC-015', REGISTER = 'EG-0070', MODELLED_TIER = 'plausible-procedural';
export const BLOCKING_CLASSES = ['unplaceable', 'other_approach', 'outside_ground', 'disagree'];
// round 16 (DEC-CIN16-ENGINE-1): a documented sibling is a record the sources PRINT for a formation: never a modelled sibling road (kind sibling) and never the starting view of a road conflict (kind conflict: a delegated choice).
// `review.own_route_formations` ({ formation id: why }, data/sibling-review.json) lists the formations whose own reports contradict the road of every sibling formation (the 3rd Cavalry Division and the horse artillery, DEC-CIN16-ROADS-1):
// a unit on their line of command takes no sibling road, however many siblings agree, unless a road is documented for the unit's own line of command (then it is not an open leaf at all).
export const isDocumentedAp = a => a.kind !== 'sibling' && a.kind !== 'conflict';
// the nearest-formation fallback (DEC-CIN16-ROUTES-1) needs documented records on this many of the formation's own sub-formations
export const NEAREST_MIN_SUBFORMATIONS = 2;
// what the reasons are called in the audit (the old codes stay for the open gaps that keep them)
export const SIBLING_CODES = [
  ['siblings_disagree', 'the documented sibling formations of the corps name different roads (for example the Second Corps: Early the Harrisburg Road, Rodes the Carlisle Road): none is chosen'],
  ['no_sibling_road', 'no other formation of the corps has a documented road of approach, so there is nothing to take the road from'],
  ['sibling_road_no_day_position', 'the sibling road is available, but the unit has no single-label day position (a Bachelder sheet), so a drawn unit would only stand in a column at the edge of the ground: not drawn'],
  ['cavalry_own_road_only', 'Stuart’s cavalry: drawn only by a road documented for its own brigade or division, and only earlier marches are printed (no day position either)'],
];

// written to data/sibling-approach.json (codes) only while data/sibling-review.json lists own_route_formations
export const OWN_ROUTE_CODE = ['own_route_formation', 'the formation the unit belongs to has its own route: its own reports contradict the road of every sibling formation (data/sibling-review.json own_route_formations), so no sibling road is taken for it until a road is documented for its own line of command'];
export const ROAD_CONFLICT_CODE = ['road_conflict_no_place', 'the road of the unit is carried as a conflict of sources (every reading selectable), but the record gives the unit no place on the loaded ground that it can reach: nothing is drawn where no place exists (no sibling road is taken for it)'];
export function chainOf(by, id) { const o = []; for (let u = by.get(id); u; u = u.parent ? by.get(u.parent) : null) o.push(u.id); return o; }

// L5: the layer built without the sibling records; rows: the claim rows of the audit of that layer; review: data/sibling-review.json; leafReason: the audit's reason for each open leaf of L5
export function siblingRule({ L5, rows, review, leafReason, gateOf, firstId = null, recon = null }) {   // firstId: the number of the first record; null = the one after the highest approach record of the layer (v8: ledger E added AP-42 and AP-43)
  const by = new Map(L5.units.map(u => [u.id, u])), gaz = L5.gazetteer, PL = L5.placement, errors = [];
  const box = PL.box, crosses = road => boxCrossings(gaz.resolve(road).line, box).some(c => c.inward) || boxCrossings(gaz.resolve(road).line.slice().reverse(), box).some(c => c.inward);
  const roadId = road => gaz.resolve(road).id;
  const open = L5.units.filter(u => !u.children.length && u.render.status === 'not_drawn');
  const reconUnits = new Set(); for (const e of (recon && recon.positions) || []) for (const x of e.units) reconUnits.add(x);
  const hasRecon = u => chainOf(by, u.id).some(x => reconUnits.has(x));      // round 12 (DEC-CIN12-1): a unit with a reconstructed stop stands somewhere, not in a column at the edge
  const hasDay = u => !!(u.day_positions && u.day_positions.days.some(d => d.status === 'single')) || hasRecon(u);
  const classOf = r => (review.claims[r.claim] && review.claims[r.claim].class) || review.by_code[r.code] || null;
  const rowsOf = id => { const ch = new Set(chainOf(by, id)); return rows.filter(r => ch.has(r.unit) && r.code !== 'used' && r.code !== 'record_text_only'); };
  const ownAps = PL.ap.filter(isDocumentedAp), ownRoute = review.own_route_formations || {};
  const reasonCode = new Map(leafReason.map(r => [r.id, r.code]));
  const verdict = new Map(), explicit = new Set();
  for (const u of open) {
    const ch = chainOf(by, u.id), plan = L5.plans.get(u.id), top = ch.length >= 2 ? ch[ch.length - 2] : ch[0], v5code = reasonCode.get(u.id);
    const say = (status, code, why, extra = {}) => verdict.set(u.id, { status, code, why, top, ...extra });
    // a unit whose road is carried as a conflict of sources (placement.mjs road_conflicts, DEC-CIN16-ENGINE-1) has a road of its own, drawn or not: where it is not drawn the record gives it no place; no sibling road is taken for it
    if (PL.roadConflictOf(u.id)) { say('open', ROAD_CONFLICT_CODE[0], `${ROAD_CONFLICT_CODE[1]} (${PL.roadConflictOf(u.id).id})`); continue; }
    if (!plan) { say('open', 'no_figure', 'a headquarters, staff or grouping entry: the record gives it no figure'); continue; }
    if (plan.blocked) { say('open', 'reports_disagree', plan.reason); continue; }
    if (plan.approach && /does not cross/.test(plan.reason)) { say('open', 'road_outside_ground', plan.reason); continue; }
    // (b) the reports of the line of command
    const mine = rowsOf(u.id), blockers = [];
    for (const r of mine) {
      const c = classOf(r);
      if (!c) { errors.push(`${r.claim} (${r.unit}, audit code ${r.code}) sits on the line of command of ${u.id} and has no class in sibling-review.json`); continue; }
      if (!(c in review.classes)) errors.push(`${r.claim}: class ${c} is not defined`);
      if (BLOCKING_CLASSES.includes(c)) blockers.push({ r, c });
    }
    if (blockers.length) {
      const pick = blockers.find(x => x.r.code === v5code) || blockers[0], code = (review.claims[pick.r.claim] || {}).code || pick.r.code;
      say('open', code, `${review.classes[pick.c]} (${pick.r.claim}: “${pick.r.printed}”)`, { blockers: blockers.map(x => x.r.claim) });
      continue;
    }
    // Stuart's cavalry: the sibling rule is not applied (clause 2)
    if (ch.includes('cs-cav-div')) { say('open', 'cavalry_own_road_only', SIBLING_CODES.find(c => c[0] === 'cavalry_own_road_only')[1]); continue; }
    // (a) the documented siblings of the corps
    const inChain = new Set(ch), guarded = ch.find(x => ownRoute[x]), nearestOk = review.nearest_formation_corroborated || {};
    const sibsUnder = sc => ownAps.filter(a => { if (!by.has(a.unit)) return false; const ac = chainOf(by, a.unit); return a.unit !== sc && ac.includes(sc) && !inChain.has(a.unit) && !PL.entryOf(a).error; });
    // the sub-formations of `sc` (its direct children) that carry a documented record among `list`: how many independent formations print a road
    const kidsOf = (sc, list) => new Set(list.map(a => { const ac = chainOf(by, a.unit); return ac[ac.indexOf(sc) - 1]; }));
    let scope = top, sibs = sibsUnder(top);
    // (a') where the siblings of the corps disagree, the NEAREST enclosing formation whose own sub-formations print documented roads is used, if they agree (DEC-CIN16-ROUTES-1: Johnson's division, Nicholls' brigade and Andrews' battalion on the
    // Chambersburg Pike). Hardened (DEC-CIN16-ENGINE-1): (i) the nearest formation must have documented records on at least NEAREST_MIN_SUBFORMATIONS of its own sub-formations (a single record under a division, one brigade's, cannot draw
    // the rest of the division on its road without its own evidence), unless sibling-review.json nearest_formation_corroborated names the formation and the evidence of its own (the First Cavalry Division: both brigades "via Emmitsburg"); (ii) never for a formation on whose line of command an own_route_formations entry stands (the 3rd Cavalry Division, the horse artillery: their own reports contradict a sibling road)
    if (!guarded && new Set(sibs.map(a => roadId(a.road))).size > 1) { for (let i = 1; i < ch.length - 1; i++) { const s2 = sibsUnder(ch[i]); if (s2.length && (kidsOf(ch[i], s2).size >= NEAREST_MIN_SUBFORMATIONS || nearestOk[ch[i]])) { sibs = s2; scope = ch[i]; break; } } }
    if (!sibs.length) { say('open', 'no_sibling_road', SIBLING_CODES.find(c => c[0] === 'no_sibling_road')[1]); continue; }
    const roads = [...new Set(sibs.map(a => roadId(a.road)))];
    if (roads.length > 1) { say('open', 'siblings_disagree', `${SIBLING_CODES.find(c => c[0] === 'siblings_disagree')[1]} (${[...new Set(sibs.map(a => `${a.road} (${a.id}, ${a.unit})`))].join('; ')})`, { roads: [...new Set(sibs.map(a => a.road))] }); continue; }
    // a formation whose own reports contradict the sibling roads (round 16, DEC-CIN16-ROADS-1): even where the siblings agree, no sibling road is taken for it
    const guard = ch.find(x => ownRoute[x]);
    if (guard) { say('open', 'own_route_formation', `${OWN_ROUTE_CODE[1]} (${guard}: ${ownRoute[guard]})`, { guard, roads: [...new Set(sibs.map(a => a.road))] }); continue; }
    const road = gaz.resolve(sibs[0].road).name;
    if (!crosses(road)) { say('open', 'road_outside_ground', `the sibling road ${road} does not cross the loaded ground`); continue; }
    // (c) a gate and a day position
    const gate = gateOf(u.id);
    if (!Number.isFinite(gate) || !hasDay(u)) { say('open', 'sibling_road_no_day_position', SIBLING_CODES.find(c => c[0] === 'sibling_road_no_day_position')[1], { road, siblings: sibs.map(a => a.id) }); continue; }
    say('sibling', 'sibling', `drawn by the road of the sibling formations of ${scope}: ${road}`, { road, scope, siblings: sibs.map(a => a.id), reviewed: mine.map(r => r.claim) });
    for (const r of mine) explicit.add(r.claim);
  }
  // clause 3: attach at the highest formation below the corps all of whose leaves are drawn by the rule or already have a nearer road
  const leavesUnder = x => L5.units.filter(u => !u.children.length && chainOf(by, u.id).includes(x));
  const okLeaf = (u, x) => { if (u.render.status === 'not_on_field' || !L5.plans.get(u.id) || PL.roadConflictOf(u.id)) return true; const v = verdict.get(u.id); if (v) return v.status === 'sibling'; const info = PL.approachInfo(u.id); return !!info && chainOf(by, u.id).indexOf(info.owner) < chainOf(by, u.id).indexOf(x); };
  const allOk = x => leavesUnder(x).every(u => okLeaf(u, x)) && by.get(x).level !== 'corps' && by.get(x).level !== 'army';
  const nodeOf = new Map();
  for (const u of open) { const v = verdict.get(u.id); if (v.status !== 'sibling') continue; const ch = chainOf(by, u.id); let node = u.id; const sc0 = verdict.get(u.id).scope || null; for (let i = 1; i < ch.length; i++) { if (sc0 && sc0 !== ch[ch.length - 2] && ch[i] === sc0) break; if (allOk(ch[i])) node = ch[i]; else break; } nodeOf.set(u.id, node); }
  const rosterIdx = new Map(L5.units.map((u, i) => [u.id, i])), nodes = [...new Set(nodeOf.values())].sort((a, b) => rosterIdx.get(a) - rosterIdx.get(b));
  const approach = [];
  let n = firstId ?? (Math.max(0, ...PL.ap.filter(isDocumentedAp).map(a => +/\d+/.exec(a.id)[0])) + 1);
  for (const node of nodes) {
    const leaves = open.filter(u => nodeOf.get(u.id) === node).map(u => u.id), v = verdict.get(leaves[0]), top = v.top;
    for (const l of leaves) { const w = verdict.get(l); if (w.road !== v.road || w.top !== top) errors.push(`${node}: leaves differ in road or corps`); }
    const sc = v.scope || top, sibs = ownAps.filter(a => by.has(a.unit) && chainOf(by, a.unit).includes(sc) && a.unit !== sc && !chainOf(by, node).includes(a.unit) && !PL.entryOf(a).error);
    const reviewed = [...new Set(leaves.flatMap(l => verdict.get(l).reviewed))].sort();
    const sibRow = a => {
      const c = a.claim ? (PL.claims[a.claim] || null) : null, u = by.get(a.unit);
      return { ap: a.id, unit: a.unit, unit_name: u.name, road: a.road, tier: a.tier, source: a.claim ? 'claim' : 'ledger_row', ...(a.claim ? { claim: a.claim, claims: a.claims, report: c.report, ...(c.source_kind ? { source_kind: c.source_kind, work: c.work } : {}), page: c.page, ledger: c.ledger, claim_tier: a.claim_tier } : { row: a.row, cell: a.cell }),
        phrase: a.phrase, phrase_in: a.phrase_in || 'ledger_cell', ...(a.concordance ? { concordance: a.concordance.id, printed_name: a.concordance.printed_name } : {}), ...(a.identification ? { identification: a.identification } : {}) };
    };
    approach.push({ id: `AP-${String(n++).padStart(2, '0')}`, kind: 'sibling', unit: node, formation: sc, road: v.road, modelled: true, tier: MODELLED_TIER, decision: RULE_ID, register: REGISTER, added_in: 'v6',
      siblings: sibs.map(sibRow), claims: [...new Set(sibs.flatMap(a => a.claims || (a.claim ? [a.claim] : [])))], leaves, reviewed,
      note: `${node} has no road of approach on its line of command. Every documented formation of ${sc} (${sibs.length}) names ${v.road}; no report on the line of command names another road, one the repository cannot place, or one outside the loaded ground (the claims read are in reviewed). The road is MODELLED from the siblings, not printed for this unit.` });
  }
  for (const [id, v] of verdict) if (v.status === 'sibling' && !nodeOf.has(id)) errors.push(`${id}: no node`);
  return { approach, verdict, nodeOf, errors, explicit: [...explicit].sort() };
}
