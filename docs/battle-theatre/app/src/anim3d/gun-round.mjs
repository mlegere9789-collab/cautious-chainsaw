// The ROUND a detachment loads, chosen by the range to the target (plan B.6.14.3 state 10 "Canister variant"; gate Q14.3 / Q14.7). Pure functions, no clock, no randomness.
//
// The rule is the Instruction for Field Artillery's own (1863, Part I Art. III, drill/drill_artillery.json ART-FA-101, printed page 43: "canister should begin at 350 yards"; solid shot is used from 350 yd upward;
// "double charges of canister may be used at 150 or 160 yards"; spherical case "should not be used inside 500 yd"; ART-FA-100: two solid shot or three canisters a minute) and the range tables the product already holds
// (anim3d/ballistics.mjs RANGE_TABLE_YD: the printed ranges of the Instruction, p. 43-44, and Gibbon's appendix). Inside 350 yd the round is canister (double canister inside the scenario's figure: 150 or 160 yd in the manual, about 100 in the plan); from 350 to 500 yd solid shot;
// beyond 500 yd spherical case while the case table reaches, then shell while the shell table reaches, then solid shot to the top of the shot table; beyond the top of every printed table there is NO round and no
// target (nothing is invented where the table is silent: `gunImpact` returns null there too).
//
// What is documented and what is not. The bands are documented (a manual, the primary source). WHICH piece fires WHICH round AT WHICH minute is not recorded for any battery in the product (no per-shot targets exist in any
// source the repository holds, except the few documented episodes: Bigelow at Trostle's, Cushing's double canister on 3 July). The TARGET is therefore the nearest enemy unit in the scene (the stage's own unit positions), a
// plausible-procedural reading, and the round that follows from it is INFERRED: every product element that carries it is marked tier `inferred` (the FirePlan's tier and `round_basis`, the unit card, the effects' tier).
import { RANGE_TABLE_YD } from './ballistics.mjs';

