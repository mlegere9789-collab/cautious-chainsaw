// The spread of a documented stock over a battery's windows (DEC-CIN16-VISUAL-15), with negative controls. node --test round-spread.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { spreadRounds, perPiece } from './round-spread.mjs';
const HERE = path.dirname(fileURLToPath(import.meta.url)), APP = path.join(HERE, '..', '..', '..', '..', '..', '..', 'app', 'data');
const J = f => JSON.parse(fs.readFileSync(path.join(APP, f), 'utf8'));
const win = (id, a, b, extra = {}) => ({ id, from_min: a, to_min: b, ...extra });

test('proportional to length, whole rounds, sum equals the total, tier inferred', () => {
  const r = spreadRounds({ total: 100, windows: [win('a', 0, 30), win('b', 100, 190)] });
  assert.deepEqual(r.allocations.map(a => a.rounds), [25, 75]); assert.equal(r.allocated, 100); assert.ok(r.allocations.every(a => a.tier === 'inferred' && a.basis === 'proportional')); assert.deepEqual(r.flags, []);
});
test('a printed figure is kept exactly (documented) and the rest is spread over the others', () => {
  const r = spreadRounds({ total: 100, windows: [win('a', 0, 60, { rounds_printed: 40 }), win('b', 100, 120), win('c', 200, 260)] });
  assert.deepEqual(r.allocations.map(a => [a.rounds, a.basis, a.tier]), [[40, 'printed', 'documented'], [15, 'proportional', 'inferred'], [45, 'proportional', 'inferred']]); assert.equal(r.allocated, 100);
});
test('never above the documented total: printed figures that exceed it are cut in time order and flagged', () => {
  const r = spreadRounds({ total: 50, windows: [win('late', 100, 160, { rounds_printed: 40 }), win('early', 0, 60, { rounds_printed: 30 }), win('x', 300, 330)] });
  assert.equal(r.allocations.find(a => a.id === 'early').rounds, 30); assert.equal(r.allocations.find(a => a.id === 'late').rounds, 20); assert.equal(r.allocations.find(a => a.id === 'x').rounds, 0);
  assert.equal(r.allocated, 50); assert.deepEqual(r.flags, ['printed_exceeds_total']);
});
test('rounding: the largest remainder, the total is exact, ties go to the earlier window', () => {
  const r = spreadRounds({ total: 10, windows: [win('a', 0, 10), win('b', 20, 30), win('c', 40, 50)] }); assert.deepEqual(r.allocations.map(a => a.rounds), [4, 3, 3]); assert.equal(r.allocated, 10);
});
test('no documented total: nothing is allocated (no invented number); a window without length is refused', () => {
  assert.equal(spreadRounds({ total: null, windows: [win('a', 0, 10)] }), null); assert.equal(spreadRounds({ total: 12.5, windows: [win('a', 0, 10)] }), null);
  assert.throws(() => spreadRounds({ total: 10, windows: [win('a', 10, 10)] }));
});
test('perPiece never exceeds the share', () => { assert.equal(perPiece({ rounds: 91 }, 6), 15); assert.equal(perPiece({ rounds: 5 }, 0), 0); });

// the real case: the 5th New York (Taft): 557 rounds documented for 2 to 3 July (one line, no per-window figure) over its windows in the record plus the two cannonade alternatives staged by DEC-CIN16-VISUAL-14
test('5th New York: 557 rounds over its windows, the sum is 557 under either alternative, every share is inferred, and the 3 July cannonade window gets a share it never had', () => {
  const total = J('ordnance-expenditure.json').batteries['us-art-reserve-taft-5ny'].rounds_expended; assert.equal(total, 557);
  const rec = J('gun-fire-record.json').windows.filter(w => w.units.includes('us-art-reserve-taft-5ny') && w.from_min != null && !w.partial_cannonade);
  const D3 = (30 + 3 - 1) * 1440, old = rec.filter(w => w.id !== 'GW-5NY-3JUL-1330' && !/^GW-5NY-3JUL-13/.test(w.id));      // the pre-patch 13:30 window is replaced by the staged cannonade window
  for (const [name, a, b] of [['own', 13 * 60 + 30, 15 * 60], ['hunt', 13 * 60 + 30, 14 * 60 + 30]]) {
    const ws = [...old.map(w => win(w.id, w.from_min, w.to_min, w.rounds_printed != null ? { rounds_printed: w.rounds_printed } : {})), win('cannonade-' + name, D3 + a, D3 + b)];
    const r = spreadRounds({ total, windows: ws }); assert.equal(r.allocated, 557, name); assert.ok(r.allocations.every(x => x.tier === 'inferred' && x.rounds > 0), name);
    assert.ok(r.allocations.find(x => x.id === 'cannonade-' + name).rounds > 0);
    const naive = spreadRounds({ total, windows: ws.slice(0, -1) }); assert.ok(naive.allocations.find(x => x.id === ws[0].id).rounds > r.allocations.find(x => x.id === ws[0].id).rounds, 'without the spread the earlier windows alone would take the whole stock (the old state: the 5th NY plays no shot on 3 July)');
  }
});
// the invariants of a spread, as a checker: used on the real results and, mutated, as the negative controls
const check = (r, ws) => { const e = []; if (r.allocated > r.total) e.push('above the documented total'); if (r.allocations.reduce((a, b) => a + b.rounds, 0) !== r.allocated) e.push('sum mismatch');
  for (const a of r.allocations) { const w = ws.find(x => x.id === a.id); if (!Number.isInteger(a.rounds) || a.rounds < 0) e.push('not whole rounds'); if (w.rounds_printed == null && a.tier !== 'inferred') e.push('a spread share is inferred'); if (w.rounds_printed != null && a.basis === 'printed' && a.rounds > w.rounds_printed) e.push('above the printed figure'); }
  const un = r.allocations.filter(a => a.basis === 'proportional'); const L = id => { const w = ws.find(x => x.id === id); return w.to_min - w.from_min; };
  for (const a of un) for (const b of un) if (L(a.id) > L(b.id) && a.rounds < b.rounds) e.push('a longer window got fewer rounds'); return e; };
test('negative controls: the checker passes the real spread and flags an over-spend, a share marked documented, a printed figure exceeded, fractional rounds, a longer window with fewer rounds', () => {
  const ws = [win('a', 0, 30), win('b', 100, 190), win('p', 300, 330, { rounds_printed: 10 })], good = spreadRounds({ total: 100, windows: ws }); assert.deepEqual(check(good, ws), []);
  const m = f => ({ ...good, allocations: good.allocations.map(f) });
  assert.ok(check({ ...good, allocated: 101 }, ws).includes('above the documented total'));
  assert.ok(check(m(a => a.id === 'a' ? { ...a, tier: 'documented' } : a), ws).includes('a spread share is inferred'));
  assert.ok(check(m(a => a.id === 'p' ? { ...a, rounds: 11 } : a), ws).includes('above the printed figure'));
  assert.ok(check(m(a => a.id === 'a' ? { ...a, rounds: 7.5 } : a), ws).includes('not whole rounds'));
  assert.ok(check(m(a => a.id === 'b' ? { ...a, rounds: 1 } : a), ws).includes('a longer window got fewer rounds'));
});
