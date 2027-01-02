// DRESS BY SCENE DAY through the page (DEC-DRESS-DAY-1): the 5th Michigan Cavalry (us-cav-3d-custer-5mi) wears a default carbine on 2 July and the Spencer on 3 July, read from the instance table the GPU was given;
// the figure pass draws both days without a console error. Smoke only: the data proof is dress-by-day.test.mjs.   node --test docs/battle-theatre/app/tests/dress-by-day.spec.mjs   (software GL: BT_GL=software)
import test from 'node:test'; import assert from 'node:assert/strict';
import { startServer, launch, open, enter } from './lib.mjs';

let S, B, page, ctx, log;
test.before(async () => { S = await startServer(10791); B = await launch(); ({ ctx, page, log } = await open(B, S.base)); await enter(page); });
test.after(async () => { await ctx.close(); await B.close(); await S.close(); });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const at = async t => { await page.evaluate(t => window.btApp.setTime(t), t); await page.evaluate(() => window.btApp.frames(4)); };
const weapons = () => page.evaluate(() => {
  const c = window.btApp.host.crowd, D = c && c.D; if (!D) return { crowd: false };
  const ui = window.btApp.layer.units.findIndex(u => u.id === 'us-cav-3d-custer-5mi'), own = c.world.units[ui], out = {};
  for (let j = 0; j < own.count; j++) { const w = D.sys.table.list[D.inst[(own.first + j) * 4] & 0xffff].weapon || 'none'; out[w] = (out[w] || 0) + 1; }
  return { crowd: true, n: own.count, weapons: out, date: c.stats.dressDate, listed: c.stats.listed };
});
test('3 July: the Spencer; 2 July: the carbines of the army default; 3 July again: the Spencer; the figure pass draws without an error', async () => {
  await at(minOf(7, 3, 12)); const d3 = await weapons(); assert.ok(d3.crowd, 'the figure pass is on'); assert.equal(d3.date, '1863-07-03'); assert.ok(d3.weapons.spencer_repeater > 250, JSON.stringify(d3.weapons));
  await at(minOf(7, 2, 14)); const d2 = await weapons(); assert.equal(d2.date, '1863-07-02'); assert.equal(d2.weapons.spencer_repeater, undefined, JSON.stringify(d2.weapons)); assert.equal(d2.n, d3.n);
  await at(minOf(7, 3, 12)); assert.ok((await weapons()).weapons.spencer_repeater > 250);
  assert.deepEqual(log.errors.filter(e => !/GL Driver|GPU stall|ReadPixels/i.test(e)), []); assert.deepEqual(log.pageerrors, []);
});
