// Round 9 (DEC-CIN9-7): the gates of the arrival model are remembered for the last few scenarios only. The gate scans of Q04 and Q05 over S* (1,655 scenarios) were killed by the container at 6 to 7 GB: the model remembered every
// (unit, scenario) it was ever asked, about 30 MB a scenario. What effective() answers did not change (a pure function of the unit and the scenario); only how long it is remembered.
//   node --test docs/battle-theatre/app/tests/cinema9-memo.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { ArrivalModel, MEMO_SCENARIOS } from '../src/history/arrivals.mjs';
test('the model holds at most MEMO_SCENARIOS scenarios however many it is asked, and answers every one the same as a fresh model does (the memo is a cache, not a state)', () => {
  const raw = loadRawFromDisk(), L = createRealHistory({ raw, T: terrainMeta(), helpers: { civilDawn: m => m + 4 * 60 + 3 } }), am = L.model; assert.ok(am instanceof ArrivalModel, 'the layer exposes its arrival model');
  const ids = L.units.slice(0, 40).map(u => u.id), sc = k => ({ choices: { 'C-004': 'v' + (k % 3), X: 'k' + k }, optionText: { 'C-004': 't' + k } }), first = ids.map(id => JSON.stringify(am.effective(id, sc(0))));
  for (let k = 0; k < 40; k++) for (const id of ids) am.effective(id, sc(k)); assert.ok(am.memo.size <= MEMO_SCENARIOS, 'scenarios kept: ' + am.memo.size); assert.equal(MEMO_SCENARIOS, 8);
  assert.deepEqual(ids.map(id => JSON.stringify(am.effective(id, sc(0)))), first, 'a forgotten scenario is answered the same when asked again'); const recent = am.effective(ids[0], sc(39)); assert.strictEqual(am.effective(ids[0], sc(39)), recent, 'a recent one is remembered (the same object)');
});
