// The MACHINE LIST of the states of one gun detachment (plan B.6.14.3, pp. 79-80: "Animation state machine for one gun detachment", states 1 to 12; gate Q14.7).
//
// The plan prints twelve states (the notes' list of ten, plus the prolonge retire and casualty / melee rows of the same table). This module is the product's own statement of which element of the
// product plays each of them, so that the gate can compare the plan with what the product does instead of with a claim:
//   * `segment`   a step of the crew's gun cycle (drill-tables.mjs GUN_STEPS; clips-artillery.mjs gives every role's clip these steps in this order and loops them);
//   * `clips`     the clips of the clip library that act the state (clips-g9.mjs, library.mjs);
//   * `variant`   a variant of the crew cycle: the canister slice of a piece's service (crowd/gun-slices.mjs: the round follows the range to the nearest enemy unit by the manual's bands, with a faster cycle; the gate's node child finds it by running the slice builder);
//   * `none`      no element.
// `drillMachine(ctx)` DERIVES the status from the real structures it is given (the crowd's clip set, the library's clip ids, the segments of each crew clip), never from a flag written here:
//   driven        every element is played by the crowd driver (the clip set the crowd bakes; for a cycle step: the step is in the segments of every crew role clip AND at least one crew clip of the crowd set changes pose in it);
//   static        the step is a time slot of the crew clips (the segment list is built from the step table for every role) but no crew figure changes pose in it: nothing is acted;
//   library_only  the clips exist in the clip library but the crowd driver does not play them (nothing starts them at the documented time);
//   absent        no element in the product.
// The names of the states are exactly the plan's. The manual items (`src`) are the Instruction for Field Artillery items (drill_artillery.json) that print the action; the plan's own tier of each state is
// kept as printed (the notes' states are inferred, casualty / melee documented; the melee swing and the figures' falls are the clips of state 12, the unlimber and prolonge clips are played in windows of the drill, crowd/anim.mjs and unit-anim.mjs _guns), and the timing of the states is inferred (the plan says so; the manuals print motion counts for sponge and ram only).
import { GUN_STEPS } from './drill-tables.mjs';

const step = id => GUN_STEPS.find(s => s.id === id);
const seg = (id) => ({ kind: 'segment', id, src: step(id).src, tier: step(id).tier });

export const PLAN_DRILL_STATES = [
  { n: 1, name: 'Unlimber / run in', element: { kind: 'clips', ids: ['unlimber_trail_raise_gunner', 'unlimber_trail_raise_no5', 'limber_key_pintle'], src: ['ART-FA-70', 'ART-FA-71', 'ART-FA-73'] }, plan_tier: 'inferred' },
  { n: 2, name: 'Sponge (and worm)', element: seg('sponge'), plan_tier: 'inferred' },
  { n: 3, name: 'Load (carry round)', element: seg('load'), plan_tier: 'inferred' },
  { n: 4, name: 'Ram', element: seg('ram'), plan_tier: 'inferred' },
  { n: 5, name: 'Aim and trail shift', element: seg('point'), plan_tier: 'inferred' },
  { n: 6, name: 'Prime', element: seg('ready'), plan_tier: 'inferred' },
  { n: 7, name: 'Fire', element: seg('fire'), plan_tier: 'inferred' },
  { n: 8, name: 'Recoil roll-back', element: { kind: 'clips', ids: ['gun_recoil'], src: ['ART-FA-14'] }, plan_tier: 'inferred' },
  { n: 9, name: 'Run-up', element: seg('run_up'), plan_tier: 'inferred' },
  { n: 10, name: 'Canister variant', element: { kind: 'variant', id: 'canister', src: ['ART-FA-100', 'ART-FA-101'] }, plan_tier: 'inferred' },
  { n: 11, name: 'Prolonge retire', element: { kind: 'clips', ids: ['prolonge_uncoil_no5', 'prolonge_toggle_gunner'], src: ['ART-FA-90', 'ART-FA-93'] }, plan_tier: 'inferred' },
  { n: 12, name: 'Casualty / melee', element: { kind: 'clips', ids: ['clubbed_musket', 'fall_back', 'fall_front', 'fall_side_left', 'fall_side_right', 'fall_knee_first', 'fall_spin', 'fall_clutch_wound', 'fall_drop_rifle'], src: [] }, plan_tier: 'documented' },
];
// the order in which the cycle steps follow one another in the crew loop, and the plan state each step is (the plan: "run the piece back up ... resume at state 2")
export const CYCLE_ORDER = ['sponge', 'load', 'ram', 'point', 'ready', 'fire', 'run_up'];
// the least change of one pose channel (degrees of a joint, metres of a body offset) over a step for a figure to count as acting in it: a hold, a rounding or a smoothing residue is under it; the lightest authored act (the gunner's lanyard pull) is over it
export const MIN_STEP_MOTION = 0.5;

