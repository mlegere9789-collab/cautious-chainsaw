// DEC-UI-LEAVE-1: a unit with no documented departure prints a RECONSTRUCTED leave at the end of the campaign chapter, so the events and the stage agree (Q01.6), and the unit card can say so.
//   node --test docs/battle-theatre/app/tests/leave-end.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { BATTLE } from '../src/clock.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs'; import { createRealHistory } from '../src/history/real.mjs';
test('every placed unit has a leave; the undocumented ones are reconstructed, at the chapter end, with a register entry', () => {
  const L = createRealHistory({ raw: loadRawFromDisk(), T: terrainMeta(), helpers: { civilDawn: m => m + 4 * 60 + 3 } }), ev = L.events({});
  const enters = new Set(ev.filter(e => e.type === 'enter').map(e => e.unit)), leaves = ev.filter(e => e.type === 'leave');
  assert.equal(new Set(leaves.map(e => e.unit)).size, enters.size, 'one leave for every unit that enters');
  const rec = leaves.filter(e => e.reconstructed), doc = leaves.filter(e => !e.reconstructed);
  assert.equal(doc.length, 5, 'the documented leaves stay as they were'); assert.ok(rec.length > 600);
  for (const e of rec) { assert.equal(e.t, BATTLE.to); assert.equal(e.tier, 'plausible-procedural'); assert.equal(e.register, 'EG-UI-0003'); assert.match(e.basis, /Departure not documented; drawn to the end of the July chapter/); }
  const p = L.presenceEnd(rec[0].unit); assert.ok(p.reconstructed && p.t === BATTLE.to && p.register === 'EG-UI-0003'); assert.equal(L.presenceEnd(doc[0].unit).reconstructed, false);
});
// DEC-UI-LEAVE-2: the unit does not vanish where it stands at the chapter end: a marked march off the field along its road of approach ends at (or before) that minute, and starts where the unit last stood
test('a reconstructed end is a march off the field that ends by the chapter end, from where the unit last stood', () => {
  const L = createRealHistory({ raw: loadRawFromDisk(), T: terrainMeta(), helpers: { civilDawn: m => m + 4 * 60 + 3 } }), ev = L.events({});
  const by = new Map(); for (const e of ev) { if (!by.has(e.unit)) by.set(e.unit, []); by.get(e.unit).push(e); }
  let walked = 0, standing = 0;
  for (const [id, es] of by) {
    const lv = es.find(e => e.type === 'leave' && e.reconstructed); if (!lv) continue;
    const paths = es.filter(e => e.type === 'path'), last = paths.at(-1), prev = paths.at(-2);
    if (/gives no way out/.test(lv.basis)) { standing++; continue; }
    walked++; assert.equal(lv.t, BATTLE.to, id); assert.ok(last.wp.at(-1).t <= lv.t + 1e-9, id + ': the march ends by the leave');
    assert.equal(last.tier, 'plausible-procedural'); assert.ok(last.sources.length);
    assert.match(lv.basis, /marching off along its road of approach/);
    if (prev) { const a = prev.wp.at(-1), b = last.wp[0]; assert.ok(Math.abs(a.lng - b.lng) < 1e-7 && Math.abs(a.lat - b.lat) < 1e-7, id + ': the way out starts where the unit stood'); assert.ok(b.t >= a.t - 1e-9); }
  }
  assert.ok(walked > 600); assert.equal(standing, 0, 'every placed unit has a way out (a road of approach, reversed where the mapped road ends inside the ground)');
});