export const YD = 0.9144;
// THE SOURCE CONFLICT OF DOUBLE CANISTER (review of 18d9e829; Law cl. 3/6: carried as a selectable scenario value, never silently resolved). The Instruction for Field Artillery prints it as an EMERGENCY use at "150 or 160 yards"
// (ART-FA-101); the plan (p. 80, state 10; kit/weapons.json ammunition_choice) prints "about 100 yd" (Cushing on 3 July, a lead source). The scenario panel lists it as CF-GUN-DOUBLE-CANISTER (app/data/gun-conflicts.json) with the
// plan's value as `recommended` (PENDING OWNER, the convention of every carried conflict: the key an unset choice means) and each printed value under its own key. No default is chosen by the code or by this record.
export const DOUBLE_CANISTER_ID = 'CF-GUN-DOUBLE-CANISTER';
export const DOUBLE_CANISTER_VIEWS = {
  recommended: { yd: 100, label: 'PDF recommended, pending owner: about 100 yd (plan B.6.14.3 state 10)' },
  opt0: { yd: 150, label: 'Instruction for Field Artillery (ART-FA-101): 150 yd' },
  opt1: { yd: 160, label: 'Instruction for Field Artillery (ART-FA-101): 160 yd' },
  opt2: { yd: 100, label: 'Plan v2 (state 10), Cushing on 3 July: about 100 yd' },
};
export const doubleCanisterYd = choice => (DOUBLE_CANISTER_VIEWS[choice] || DOUBLE_CANISTER_VIEWS.recommended).yd;
// Every band carries its own source and tier (review of bc1c97fb: "every band source-cited"). `figure` is what a manual PRINTS; `use` is what the product does with it. A band whose limit no manual prints is plausible-procedural, and says so.
export const BAND_SRC = {
  double_canister: { src: ['ART-FA-101'], tier: 'inferred', figure: '150', note: 'ART-FA-101: "In emergencies, double charges of canister may be used at 150 or 160 yards, with a single cartridge": the figure is printed, the manual makes it an emergency use. The plan (p. 80, state 10) prints "about 100 yd": a SOURCE CONFLICT (the kit carries it, kit/weapons.json ammunition_choice) whose default view is the owner\'s (PENDING OWNER); it is a selectable scenario value (CF-GUN-DOUBLE-CANISTER) and the product starts on the plan\'s value, pending the owner.' },
  canister: { src: ['ART-FA-101', 'ART-FA-100'], tier: 'inferred', figure: '350', note: 'ART-FA-101: "the use of canister should begin at 350 yards, and the rapidity of the fire increase as the range diminishes"; ART-FA-100: three canisters a minute.' },
  shot_350_500: { src: ['ART-FA-101'], tier: 'inferred', figure: '350 to 500', note: 'ART-FA-101: "Solid shot should be used from 350 yards upwards"; spherical case "ought not, as a general rule, to be used for a less range than 500 yards".' },
  case: { src: ['ART-FA-101', 'ART-GB-22'], tier: 'inferred', figure: '500 to 800 (12-pdr)', note: 'ART-FA-101: case not inside 500 yd; ART-GB-22 (Gibbon): "12-pound schrapnell are effective up to 800 yards". The choice of case over shot or shell in this band is not printed: inferred. For a piece that is no 12-pounder no effective limit is printed: the band runs to the top of its case table, plausible-procedural.' },
  shell: { src: [], tier: 'plausible-procedural', figure: 'none', note: 'No manual read prints which of shell or solid shot a piece loads beyond the effective range of its case: shell to the top of its table, plausible-procedural (register gap).' },
  shot_far: { src: ['ART-FA-101'], tier: 'plausible-procedural', figure: 'none', note: 'ART-FA-101 prints no upper limit for solid shot ("from 350 yards upwards"); the top of the shot table is the product\'s limit (nothing beyond a printed table is invented).' },
};
export const ROUND_RULE = {
  canister_inside_yd: 350, double_canister_inside_yd: 150, solid_shot_to_yd: 500, case_effective_to_yd_12pdr: 800,
  src: ['ART-FA-101', 'ART-FA-100', 'ART-GB-22'], tier: 'inferred',
  plan_double_canister_yd: 100,
  basis: 'Instruction for Field Artillery Part I Art. III (ART-FA-101): canister begins at 350 yd, solid shot from 350 yd upward, double canister may be used in emergencies at 150 or 160 yd (the plan prints about 100: a conflict, PENDING OWNER), spherical case not inside 500 yd; case to 800 yd for a 12-pounder (Gibbon, ART-GB-22), then shell and solid shot to the top of the printed tables (no source for that order: plausible-procedural). The nearest enemy unit in the scene is the target (no per-shot target is documented): inferred.',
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
export function chooseRound(rangeYd, pieceId, opts) {
  const R = ROUND_RULE, out = { round: null, band: null, band_id: null, tier: R.tier, src: R.src };
  if (!(rangeYd >= 0) || !isFinite(rangeYd)) return out;
  const take = (round, id, band) => { out.round = round; out.band_id = id; out.band = band; out.tier = BAND_SRC[id].tier; out.src = BAND_SRC[id].src; return out; };
  const dbl = opts && opts.doubleInsideYd != null ? opts.doubleInsideYd : DOUBLE_CANISTER_VIEWS.recommended.yd;                  // the scenario's view of the conflict (CF-GUN-DOUBLE-CANISTER)
  if (rangeYd < dbl) return take('double_canister', 'double_canister', `double canister inside ${dbl} yd (an emergency use; source conflict, selectable)`);
  if (rangeYd <= R.canister_inside_yd) return take('canister', 'canister', 'canister inside 350 yd');
  if (!pieceId || !RANGE_TABLE_YD[pieceId]) return out;             // no printed table for this piece: no round beyond the canister bands, no impact
  const shotTop = tableTopYd(pieceId, 'shot'), caseTop = tableTopYd(pieceId, 'case'), shellTop = tableTopYd(pieceId, 'shell');
  if (rangeYd <= R.solid_shot_to_yd) return shotTop && rangeYd <= shotTop ? take('shot', 'shot_350_500', 'solid shot from 350 yd (case not inside 500)') : out;
  const twelve = /12pdr/.test(pieceId), caseTo = twelve ? Math.min(caseTop, R.case_effective_to_yd_12pdr) : caseTop;      // Gibbon: a 12-pounder's case is effective to 800 yd (ART-GB-22); no figure for another piece
  if (caseTo && rangeYd <= caseTo) { take('case', 'case', 'spherical case beyond 500 yd'); if (!twelve) out.tier = 'plausible-procedural'; return out; }
  if (shellTop && rangeYd <= shellTop) return take('shell', 'shell', 'shell beyond the effective range of case, to the top of its table');
  if (shotTop && rangeYd <= shotTop) return take('shot', 'shot_far', 'solid shot to the top of the shot table');
  return out;
}
// the cycle of a round: canister's faster cycle or the base cycle the caller passes
export const cycleFor = (round, base) => isCanister(round) ? CANISTER_CYCLE : base;
