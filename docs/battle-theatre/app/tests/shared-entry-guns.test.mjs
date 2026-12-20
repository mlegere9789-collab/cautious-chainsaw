// Node tests (no browser): a printed entry that stands for ONE consolidated battery is one figure, not one per roster unit.
// Hunt prints "Ricketts' (F and G, First Pennsylvania, six 3-inch)" once; the roster has a unit for F and one for G; the verified table carries the entry with `shared_with`; the layer shares the entry's
// guns between the members (even, remainder to the first: plausible-procedural, marked) and the members together draw the entry's figure, never a copy each.
//   node --test docs/battle-theatre/app/tests/shared-entry-guns.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { nodeWorld, BT } from './node-world.mjs';
import { makeGeo } from '../src/geo.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { worldFromUnits } from '../src/world-from-units.mjs';
import { verifiedGuns } from '../tools/build-guns.mjs';

const GROUPS = [['us-art-reserve-huntington-1paf', 'us-art-reserve-huntington-1pag', 6], ['us-art-reserve-ransom-3usf', 'us-art-reserve-ransom-3usk', 6], ['us-art-reserve-mcgilvery-pac', 'us-art-reserve-mcgilvery-paf', 6]];
const r = (low, high = low, extra = {}) => ({ low, high, lines: 1, ...extra });
const fig = (as_of, total, who, extra = {}) => ({ as_of, state: 'present', scope: 'battery', pieces: [{ printed: 'six 3-inch', count: total, type_id: null, type_candidates: ['3inch_ordnance_rifle', '3inch_navy_rifle'] }], total, tier: 'documented', evidence_ids: ['e-' + who + as_of], cite: { id: 'e', source_id: 'OR27-1' }, shared_with: [who === 'a' ? 'b' : 'a'], ...extra });
const unit = (id, name) => ({ id, name, arm: 'artillery', level: 'battery', children: [] });

test('verifiedGuns: the members of a shared entry draw its figure together, once (even split, remainder to the first), marked plausible-procedural; the entry stays documented', () => {
  const vb = { batteries: {} }, hist = [unit('a', '1st PA F'), unit('b', '1st PA G')];
  for (const [id, who] of [['a', 'a'], ['b', 'b']]) vb.batteries[id] = { status: 'verified', unverified: false, guns: [fig('1863-07-02', 6, who)], range_by_date: { '1863-07-02': { present: r(6, 6, { shared_with: [who === 'a' ? 'b' : 'a'] }) } } };
  const out = verifiedGuns(vb, hist, []), by = Object.fromEntries(out.map(v => [v.history, v]));
  assert.deepEqual([by.a.total, by.b.total], [3, 3]);
  assert.equal(by.a.total + by.b.total, 6, 'the members together draw the entry\'s six, not twelve');
  for (const v of out) {
    assert.equal(v.shared_entry.entry_total, 6); assert.equal(v.shared_entry.entry_tier, 'documented'); assert.equal(v.shared_entry.split_tier, 'plausible-procedural'); assert.equal(v.tier, 'plausible-procedural');
    assert.deepEqual(v.shared_entry.members, ['a', 'b']); assert.match(v.basis, /One figure/);
  }
});

test('verifiedGuns: an odd figure goes to the first member (five = 3 + 2) and a dated schedule is divided step by step', () => {
  const vb = { batteries: {} }, hist = [unit('a', 'Pa C'), unit('b', 'Pa F')];
  for (const [id, who] of [['a', 'a'], ['b', 'b']]) {
    const o = who === 'a' ? 'b' : 'a';
    vb.batteries[id] = { status: 'verified', unverified: false, guns: [fig('1863-07-02', 6, who), fig('1863-07-03', 5, who)],
      range_by_date: { '1863-07-02': { present: r(6, 6, { shared_with: [o] }) }, '1863-07-03': { present: r(5, 5, { shared_with: [o] }) } } };
  }
  const gbd = { batteries: { a: { status: 'verified' }, b: { status: 'verified' } } };
  const out = verifiedGuns(vb, hist, [], gbd), by = Object.fromEntries(out.map(v => [v.history, v]));
  const sa = by.a.schedule.steps.map(s => [s.from_day, s.count]), sb = by.b.schedule.steps.map(s => [s.from_day, s.count]);
  assert.deepEqual(sa.map(([d, c], i) => c + sb[i][1]), [6, 5], 'every step of the members adds up to the entry\'s figure of that day');
  assert.deepEqual([sa[1][1], sb[1][1]], [3, 2]);
});

test('verifiedGuns: a figure that is the unit\'s own is untouched (no shared_with, no split)', () => {
  const vb = { batteries: { a: { status: 'verified', unverified: false, guns: [{ ...fig('1863-07-02', 4, 'a'), shared_with: undefined }], range_by_date: { '1863-07-02': { present: r(4) } } } } };
  const [v] = verifiedGuns(vb, [unit('a', 'X')], []);
  assert.equal(v.total, 4); assert.equal(v.shared_entry, undefined); assert.equal(v.tier, 'documented');
});

test('the product: Ricketts\' F and G, Turnbull\'s F and K and Thompson\'s C and F each draw the entry\'s guns once in the layer and the world', async () => {
  const raw = loadRawFromDisk(), TM = terrainMeta(), { T } = await nodeWorld(), geo = makeGeo(T);
  const L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } }), world = worldFromUnits(T, geo, L), by = new Map(L.units.map((u, i) => [u.id, i]));
  for (const [a, b, entry] of GROUPS) {
    const ga = L.units[by.get(a)].guns, gb = L.units[by.get(b)].guns;
    assert.equal(ga.shared_entry.entry_total, entry, a); assert.equal(ga.count + gb.count, entry, `${a} + ${b} draw the entry's figure once`);
    assert.equal((world.units[by.get(a)].guns || 0) + (world.units[by.get(b)].guns || 0), entry, 'the world draws the same');
    assert.equal(ga.tier, 'plausible-procedural'); assert.deepEqual(ga.shared_entry.members, [a, b]);
  }
});
