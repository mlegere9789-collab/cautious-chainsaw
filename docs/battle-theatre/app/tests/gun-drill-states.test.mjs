// Node tests of the machine list of one gun detachment (src/anim3d/gun-drill-states.mjs; plan B.6.14.3 states 1-12; gate Q14.7). No browser, no GPU.
//   node --test docs/battle-theatre/app/tests/gun-drill-states.test.mjs
// The status of each state is derived from the structures it is given; none is a stored flag. The cases below hand it small structures and check what comes back.
import test from 'node:test'; import assert from 'node:assert/strict';
import { PLAN_DRILL_STATES, CYCLE_ORDER, MIN_STEP_MOTION, drillMachine } from '../src/anim3d/gun-drill-states.mjs';
import { GUN_STEPS } from '../src/anim3d/drill-tables.mjs';

const SEG = Object.fromEntries(['sponge', 'load', 'ram', 'point', 'ready', 'fire', 'run_up'].map(i => [i, i]));
const crewAll = { gun_crew_a: CYCLE_ORDER.slice(), gun_crew_b: CYCLE_ORDER.slice() };
const moving = Object.fromEntries(CYCLE_ORDER.map(i => [i, 5]));
const crewMoves = { gun_crew_a: { ...moving }, gun_crew_b: { ...moving } };
const base = (o = {}) => drillMachine({ crowdClipIds: ['gun_crew_a', 'gun_crew_b'], libraryClipIds: [], crewSegments: crewAll, crewMotion: crewMoves, variants: [], ...o });
const by = (m, n) => m.find(s => s.n === n);

test('the plan prints twelve states, numbered 1 to 12, with distinct names', () => {
  assert.equal(PLAN_DRILL_STATES.length, 12);
  assert.deepEqual(PLAN_DRILL_STATES.map(s => s.n), [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]);
  assert.equal(new Set(PLAN_DRILL_STATES.map(s => s.name)).size, 12);
});
test('the cycle order lists only steps that exist in the drill tables, in the table order', () => {
  const ids = GUN_STEPS.map(s => s.id);
  for (const c of CYCLE_ORDER) assert.ok(ids.includes(c), c);
  assert.deepEqual(CYCLE_ORDER.slice().sort((a, b) => ids.indexOf(a) - ids.indexOf(b)), CYCLE_ORDER.filter(c => ids.includes(c)).sort((a, b) => ids.indexOf(a) - ids.indexOf(b)));
});
test('segment states are driven only when every crew clip the crowd bakes has the step', () => {
  const m = base();
  for (const n of [2, 3, 4, 5, 6, 7, 9]) assert.equal(by(m, n).status, 'driven', 'state ' + n);
  const half = base({ crewSegments: { gun_crew_a: CYCLE_ORDER.slice(), gun_crew_b: CYCLE_ORDER.filter(x => x !== 'ram') } });
  assert.equal(by(half, 4).status, 'absent');
  assert.match(by(half, 4).reason, /gun_crew_b/);
  assert.equal(by(half, 3).status, 'driven');
});
test('with no crew clip in the crowd set no segment state is driven', () => {
  const m = base({ crowdClipIds: [] });
  for (const n of [2, 3, 4, 5, 6, 7, 9]) assert.equal(by(m, n).status, 'absent');
});
test('clip states: driven when the crowd plays them, library_only when only the library has them, absent otherwise', () => {
  const all = ['unlimber_trail_raise_gunner', 'unlimber_trail_raise_no5', 'limber_key_pintle'];
  assert.equal(by(base({ libraryClipIds: all }), 1).status, 'library_only');
  assert.equal(by(base({ crowdClipIds: ['gun_crew_a', 'gun_crew_b', ...all], libraryClipIds: all }), 1).status, 'driven');
  assert.equal(by(base({ libraryClipIds: all.slice(1) }), 1).status, 'absent');
  assert.equal(by(base(), 8).status, 'absent');
  assert.equal(by(base({ libraryClipIds: ['gun_recoil'] }), 8).status, 'library_only');
});
test('the canister variant is driven only when the product has the variant; the casualty / melee state is driven only when its clips are in the library', () => {
  assert.equal(by(base(), 10).status, 'absent');
  assert.equal(by(base({ variants: ['canister'] }), 10).status, 'driven');
  assert.equal(by(base({ variants: ['canister'], libraryClipIds: ['x'] }), 12).status, 'absent');
  const cl = PLAN_DRILL_STATES[11].element.ids; assert.equal(by(base({ crowdClipIds: ['gun_crew_a', 'gun_crew_b', ...cl], libraryClipIds: cl }), 12).status, 'driven');
  assert.equal(by(base({ libraryClipIds: cl }), 12).status, 'library_only');
});
test('the machine is deterministic and carries the plan names exactly', () => {
  assert.deepEqual(base(), base());
  assert.deepEqual(base().map(s => s.name), PLAN_DRILL_STATES.map(s => s.name));
});

// review of 9bbbe9bc: a step's name in a clip's segment list is not a motion (the segment list is built from the step table for every role, whether or not the role is posed in the step)
test('a cycle state is driven only when some crew clip of the crowd set changes pose in its step', () => {
  const still = { gun_crew_a: { ...moving, fire: 0 }, gun_crew_b: { ...moving, fire: MIN_STEP_MOTION / 2 } };
  const m = base({ crewMotion: still });
  assert.equal(by(m, 7).status, 'static');
  assert.match(by(m, 7).reason, /fire/);
  assert.equal(by(m, 6).status, 'driven');
  const one = base({ crewMotion: { gun_crew_a: { ...moving, fire: 0 }, gun_crew_b: { ...moving, fire: MIN_STEP_MOTION } } });
  assert.equal(by(one, 7).status, 'driven', 'one moving figure is enough: a step that only the gunner acts (fire) is still played');
});
test('without a motion measurement no cycle state is driven (the machine claims nothing it has not measured)', () => {
  const m = drillMachine({ crowdClipIds: ['gun_crew_a', 'gun_crew_b'], libraryClipIds: [], crewSegments: crewAll, variants: [] });
  for (const n of [2, 3, 4, 5, 6, 7, 9]) assert.notEqual(by(m, n).status, 'driven', 'state ' + n);
  assert.match(by(m, 2).reason, /motion/);
});
test('a motion that belongs to a clip the crowd does not play does not count', () => {
  const m = base({ crowdClipIds: ['gun_crew_a'], crewSegments: crewAll, crewMotion: { gun_crew_a: { ...moving, ram: 0 }, gun_crew_b: { ...moving } } });
  assert.equal(by(m, 4).status, 'static');
});
