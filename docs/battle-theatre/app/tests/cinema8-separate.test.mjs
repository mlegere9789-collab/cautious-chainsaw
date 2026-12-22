// Round 8 (DEC-CIN8-8): lines of different troop-map positions that CROSS each other (Culp's Hill at 04:30 on 3 July: the 5th and 7th Ohio across the 111th Pennsylvania, the 53rd, 45th and 43rd North Carolina across their neighbours).
// Each position (a claim's label anchor, 63 to 85 m of uncertainty) was laid out on its own with a heading that is the bearing of its approach; nothing looked at the others. A later group is now moved, as a whole, by the smallest
// translation that clears the lines of the earlier groups of the same day, never by more than 90 percent of its own stated uncertainty (sigma_m), and left where it is, marked unresolved, when that does not clear them.
// Nothing is rotated, no unit is moved between groups, no group moves outside the claim's circle. Pure geometry in metres: this file checks it with constructed groups. Red first: no such module existed.
//   node --test docs/battle-theatre/app/tests/cinema8-separate.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { separateGroups, stripsOverlap, shiftedPack, SEPARATE } from '../src/history/separate.mjs';
// a strip: centre (cx, cy), unit long axis (ux, uy), half length, half thickness
const strip = (cx, cy, deg, half = 37, thick = 2) => ({ cx, cy, ux: Math.cos(deg * Math.PI / 180), uy: Math.sin(deg * Math.PI / 180), half, thick });
const grp = (id, sigma, strips, key = 'D3') => ({ id, sigma, key, strips });
const apply = (g, t) => g.strips.map(s => ({ ...s, cx: s.cx + (t ? t.dx : 0), cy: s.cy + (t ? t.dy : 0) }));
const clear = (A, B, m = SEPARATE.clearM) => { for (const a of A) for (const b of B) if (stripsOverlap(a, b, m)) return false; return true; };
test('two strips that cross overlap; strips that stand end to end or apart do not; the margin counts', () => {
  assert.ok(stripsOverlap(strip(0, 0, 0), strip(0, 0, 90))); assert.ok(!stripsOverlap(strip(0, 0, 0), strip(0, 60, 0)), 'apart'); assert.ok(!stripsOverlap(strip(0, 0, 0), strip(80, 0, 0)), 'end to end, 80 m apart');
  assert.ok(!stripsOverlap(strip(0, 0, 0), strip(0, 9, 0), 0) && stripsOverlap(strip(0, 0, 0), strip(0, 5, 0), SEPARATE.clearM), 'a strip 5 m off is inside a margin of 6 m');
});
test('a later group that crosses an earlier one is moved clear by a translation inside 90 percent of its sigma; the earlier group does not move', () => {
  const A = grp('A', 85, [strip(0, 0, 0)]), B = grp('B', 85, [strip(10, 5, 100), strip(10, 30, 100)]);
  const r = separateGroups([A, B]); assert.equal(r.get('A').dx, 0); assert.equal(r.get('A').dy, 0); const t = r.get('B'); assert.ok(Math.hypot(t.dx, t.dy) > 0 && Math.hypot(t.dx, t.dy) <= 0.9 * 85 + 1e-9, 'moved: ' + JSON.stringify(t)); assert.ok(!t.unresolved);
  assert.ok(clear(apply(A), apply(B, t)), 'the lines no longer overlap or touch within the margin');
});
test('groups that do not overlap stay where they are, to the metre; groups of another day or window never move each other', () => {
  const A = grp('A', 85, [strip(0, 0, 0)]), B = grp('B', 85, [strip(0, 100, 0)]), C = grp('C', 85, [strip(0, 0, 90)], 'D2'); const r = separateGroups([A, B, C]);
  for (const k of ['A', 'B', 'C']) assert.deepEqual([r.get(k).dx, r.get(k).dy, r.get(k).unresolved], [0, 0, false], k);
});
test('a group with too small a sigma to clear the lines stays inside its cap, is marked unresolved, and keeps its pack whole (one translation for all its strips)', () => {
  const A = grp('A', 85, [strip(0, 0, 0, 200)]), B = grp('B', 20, [strip(0, 3, 90, 37), strip(0, 30, 90, 37)]); const r = separateGroups([A, B]), t = r.get('B');
  assert.ok(Math.hypot(t.dx, t.dy) <= 0.9 * 20 + 1e-9, 'capped'); assert.equal(t.unresolved, true, 'marked unresolved');
});
test('the later of two groups moves, and which is later is the order the caller gives (so the result is a function of the list: the same list gives the same translations)', () => {
  const A = grp('A', 85, [strip(0, 0, 0)]), B = grp('B', 85, [strip(5, 3, 90)]), r1 = separateGroups([A, B]), r2 = separateGroups([A, B]); assert.deepEqual([...r1], [...r2]); assert.equal(r1.get('A').dx, 0); assert.ok(r1.get('B').dx !== 0 || r1.get('B').dy !== 0);
  const r3 = separateGroups([B, A]); assert.equal(r3.get('B').dx, 0); assert.ok(r3.get('A').dx !== 0 || r3.get('A').dy !== 0);
});
test('three groups in a chain: each later group clears every earlier one (the second is not pushed back onto the first)', () => {
  const A = grp('A', 90, [strip(0, 0, 0)]), B = grp('B', 90, [strip(0, 4, 90)]), C = grp('C', 90, [strip(8, 8, 45)]); const r = separateGroups([A, B, C]);
  const pa = apply(A), pb = apply(B, r.get('B')), pc = apply(C, r.get('C')); assert.ok(clear(pa, pb), 'A, B'); assert.ok(clear(pa, pc) && clear(pb, pc), 'C clears A and B');
});
test('a shifted pack keeps every slot\u2019s own fields and moves it; if any shifted slot is off the loaded ground the group is not moved at all (null)', () => {
  const pack = new Map([['a', { slot: { lng: 0, lat: 0 }, row: 0, col: 0 }], ['b', { slot: { lng: 10, lat: 0 }, row: 0, col: 1 }]]), shift = (s, dx, dy) => ({ lng: s.lng + dx, lat: s.lat + dy });
  const ok = shiftedPack(pack, ['a', 'b'], 3, 4, shift, () => true); assert.deepEqual(ok.get('b'), { slot: { lng: 13, lat: 4 }, row: 0, col: 1 }); assert.deepEqual(ok.get('a').slot, { lng: 3, lat: 4 });
  assert.equal(shiftedPack(pack, ['a', 'b'], 3, 4, shift, (id, s) => !(id === 'b' && s.lng > 12)), null, 'one slot off the ground: nothing moves'); assert.equal(pack.get('a').slot.lng, 0, 'the input is not changed');
});
