// A serving piece's timeline cut into SLICES: the stretches in which it loads one round (state 10 of the plan's gun drill: canister or not) and the stretches in which an enemy unit is on top of it (state 12: melee).
// One slice becomes one segment of the crew group's animator with its own FirePlan (crowd/anim.mjs _segsOf). A PURE function of the range profile (crowd/gun-scene.mjs) and the piece: no clock, no randomness.
//
// Rules (all inferred or plausible-procedural, see anim3d/gun-round.mjs):
//   * the round follows the range by the Instruction for Field Artillery's bands (chooseRound): the range a report prints for the window, else the distance to the nearest enemy unit where it exceeds the position uncertainty; beyond every printed table there is no round and no target;
//   * a change of round is adopted only when two consecutive samples agree (a column crossing 350 yd does not flicker the cycle);
//   * an enemy unit's centre within OVERRUN_M of the piece is melee: the piece is not served in that stretch (no shot), the men fight;
//   * the first slice of a segment that begins the service starts with the unlimber window (state 1); the plan's first shot comes after it;
//   * the last slice of a segment that is followed by a retreat ends with the prolonge window (state 11): the plan stops PROLONGE_S before the end;
//   * the rounds a piece fires over all its slices stay within its stock (the caller's `state.fired` carries the running total and `state.byType` the total of each kind: gate Q14.6; a double charge of canister is two canisters).
import { FirePlan } from '../anim3d/fire-plan.mjs';
import { chooseRound, isCanister, CANISTER_CYCLE, CANISTER_PACE, ROUND_RULE, OVERRUN_M, YD } from '../anim3d/gun-round.mjs';
import { stockOf } from '../anim3d/gun-stock.mjs';
import { UNLIMBER_S, PROLONGE_S } from '../anim3d/gun-detach.mjs';

// the runs of a profile: [{ t0, t1, key, round, melee, band, tier, src, range_m, rangeBasis, rangeSigmaM, rangeYd, doc, target, origin, unit }] covering [t0, end)
// The RANGE of a sample has three bases (review of 18d9e829: the 14 guns of XII Corps fired canister at "101 to 143 m", the distance between two point estimates whose own placement is 490 and 125 m uncertain):
//   * documented: a report prints the range for the window (s.doc, app/data/gun-fire-record.json): the round follows the printed range, the target lies at it along the bearing to the nearest enemy unit; an enemy centre
//     is not needed and melee does not apply;
//   * computed: the distance to the nearest enemy centre, used only where it is larger than the combined position uncertainty of the two ends (s.sig, 1 sigma: the stage's own sigma_m);
//   * unresolved: the distance lies inside that uncertainty (including an enemy "on the piece"): no range, no round, no target and no melee is claimed (the piece is still served: the record says the unit fired).
export function gunRuns(profile, pieceId, end, o = {}) {
  const rr = yd => chooseRound(yd, pieceId, { doubleInsideYd: o.doubleInsideYd });
  const docRound = d => { const a = rr(d.lo_yd).round, b = rr(d.hi_yd).round; return a && a === b ? a : null; };      // a printed range that straddles two bands names no round
  const keyOf = s => s.doc ? `doc:${s.doc.id}:${docRound(s.doc) || 'open'}` : !(s.d < Infinity) ? 'none' : s.sig > 0 && s.d <= s.sig ? 'unranged' : s.d <= OVERRUN_M ? 'melee' : (rr(s.d / YD).round || 'none');
  const keys = profile.map(keyOf);
  for (let pass = 0; pass < 2; pass++) for (let j = 1; j + 1 < keys.length; j++) if (keys[j] !== keys[j - 1] && keys[j - 1] === keys[j + 1]) keys[j] = keys[j - 1];       // a single sample is not a change
  if (keys.length > 1 && keys[keys.length - 1] !== keys[keys.length - 2]) keys[keys.length - 1] = keys[keys.length - 2];
  const runs = [];
  for (let j = 0; j < profile.length; j++) {
    if (j && keys[j] === keys[j - 1]) continue;
    const s = profile[j], key = keys[j], doc = key.startsWith('doc:') ? s.doc : null, melee = key === 'melee', unranged = key === 'unranged';
    const round = doc ? docRound(doc) : melee || unranged || key === 'none' ? null : key, rr0 = round ? (doc ? rr((doc.lo_yd + doc.hi_yd) / 2) : rr(s.d / YD)) : null;
    const rangeM = doc ? (doc.lo_yd + doc.hi_yd) / 2 * YD : s.d < Infinity && !unranged && !melee ? s.d : null;
    let target = null, origin = null;
    if (round) {
      origin = { x: s.gx, z: s.gz };
      if (doc) { const dx = s.tx - s.gx, dz = s.tz - s.gz, L = Math.hypot(dx, dz); target = L > 0 && L < Infinity ? { x: s.gx + dx / L * rangeM, z: s.gz + dz / L * rangeM } : null; if (!target) origin = null; }
      else target = { x: s.tx, z: s.tz };
    }
    runs.push({ t0: s.t, t1: Infinity, key, round, melee, band: rr0 && rr0.band, tier: rr0 ? (doc ? 'inferred' : rr0.tier) : null, src: rr0 ? rr0.src : [], range_m: rangeM, rangeBasis: doc ? 'documented' : unranged ? 'unresolved' : round ? 'computed' : null, rangeSigmaM: s.sig > 0 ? s.sig : 0, rangeYd: doc ? [doc.lo_yd, doc.hi_yd] : null, doc, target, origin, unit: s.unit, d_m: s.d < Infinity ? s.d : null });
  }
  runs.forEach((r, q) => { r.t1 = q + 1 < runs.length ? runs[q + 1].t0 : end; });
  return runs;
}
// the number of shots a plan of one gun fires (its stock bound and its window applied)
export const shotsOf = p => Math.max(0, p.lastCycle(0) + 1);

