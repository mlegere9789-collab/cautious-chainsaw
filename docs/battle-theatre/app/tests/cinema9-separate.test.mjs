// Round 9 (DEC-CIN9-1): the placement rule for every standing regiment, the pure part. Windows (two groups can touch only while they stand at the same time), fixed groups (they stand in the way and never move),
// the ring search (a crowd of neighbours that the walk away from the worst hit cannot get out of), the ground (a move that would leave it is never taken), and the heading of a group whose approach is shorter than 30 m.
//   node --test docs/battle-theatre/app/tests/cinema9-separate.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { separateGroups, stripsOverlap, SEPARATE } from '../src/history/separate.mjs';
import { tangentDeg } from '../src/history/placement.mjs';
const strip = (cx, cy, deg, half = 37, thick = 2) => ({ cx, cy, ux: Math.cos(deg * Math.PI / 180), uy: Math.sin(deg * Math.PI / 180), half, thick });
const win = (id, sigma, strips, from, to, extra = {}) => ({ id, sigma, strips, from, to, ...extra });
const placed = (g, t) => g.strips.map(s => ({ ...s, cx: s.cx + (t ? t.dx : 0), cy: s.cy + (t ? t.dy : 0) }));
const clear = (A, B) => { for (const a of A) for (const b of B) if (stripsOverlap(a, b, SEPARATE.clearM)) return false; return true; };
test('two groups that cross but never stand at the same time do not move; two whose windows overlap do', () => {
  const A = win('A', 200, [strip(0, 0, 0)], 0, 100), B = win('B', 200, [strip(0, 0, 90)], 100, 200), C = win('C', 200, [strip(0, 0, 90)], 50, 150);
  const r = separateGroups([A, B]); assert.deepEqual([r.get('B').dx, r.get('B').dy, r.get('B').unresolved], [0, 0, false], 'windows [0,100) and [100,200) do not overlap');
  const q = separateGroups([A, C]); assert.ok(q.get('C').moved && !q.get('C').unresolved && clear(placed(A), placed(C, q.get('C'))), 'windows overlap: C moves clear');
});
test('a window open at the end (to = Infinity) meets every later group; a group with no window meets only a group of its own key', () => {
  const A = win('A', 200, [strip(0, 0, 0)], 0, Infinity), B = win('B', 200, [strip(0, 0, 90)], 5000, 6000), r = separateGroups([A, B]); assert.ok(r.get('B').moved);
  const K1 = { id: 'K1', sigma: 200, key: 'D3', strips: [strip(0, 0, 0)] }, K2 = { id: 'K2', sigma: 200, key: 'D4', strips: [strip(0, 0, 90)] }, r2 = separateGroups([K1, K2]); assert.equal(r2.get('K2').moved, false, 'another key, no window');
});
test('a fixed group stands in the way and never moves, whatever its sigma', () => {
  const A = win('A', 500, [strip(0, 0, 0)], 0, 10, { fixed: true }), B = win('B', 200, [strip(0, 0, 90)], 0, 10), r = separateGroups([A, B]);
  assert.deepEqual([r.get('A').dx, r.get('A').dy, r.get('A').moved], [0, 0, false]); assert.ok(r.get('B').moved && clear(placed(A), placed(B, r.get('B'))));
});
test('the ring search finds a clear place that the walk away from the worst hit cannot: a ring of neighbours round the laid-out position with one gap', () => {
  const ring = []; for (let k = 0; k < 8; k++) { if (k === 3) continue; const a = k * Math.PI / 4; ring.push(win('N' + k, 0, [strip(Math.cos(a) * 60, Math.sin(a) * 60, k * 45, 30, 4)], 0, 10, { fixed: true })); }
  const G = win('G', 200, [strip(0, 0, 0, 35, 3)], 0, 10), r = separateGroups([...ring, G]), t = r.get('G'); assert.equal(t.unresolved, false, JSON.stringify(t)); assert.ok(Math.hypot(t.dx, t.dy) <= 0.9 * 200 + 1e-9);
  for (const n of ring) assert.ok(clear(placed(n), placed(G, t)), 'clear of ' + n.id);
});
test('a move that would leave the loaded ground is never taken: the allow callback refuses it, the group stays and is marked unresolved when nothing else clears', () => {
  const A = win('A', 200, [strip(0, 0, 0)], 0, 10, { fixed: true }), B = win('B', 200, [strip(0, 0, 90)], 0, 10, { allow: () => false }), r = separateGroups([A, B]), t = r.get('B');
  assert.deepEqual([t.dx, t.dy, t.moved, t.unresolved], [0, 0, false, true]);
  const C = win('C', 200, [strip(0, 0, 90)], 0, 10, { allow: (dx, dy) => dy > 20 }), q = separateGroups([A, C]).get('C'); assert.ok(q.moved && q.dy > 20 && !q.unresolved, JSON.stringify(q));
});
test('the result is a function of the list: the same list gives the same translations (the ring search has no randomness)', () => {
  const mk = () => [win('A', 200, [strip(0, 0, 0)], 0, 10, { fixed: true }), win('B', 150, [strip(5, 5, 90), strip(5, 30, 90)], 0, 10), win('C', 150, [strip(0, 2, 45)], 0, 10)];
  assert.deepEqual([...separateGroups(mk())], [...separateGroups(mk())]);
});
test('a group with no bearing from where it comes faces the way its road runs there (never north by default)', () => {
  const road = [{ lng: -77.2, lat: 39.8 }, { lng: -77.2, lat: 39.801 }, { lng: -77.199, lat: 39.802 }];
  const h = tangentDeg(road, { lng: -77.2, lat: 39.8004 }); assert.ok(h > -0.5 && h < 0.5 || h > 359.5, 'the road runs north at the first leg: ' + h);
  const h2 = tangentDeg(road, { lng: -77.1995, lat: 39.8015 }); assert.ok(h2 > 20 && h2 < 80, 'the road runs north-east on the second leg: ' + h2);
  assert.equal(tangentDeg(null, { lng: 0, lat: 0 }), 0); assert.equal(tangentDeg([{ lng: 0, lat: 0 }], { lng: 0, lat: 0 }), 0);
});
