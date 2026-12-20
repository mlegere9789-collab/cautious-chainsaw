// The ROUND a detachment loads, chosen by the range to the target (plan B.6.14.3 state 10 "Canister variant"; gate Q14.3 / Q14.7). Pure functions, no clock, no randomness.
//
// The rule is the Instruction for Field Artillery's own (1863, Part I Art. III, drill/drill_artillery.json ART-FA-101, printed page 43: "canister should begin at 350 yards"; solid shot is used from 350 yd upward;
// "double charges of canister may be used at 150 or 160 yards"; spherical case "should not be used inside 500 yd"; ART-FA-100: two solid shot or three canisters a minute) and the range tables the product already holds
// (anim3d/ballistics.mjs RANGE_TABLE_YD: the printed ranges of the Instruction, p. 43-44, and Gibbon's appendix). Inside 350 yd the round is canister (double canister inside 150 yd); from 350 to 500 yd solid shot;
// beyond 500 yd spherical case while the case table reaches, then shell while the shell table reaches, then solid shot to the top of the shot table; beyond the top of every printed table there is NO round and no
// target (nothing is invented where the table is silent: `gunImpact` returns null there too).
//
// What is documented and what is not. The bands are documented (a manual, the primary source). WHICH piece fires WHICH round AT WHICH minute is not recorded for any battery in the product (no per-shot targets exist in any
// source the repository holds, except the few documented episodes: Bigelow at Trostle's, Cushing's double canister on 3 July). The TARGET is therefore the nearest enemy unit in the scene (the stage's own unit positions), a
// plausible-procedural reading, and the round that follows from it is INFERRED: every product element that carries it is marked tier `inferred` (the FirePlan's tier and `round_basis`, the unit card, the effects' tier).
import { RANGE_TABLE_YD } from './ballistics.mjs';

export const YD = 0.9144;
export const ROUND_RULE = {
  canister_inside_yd: 350, double_canister_inside_yd: 150, solid_shot_to_yd: 500,
  src: ['ART-FA-101', 'ART-FA-100', 'ART-GB-22'], tier: 'inferred',
  basis: 'Instruction for Field Artillery Part I Art. III (ART-FA-101): canister begins at 350 yd, solid shot from 350 yd upward, double canister may be used at 150 or 160 yd, spherical case not inside 500 yd; ranges beyond 500 yd by the printed range tables (the case, shell and shot tables of anim3d/ballistics.mjs). The nearest enemy unit in the scene is the target (no per-shot target is documented): inferred.',
};
// canister is served faster: no fuze is cut and the manual's planning figure is three canisters a minute against two solid shot (ART-FA-100). The 21 s floor keeps every interval of one gun above 20 s (3 a minute) with the pace spread and jitter below.
export const CANISTER_CYCLE = { min: 21, max: 30, basis: 'ART-FA-100: with sufficient deliberation for pointing, three canisters per minute against two solid shot (a 20 s cycle against a 30 s one); no fuze is cut for canister (plan state 10); the upper end is the base cycle\'s lower end. Inferred.' };
export const CANISTER_PACE = { paceSpread: 0.02, jitterFrac: 0.05, floorS: 20.001 };
// the hand-to-hand distance: the centre of an enemy unit this close to a piece is on top of it (a formation is tens of metres deep); plausible-procedural, no source prints a figure
export const OVERRUN_M = 30;

// top of the printed table of a round for a piece (yards), or 0 when the piece has no table for it
export function tableTopYd(pieceId, round) { const T = RANGE_TABLE_YD[pieceId], tab = T && T[round]; return tab && tab.length ? Math.max(...tab.map(r => r[1])) : 0; }
export const isCanister = r => r === 'canister' || r === 'double_canister';

// the round for a range in yards. pieceId: a key of RANGE_TABLE_YD, or null when the piece has no printed table (the canister bands need none; beyond them there is no table, so no round).
export function chooseRound(rangeYd, pieceId) {
  const R = ROUND_RULE, out = { round: null, band: null, tier: R.tier, src: R.src };
  if (!(rangeYd >= 0) || !isFinite(rangeYd)) return out;
  if (rangeYd < R.double_canister_inside_yd) { out.round = 'double_canister'; out.band = 'double canister inside 150 yd'; return out; }
  if (rangeYd <= R.canister_inside_yd) { out.round = 'canister'; out.band = 'canister inside 350 yd'; return out; }
  if (!pieceId || !RANGE_TABLE_YD[pieceId]) return out;             // no printed table for this piece: no round beyond the canister bands, no impact
  const shotTop = tableTopYd(pieceId, 'shot'), caseTop = tableTopYd(pieceId, 'case'), shellTop = tableTopYd(pieceId, 'shell');
  if (rangeYd <= R.solid_shot_to_yd) { if (shotTop && rangeYd <= shotTop) { out.round = 'shot'; out.band = 'solid shot from 350 yd (case not inside 500 yd)'; } return out; }
  if (caseTop && rangeYd <= caseTop) { out.round = 'case'; out.band = 'spherical case beyond 500 yd'; }
  else if (shellTop && rangeYd <= shellTop) { out.round = 'shell'; out.band = 'shell beyond the case table'; }
  else if (shotTop && rangeYd <= shotTop) { out.round = 'shot'; out.band = 'solid shot beyond the case and shell tables'; }
  return out;
}
// the cycle of a round: canister's faster cycle or the base cycle the caller passes
export const cycleFor = (round, base) => isCanister(round) ? CANISTER_CYCLE : base;
