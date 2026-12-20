// A serving piece's timeline cut into SLICES: the stretches in which it loads one round (state 10 of the plan's gun drill: canister or not) and the stretches in which an enemy unit is on top of it (state 12: melee).
// One slice becomes one segment of the crew group's animator with its own FirePlan (crowd/anim.mjs _segsOf). A PURE function of the range profile (crowd/gun-scene.mjs) and the piece: no clock, no randomness.
//
// Rules (all inferred or plausible-procedural, see anim3d/gun-round.mjs):
//   * the round follows the range to the nearest enemy unit by the Instruction for Field Artillery's bands (chooseRound); beyond every printed table there is no round and no target;
//   * a change of round is adopted only when two consecutive samples agree (a column crossing 350 yd does not flicker the cycle);
//   * an enemy unit's centre within OVERRUN_M of the piece is melee: the piece is not served in that stretch (no shot), the men fight;
//   * the first slice of a segment that begins the service starts with the unlimber window (state 1); the plan's first shot comes after it;
//   * the last slice of a segment that is followed by a retreat ends with the prolonge window (state 11): the plan stops PROLONGE_S before the end;
//   * the rounds a piece fires over all its slices stay within its stock (the caller's `state.fired` carries the running total: gate Q14.6).
import { FirePlan } from '../anim3d/fire-plan.mjs';
import { chooseRound, isCanister, CANISTER_CYCLE, CANISTER_PACE, ROUND_RULE, OVERRUN_M, YD } from '../anim3d/gun-round.mjs';
import { UNLIMBER_S, PROLONGE_S } from '../anim3d/gun-detach.mjs';

// the runs of a profile: [{ t0, t1, key, round, melee, range_m, target, origin }] covering [t0, end)
export function gunRuns(profile, pieceId, end) {
  const rnd = s => chooseRound(s.d / YD, pieceId), keyOf = s => !(s.d < Infinity) ? 'none' : s.d <= OVERRUN_M ? 'melee' : (rnd(s).round || 'none');
  const keys = profile.map(keyOf);
  for (let pass = 0; pass < 2; pass++) for (let j = 1; j + 1 < keys.length; j++) if (keys[j] !== keys[j - 1] && keys[j - 1] === keys[j + 1]) keys[j] = keys[j - 1];       // a single sample is not a change
  if (keys.length > 1 && keys[keys.length - 1] !== keys[keys.length - 2]) keys[keys.length - 1] = keys[keys.length - 2];
  const runs = [];
  for (let j = 0; j < profile.length; j++) {
    if (j && keys[j] === keys[j - 1]) continue;
    const s = profile[j], key = keys[j], melee = key === 'melee', round = melee || key === 'none' ? null : key;
    const rr = round ? chooseRound(s.d / YD, pieceId) : null;
    runs.push({ t0: s.t, t1: Infinity, key, round, melee, band: rr && rr.band, tier: rr ? rr.tier : null, src: rr ? rr.src : [], range_m: s.d < Infinity ? s.d : null, target: round ? { x: s.tx, z: s.tz } : null, origin: round ? { x: s.gx, z: s.gz } : null, unit: s.unit });
  }
  runs.forEach((r, q) => { r.t1 = q + 1 < runs.length ? runs[q + 1].t0 : end; });
  return runs;
}
// the number of shots a plan of one gun fires (its stock bound and its window applied)
export const shotsOf = p => Math.max(0, p.lastCycle(0) + 1);

// segment specs for one serving stretch [g.t0, end) of piece `unitId`. o: { profile, pieceId, cap, first, nextAct, base (the base cycle {min,max,basis}), seed, unitId, state: { fired } }. `g` is the segment as the activity timeline made it.
export function gunParts(g, end, o) {
  const runs = gunRuns(o.profile, o.pieceId, end), st = o.state || { fired: 0 }, parts = [], last = runs.length - 1;
  const retire = o.nextAct === 'retreat' && Number.isFinite(end) && end - g.t0 > UNLIMBER_S + PROLONGE_S + 5;
  runs.forEach((r, q) => {
    if (r.melee) { parts.push({ ...g, t0: q === 0 ? g.t0 : r.t0, activity: 'melee', mode: undefined, plan: undefined }); return; }
    const canister = isCanister(r.round), unl = o.first && q === 0, pro = retire && q === last;
    const startS = unl ? g.t0 + UNLIMBER_S : q === 0 ? g.t0 : r.t0, endS = pro ? r.t1 - PROLONGE_S : r.t1;
    const pace = canister ? CANISTER_PACE : {}, remaining = Math.max(0, o.cap - st.fired);
    const plan = FirePlan.create({ unitId: o.unitId, n: 1, seed: o.seed, mode: 'by_piece', startS, endS, cycleS: canister ? CANISTER_CYCLE : o.base, weapon: 'cannon', fireAtFrac: 0.72, tier: r.tier === 'plausible-procedural' ? r.tier : 'inferred', maxShots: remaining,
      round: r.round, roundBasis: r.round ? `${r.band} (${r.src.join(', ') || 'no source'}; ${r.tier}). ` + ROUND_RULE.basis : '', weaponId: o.pieceId || null, target: r.target, origin: r.origin, ...pace });
    st.fired += shotsOf(plan);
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
