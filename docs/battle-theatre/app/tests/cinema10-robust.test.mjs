// Round 10 (DEC-CIN10-2): the harness of gate Q10 survives the loss of its page and always prints a verdict (tests/robust.mjs, tests/sky.spec.mjs). Pure: no browser.
//   node --test docs/battle-theatre/app/tests/cinema10-robust.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { makeRobust, crashed } from './robust.mjs';
test('crashed() recognises the losses of a page and nothing else', () => {
  for (const m of ['page.evaluate: Target crashed ', 'Target page, context or browser has been closed', 'browserContext.close: Browser has been closed', 'Page crashed', 'locator.fill: Protocol error (Runtime.callFunctionOn): Target closed', 'Execution context was destroyed, most likely because of a navigation']) assert.ok(crashed(new Error(m)), m);
  for (const m of ['mean luminance 20 below the floor of 24/255', 'Timeout 30000ms exceeded', 'assertion failed', '']) assert.ok(!crashed(new Error(m)), m); assert.ok(!crashed(null) && !crashed(undefined));
});
test('a step that loses its page is run again on a fresh browser and its result returned; the restart is said', async () => {
  let runs = 0, restarts = 0; const said = []; const robust = makeRobust({ restart: async () => { restarts++; }, say: m => said.push(m) });
  const r = await robust('frame', async () => { runs++; if (runs < 3) throw new Error('page.evaluate: Target crashed '); return 42; });
  assert.equal(r, 42); assert.equal(runs, 3); assert.equal(restarts, 2); assert.equal(said.length, 2); assert.ok(/restart 1 of 2/.test(said[0]) && /restart 2 of 2/.test(said[1]));
});
test('a step that keeps losing its page fails with the reason (never a skip); the test\'s own failures are not retried', async () => {
  let runs = 0, restarts = 0; const robust = makeRobust({ restart: async () => { restarts++; } });
  await assert.rejects(() => robust('f', async () => { runs++; throw new Error('Target crashed'); }), /Target crashed/); assert.equal(runs, 3); assert.equal(restarts, 2);
  runs = 0; restarts = 0; await assert.rejects(() => robust('g', async () => { runs++; throw new assert.AssertionError({ message: 'mean 20 below 24' }); }), /below 24/); assert.equal(runs, 1); assert.equal(restarts, 0);
  runs = 0; await assert.rejects(() => robust('h', async () => { runs++; throw new Error('Target crashed'); }, 1), /Target crashed/); assert.equal(runs, 1, 'tries = 1: no retry');
});
test('a restart that itself fails with a lost page is retried; one that fails otherwise is thrown', async () => {
  let n = 0; const robust = makeRobust({ restart: async () => { n++; if (n === 1) throw new Error('browserType.launch: Target closed'); } }); let runs = 0;
  assert.equal(await robust('x', async () => { runs++; if (runs < 2) throw new Error('Target crashed'); return 'ok'; }, 4), 'ok');
  const r2 = makeRobust({ restart: async () => { throw new Error('no chrome installed'); } }); await assert.rejects(() => r2('y', async () => { throw new Error('Target crashed'); }), /no chrome installed/);
});
test('the spec: every frame is flushed as it is measured, a lost page is measured again, an unmeasurable frame is a FAILURE, and the verdict line is printed before the assertion', () => {
  const s = fs.readFileSync(new URL('./sky.spec.mjs', import.meta.url), 'utf8');
  assert.ok(/import \{ makeRobust \} from '\.\/robust\.mjs'/.test(s)); assert.ok(/rows\.push\(rowOf\('open', f\)\); flush\(\);/.test(s), 'flush after each night frame');
  assert.ok(/bad\.push\(`\$\{d\} Jul [^`]*could not be measured/.test(s), 'an unmeasured frame is in the failures');
  const v = s.indexOf('# Q10 VERDICT'), a = s.indexOf('assert.deepEqual(bad, []'); assert.ok(v > 0 && a > v, 'the verdict is printed first');
  assert.ok(/test\.after\(async \(\) => \{ flush\(\);/.test(s), 'the file is written even if the page is gone');
  for (const thr of ['s.mean >= 24', 's.p5 >= 6', 's.dark < 0.02', 's.michelson >= 0.2', 'day.mean * 0.75']) assert.ok(s.includes(thr), 'threshold untouched: ' + thr);
});
