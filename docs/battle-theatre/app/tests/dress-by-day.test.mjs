// DRESS BY SCENE DAY (DEC-DRESS-DAY-1): a figure wears the items its unit's kit record allows on the scene day, not the items of the unit's first day for ever.
// The 5th Michigan Cavalry (US.CAV.5MICH) has the Spencer valid from 1863-07-03 only (date_fallback inherit_default): on 2 July a man carries a carbine of the army's default, on 3 July a Spencer, and on no day an item the kit calls invalid.
//   node --test docs/battle-theatre/app/tests/dress-by-day.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { nodeWorld } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs';
import { buildCrowdData, dropWarm } from '../src/crowd/data.mjs';
import { instRows } from '../src/crowd/far-cloth.mjs';
import { Crowd } from '../src/crowd/crowd.mjs';
import { isoToMin, minOf } from '../src/clock.mjs';

const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T);
const L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, L), F = L.figures;
const UID = 'us-cav-3d-custer-5mi', ui = L.units.findIndex(u => u.id === UID), own = world.units[ui];
const D = await buildCrowdData({ layer: L, world, sliceMs: 1e9 });
const weaponOf = i => D.sys.table.list[D.inst[i * 4] & 0xffff].weapon;
const ids = [...Array(own.count).keys()].map(j => own.first + j);
const kitWeapon = kit => kit.units['US.CAV.5MICH'].fields.weapon.allowed;
const DEFAULT_CARBINES = new Set(F.kit.defaults['default.union.cavalry'].fields.weapon.allowed.map(e => e.item));

