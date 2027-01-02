// R22 phase B (DEC-R22-EPILOGUE-KIT-1): the JS port of the kit handles the epilogue units (army 'civilian', no officers' default, the presence status of the dedication); the scene's dress classes name kit units that exist;
// the export of the drawn figures carries the epilogue units dated 1863-11-19, one figure to a person.
//   node --test docs/battle-theatre/app/tests/epilogue-kit.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { Kit, manifestFor } from '../src/history/manifest.mjs'; import { epilogueUnits } from '../tools/export-figures.mjs'; import { composition } from '../src/epilogue-scene.mjs'; import { validateScene } from '../src/epilogue-scene.mjs';
const BT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..'), J = (...f) => JSON.parse(fs.readFileSync(path.join(BT, ...f), 'utf8'));
const S = J('app', 'data', 'epilogue-scene.json'), ek = J('kit', 'epilogue_kit.json');
const kit = new Kit({ specs: J('kit', 'kit_specs.json'), weapons: J('kit', 'weapons.json'), artillery: J('kit', 'artillery_batteries.json'), cavalry: J('kit', 'cavalry_units.json'), epilogue: ek });
const RANKS = ['private', 'corporal', 'sergeant', 'first sergeant', 'lieutenant', 'captain', 'field officer', 'general'];
test('every dress class of the scene names a kit unit of the epilogue kit, and the scene validates', () => {
  assert.deepEqual(validateScene(S), []);
  for (const d of S.dress_classes) assert.ok(ek.units[d.kit_unit], d.id + ' -> ' + d.kit_unit);
  assert.deepEqual(S.dress_classes.map(d => d.kit_unit).sort(), Object.keys(ek.units).sort());
  const bad = JSON.parse(JSON.stringify(S)); delete bad.dress_classes[0].kit_unit; assert.ok(validateScene(bad).some(m => /no kit unit/.test(m)), 'a class without a kit unit is caught');
});
test('a manifest of every epilogue unit, every rank, on both days; refused on a day of the battle; civilians carry no army item', () => {
  for (const uid of Object.keys(ek.units)) {
    for (const date of ['1863-11-18', '1863-11-19']) for (const rank of RANKS) {
      const m = manifestFor(kit, { soldierId: uid + ':0001', unitId: uid, seed: 1863, date, rank }); assert.equal(m.unit, uid); assert.equal(m.date, date); assert.ok(m.fields.coat || m.fields.headgear);
      if (ek.units[uid].army === 'civilian') for (const f of Object.values(m.fields)) for (const i of f.items) assert.notEqual(kit.cat(i).army === 'union' || kit.cat(i).army === 'confederate', true, `${uid} ${i}`);
    }
    for (const date of ['1863-07-02', '1863-11-17', '1863-11-20']) assert.throws(() => manifestFor(kit, { soldierId: uid + ':0001', unitId: uid, seed: 1863, date }), /no soldier may be generated/);
  }
});
test('the export carries the epilogue units dated 1863-11-19, one figure to a person at the largest crowd, none for a group without a count', () => {
  const us = epilogueUnits(); assert.ok(us.length >= 6);
  for (const u of us) { assert.equal(u.date, '1863-11-19'); assert.equal(u.earliest_iso, '1863-11-19T09:00'); assert.equal(u.epilogue, true); assert.ok(u.digest && u.figures > 0); assert.equal(u.figures, Math.max(...Object.values(u.figures_by_crowd_option))); }
  const big = Math.max(...S.scenarios.crowd.options.map(o => o.value)), total = composition(S, big).reduce((a, r) => a + r.count, 0) + S.actors.length;
  assert.equal(us.reduce((a, u) => a + u.figures_by_crowd_option[big], 0), total, 'the figures of the units sum to the crowd figure plus the platform party: nobody dropped, nobody added');
  assert.ok(!us.some(u => u.id === 'EPI.MARSHAL'), 'the marshals have no count in the record and are not drawn (EG-0998): no record');
});