// segment specs for one serving stretch [g.t0, end) of piece `unitId`. o: { profile, pieceId, cap, first, nextAct, base (the base cycle {min,max,basis}), seed, unitId, state: { fired } }. `g` is the segment as the activity timeline made it.
export function gunParts(g, end, o) {
  const runs = gunRuns(o.profile, o.pieceId, end, { doubleInsideYd: o.doubleInsideYd }), st = o.state || { fired: 0 }, parts = [], last = runs.length - 1; st.byType = st.byType || {};
  const retire = o.nextAct === 'retreat' && Number.isFinite(end) && end - g.t0 > UNLIMBER_S + PROLONGE_S + 5, caps = o.typeCaps || null;
  runs.forEach((r, q) => {
    if (r.melee) { parts.push({ ...g, t0: q === 0 ? g.t0 : r.t0, activity: 'melee', mode: undefined, plan: undefined }); return; }
    const canister = isCanister(r.round), unl = o.first && q === 0, pro = retire && q === last;
    const startS = unl ? g.t0 + UNLIMBER_S : q === 0 ? g.t0 : r.t0, endS = pro ? r.t1 - PROLONGE_S : r.t1;
    const pace = canister ? CANISTER_PACE : {}; let remaining = Math.max(0, o.cap - st.fired);
    const sk = r.round ? stockOf(r.round) : null;                                              // the stock of this kind of round (gate Q14.6: per kind where a chest or an expenditure by kind is printed, EG-GUN-02 otherwise)
    if (sk && sk.n > 1) remaining = Math.floor(remaining / sk.n);                             // the total cap is in rounds: a double charge spends two of them
    if (sk && caps && caps.caps && caps.caps[sk.cls] !== undefined) remaining = Math.min(remaining, Math.floor(Math.max(0, caps.caps[sk.cls] - (st.byType[sk.cls] || 0)) / sk.n));
    const why = r.rangeBasis === 'documented' ? `range documented: ${r.rangeYd[0]} to ${r.rangeYd[1]} yd (${r.doc.id}); ` : r.rangeBasis === 'unresolved' ? `range unresolved: the nearest enemy centre lies ${Math.round(r.d_m)} m away, inside the ${Math.round(r.rangeSigmaM)} m uncertainty of the two placements: no range, round or target is claimed. ` : '';
    const plan = FirePlan.create({ unitId: o.unitId, n: 1, seed: o.seed, mode: 'by_piece', startS, endS, cycleS: canister ? CANISTER_CYCLE : o.base, weapon: 'cannon', fireAtFrac: 0.72, tier: r.tier === 'plausible-procedural' ? r.tier : 'inferred', maxShots: remaining,
      round: r.round, roundBasis: r.round ? why + `${r.band} (${r.src.join(', ') || 'no source'}; ${r.tier}). ` + ROUND_RULE.basis : why, weaponId: o.pieceId || null, target: r.target, origin: r.origin, rangeBasis: r.rangeBasis, rangeYd: r.rangeYd, rangeSigmaM: r.rangeSigmaM, rangeId: r.doc ? r.doc.id : null,
      stockBasis: caps ? caps.basis : '', ...pace });
    const shots = shotsOf(plan); st.fired += shots * (sk ? sk.n : 1); if (sk) st.byType[sk.cls] = (st.byType[sk.cls] || 0) + shots * sk.n;
    const drill = unl || pro ? { ...(unl ? { unlimber: [g.t0, g.t0 + UNLIMBER_S] } : {}), ...(pro ? { prolonge: [r.t1 - PROLONGE_S, r.t1] } : {}) } : null;
    parts.push({ ...g, t0: q === 0 ? g.t0 : r.t0, plan, drill, round: r.round });
  });
  return parts;
}

// the round variants the slice builder can produce, FOUND BY RUNNING IT on a synthetic piece: one that sits 300 m (328 yd) from an enemy unit for ten minutes and then 1,000 m (1,094 yd) for ten more. Used by the gate's node child
// (tools/bt/gates/q14_layer.mjs) so that the drill machine's state 10 is derived from behaviour, not from a flag: the variant exists when the canister slice has a shorter cycle than the other.
export function gunRoundVariants() {
  const prof = []; for (let t = 0; t <= 1200; t += 60) prof.push({ t, d: t < 600 ? 300 : 1000, tx: t < 600 ? 300 : 1000, tz: 0, gx: 0, gz: 0, unit: 0 });
  const base = { min: 30, max: 60 }, parts = gunParts({ t0: 0, activity: 'serve_guns' }, 1200, { profile: prof, pieceId: 'napoleon_12pdr_m1857', cap: 448, first: false, nextAct: null, base, seed: 1863, unitId: 'probe#gun0', state: { fired: 0 } });
  const can = parts.filter(p => p.plan && isCanister(p.plan.round)), oth = parts.filter(p => p.plan && p.plan.round && !isCanister(p.plan.round)), out = [];
  const mean = p => p.plan.cycleBase[0];
  if (can.length && oth.length && mean(can[0]) < mean(oth[0]) && can[0].plan.target) out.push('canister');
  return out;
}