// ctx: { crowdClipIds: Set|Array (the clips the crowd driver bakes and plays), libraryClipIds: Set|Array (every clip of the library),
//        crewSegments: { clipId: [segment ids in order] } (the segments of each gun_crew_* clip), variants: Array (crew cycle variants the product has: crowd/gun-slices.mjs gunRoundVariants()),
//        crewMotion: { clipId: { segment id: largest change of any pose channel of the clip's evaluated pose inside the segment } } (measured from the clip itself by the caller) }
export function drillMachine(ctx) {
  const crowd = new Set(ctx.crowdClipIds || []), lib = new Set(ctx.libraryClipIds || []), crew = ctx.crewSegments || {}, variants = new Set(ctx.variants || []);
  const crewIds = Object.keys(crew).filter(k => crowd.has(k));
  return PLAN_DRILL_STATES.map(s => {
    const e = s.element; let status = 'absent', reason = '', ids = [];
    if (e.kind === 'segment') {
      ids = crewIds;
      const have = crewIds.filter(c => (crew[c] || []).includes(e.id));
      const motion = ctx.crewMotion || null;
      const acts = motion ? crewIds.filter(c => ((motion[c] || {})[e.id] || 0) >= MIN_STEP_MOTION) : [];
      if (!crewIds.length) reason = 'no gun crew clip is in the crowd clip set';
      else if (have.length !== crewIds.length) reason = `the step ${e.id} is missing from the crew clip(s) ${crewIds.filter(c => !(crew[c] || []).includes(e.id)).join(', ')}`;
      else if (!motion) reason = `no pose motion was measured for the crew clips: the step ${e.id} is only a name in their segment lists`;
      else if (!acts.length) { status = 'static'; reason = `no crew clip changes pose in the step ${e.id} (largest change ${Math.max(0, ...crewIds.map(c => (motion[c] || {})[e.id] || 0)).toFixed(2)}, least that counts ${MIN_STEP_MOTION})`; }
      else status = 'driven';
    } else if (e.kind === 'clips') {
      ids = e.ids;
      if (e.ids.every(i => crowd.has(i))) status = 'driven';
      else if (e.ids.every(i => lib.has(i))) { status = 'library_only'; reason = `the clip(s) ${e.ids.join(', ')} exist in the clip library; the crowd driver does not play them (it bakes no such clip and nothing starts them at a documented time)`; }
      else reason = `the clip(s) ${e.ids.filter(i => !lib.has(i)).join(', ')} are not in the clip library`;
    } else if (e.kind === 'variant') {
      if (variants.has(e.id)) status = 'driven';
      else reason = 'the product has no such variant: no slice of a piece\'s service chooses canister by range with a faster cycle (crowd/gun-slices.mjs gunRoundVariants finds none)';
    } else reason = 'no element of the product plays this state';
    return { n: s.n, name: s.name, plan_tier: s.plan_tier, element: e, status, reason, clip_ids: ids, src: e.src || [] };
  });
}
