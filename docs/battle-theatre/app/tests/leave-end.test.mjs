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