test('the kit: the 5th Michigan Spencer is valid from 3 July only, with the army default before it', () => {
  const sp = kitWeapon(F.kit).find(e => e.item === 'spencer_repeater'); assert.equal(sp.valid_from, '1863-07-03'); assert.equal(F.kit.units['US.CAV.5MICH'].fields.weapon.date_fallback, 'inherit_default');
  assert.equal(F.kit.units['US.CAV.5MICH'].presence.status, 'present_at_gettysburg');
});
test('dressDates: the dates after the first scene day on which the kit changes what a unit may wear (and none where it does not)', () => {
  assert.equal(F.dateFor(UID, null), '1863-07-02'); assert.deepEqual(F.dressDates(UID), ['1863-07-03']);
  assert.deepEqual(D.dress.units.find(u => u.unitId === UID).states.map(s => s.date), ['1863-07-03']);
  assert.deepEqual(D.dress.dates, ['1863-07-03', '1863-07-04'], 'the pack used as cover (only_on 3 July) of three regiments flips on 3 and 4 July');
  assert.equal(F.dressDates('no-such-unit').length, 0);
});
test('2 July: every armed 5th Michigan figure carries a carbine of the army default (the Spencer is not yet valid); 3 July: the Spencer; back on 2 July: the carbine again (a pure function of the date)', () => {
  D.dress.apply('1863-07-02'); const w2 = ids.map(weaponOf), t2 = D.inst.slice(own.first * 4, (own.first + own.count) * 4);
  assert.ok(w2.filter(Boolean).length >= 300, 'armed men drawn'); for (const w of w2) if (w) { assert.notEqual(w, 'spencer_repeater'); assert.ok(DEFAULT_CARBINES.has(w), w + ' is a default carbine'); }
  D.dress.apply('1863-07-03'); const w3 = ids.map(weaponOf); for (const w of w3) if (w) assert.equal(w, 'spencer_repeater');
  assert.equal(w3.filter(Boolean).length, w2.filter(Boolean).length, 'the same men are armed on both days (one figure per soldier, no figure added or dropped)');
  D.dress.apply('1863-07-04'); assert.deepEqual(ids.map(weaponOf).filter(Boolean).every(w => w === 'spencer_repeater'), true, 'the Spencer stays valid after 3 July');
  D.dress.apply('1863-07-02'); assert.deepEqual([...D.inst.slice(own.first * 4, (own.first + own.count) * 4)], [...t2], 'returning to 2 July restores the identical records');
});
test('no item on either day is one the kit calls invalid that day: the day record equals the manifest of the day, and its items are valid by valid_from / valid_to / only_on', () => {
  for (const [date, spencerOk] of [['1863-07-02', false], ['1863-07-03', true]]) {
    D.dress.apply(date); let armed = 0;
    for (let j = 0; j < own.count; j++) {
      const m = F.manifest(UID, j, date === F.dateFor(UID, null) ? null : isoToMin(date)), it = m.fields.weapon && m.fields.weapon.items[0]; if (!it || it === 'weapon_none_officer_no_long_arm') continue; armed++;
      const e = kitWeapon(F.kit).find(x => x.item === it); if (e) { assert.ok(!e.valid_from || date >= e.valid_from, `${it} valid_from on ${date}`); assert.ok(!e.valid_to || date <= e.valid_to); }
      else assert.ok(DEFAULT_CARBINES.has(it) && !spencerOk, `${it} on ${date} is a default carbine`);
      assert.equal(weaponOf(own.first + j), it, `figure ${j} on ${date} wears its manifest's weapon`);
    }
    assert.ok(armed > 250);
  }
});
test('one record per figure, no capping: the table size, the variant table and every other unit are untouched by a change of day', () => {
  D.dress.apply('1863-07-02'); const a = D.inst.slice(), nV = D.nVariants; D.dress.apply('1863-07-03'); const b = D.inst.slice(); assert.equal(b.length, world.count * 4); assert.equal(D.nVariants, nV);
  const touched = new Set(); for (const u of D.dress.units) for (let i = u.first; i < u.first + u.n; i++) touched.add(i);
  for (let i = 0; i < world.count; i++) if (!touched.has(i)) for (let q = 0; q < 4; q++) assert.equal(a[i * 4 + q], b[i * 4 + q]);
  for (let i = 0; i < world.count; i++) assert.ok((b[i * 4] & 0xffff) < nV, 'every record names a variant of the table the GPU was given');
  assert.equal(D.dress.bearerChanged, 0, 'the far cloth bearer list does not change with the day');
  D.dress.apply('1863-07-02');
});
test('determinism: the same seed gives the same dress on every day (a second build from nothing)', async () => {
  const snap = date => { D.dress.apply(date); return [...D.inst.slice(own.first * 4, (own.first + own.count) * 4)]; }, s2 = snap('1863-07-02'), s3 = snap('1863-07-03');
  dropWarm(); const E = await buildCrowdData({ layer: L, world, sliceMs: 1e9 }); assert.notEqual(E, D);
  E.dress.apply('1863-07-02'); assert.deepEqual([...E.inst.slice(own.first * 4, (own.first + own.count) * 4)], s2); E.dress.apply('1863-07-03'); assert.deepEqual([...E.inst.slice(own.first * 4, (own.first + own.count) * 4)], s3);
  assert.deepEqual(E.varInfo, D.varInfo); assert.equal(E.nVariants, D.nVariants);
});
test('the shell: crossing midnight into 3 July re-dresses and reports the rows to upload; the same day again changes nothing', () => {
  const E = D, calls = [], self = { D: E, be: { updateInst: r => calls.push(r) }, stats: {}, dressDate: undefined }, run = t => Crowd.prototype._dress.call(self, t);
  E.dress.apply('1863-07-02'); run(minOf(7, 2, 23, 59)); assert.equal(calls.length, 0, 'the first day of the unit is the base table'); run(minOf(7, 2, 23, 59) + 0.5); assert.equal(calls.length, 0);
  run(minOf(7, 3, 0, 1)); assert.equal(calls.length, 1); assert.ok(calls[0].some(([f, n]) => f === own.first && n === own.count)); assert.equal(self.stats.dressDate, '1863-07-03');
  run(minOf(7, 3, 20)); assert.equal(calls.length, 1); run(minOf(7, 2, 12)); assert.equal(calls.length, 2, 'scrubbing back restores the 2 July dress'); assert.ok(ids.map(weaponOf).filter(Boolean).every(w => w !== 'spencer_repeater'));
  run(minOf(7, 2, 12)); assert.equal(calls.length, 2);
});
test('instRows: the ranges that changed map to whole texture rows, merged, padded, with the same words', () => {
  const inst = Uint32Array.from({ length: 4 * 10000 }, (_, i) => i + 1), r = instRows(inst, [[5000, 10], [4100, 5], [9990, 10]]), one = instRows(inst, [[0, 1]]);
  assert.deepEqual(r.map(([a, b]) => [a, b]), [[1, 3]]); assert.equal(r[0][2].length, 4096 * 2 * 4); assert.deepEqual(one.map(([a, b]) => [a, b]), [[0, 1]]); assert.equal(one[0][2].length, 4096 * 4);
  assert.equal(r[0][2][0], inst[4096 * 4]); assert.equal(r[0][2][(10000 - 4096) * 4], 0, 'padded after the last figure'); assert.equal(r[0][2][(10000 - 4096) * 4 - 1], inst[4 * 10000 - 1]);
});
