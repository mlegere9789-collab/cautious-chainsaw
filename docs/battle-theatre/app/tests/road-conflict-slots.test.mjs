// DEC-RECON-Q06-1: the fighting position of a unit does not depend on the road a scenario chooses for it or for a unit that stands beside it.
// Gate Q06.1 compares the last leg of a unit's chain under every scenario of S* with the unit's fighting position (layer.slotOf, the starting views). Until this rule the facing of a group at its place
// followed the road of the group's first unit (placement.mjs planTracks), so a road conflict that moved that unit's road turned the whole group (and the separation of the groups that cross it), and every
// unit of the group stood elsewhere: 15 units failed Q06.1 (the cavalry of Chambliss and Fitz Lee at the East Cavalry Field by 280 to 365 m, four batteries of the First Virginia Artillery, one of the Eleventh Corps).
//   node --test docs/battle-theatre/app/tests/road-conflict-slots.test.mjs      (builds the layer once and plans each reading: about 3 minutes)
import test from 'node:test'; import assert from 'node:assert/strict';
import { buildProduct } from '../../../../tools/bt/gates/q456_lib.mjs';

const P = await buildProduct({ stage: false }), L = P.layer, base = L.plansFor({});
const slots = plans => new Map([...plans].map(([id, p]) => [id, JSON.stringify((p.stops || []).map(s => [s.po, s.slot.lng, s.slot.lat, s.headingDeg]))]));
const baseSlots = slots(base);
const differing = plans => { const s = slots(plans); return [...baseSlots].filter(([id, k]) => s.get(id) !== k).map(([id]) => id); };
const readings = [].concat(...L.roadConflicts.map(rc => rc.readings.filter(r => r.key !== rc.start).map(r => [rc.id, r.key])));

test('every reading of every road conflict, chosen alone: no unit has another fighting position than on the starting views', () => {
  assert.ok(readings.length >= 7, 'the road conflicts of the layer: ' + readings.length);
  for (const [cid, key] of readings) {
    const bad = differing(L.plansFor({ choices: { [cid]: key }, optionText: {} }));
    assert.deepEqual(bad, [], `${cid}=${key} moves the fighting position of ${bad.slice(0, 5).join(', ')}${bad.length > 5 ? ' (+' + (bad.length - 5) + ')' : ''}`);
  }
});

test('the joint choice that failed the gate (Fitz Lee\'s flight on the Harrisburg road with the starting views of the rest) and one choice of every conflict at once', () => {
  assert.deepEqual(differing(L.plansFor({ choices: { 'CF-ROAD-STUART-FLEE': 'harrisburg-road' }, optionText: {} })), []);
  const all = {}; for (const rc of L.roadConflicts) all[rc.id] = rc.readings.find(r => r.key !== rc.start).key;
  assert.deepEqual(differing(L.plansFor({ choices: all, optionText: {} })), []);
});

test('NEGATIVE CONTROL: without the rule (the facing read from the chosen road) the same choice moves the units of the East Cavalry Field, as the gate found', () => {
  const sel = [['CF-ROAD-STUART-FLEE', 'harrisburg-road']];
  const bad = differing(L.plansVariant(sel, { headed: false }));
  for (const id of ['cs-cav-flee-1va', 'cs-cav-chambliss-10va', 'cs-cav-chambliss-2nc']) assert.ok(bad.includes(id), id + ' moves without the rule');
  assert.deepEqual(differing(L.plansVariant(sel, { headed: true })).filter(id => L.roadConflicts.some(r => (r.units || []).includes(id))), [], 'with the rule no unit of a conflict moves');
});

test('the roads themselves still follow the chosen reading (the rule fixes the facing, not the road)', () => {
  const alt = L.plansFor({ choices: { 'CF-ROAD-STUART-FLEE': 'harrisburg-road' }, optionText: {} });
  assert.equal(base.get('cs-cav-flee-1va').road, 'York Pike'); assert.equal(alt.get('cs-cav-flee-1va').road, 'Harrisburg Road');
  assert.notEqual(JSON.stringify(base.get('cs-cav-flee-1va').start), JSON.stringify(alt.get('cs-cav-flee-1va').start), 'the entry is on the other road');
});
