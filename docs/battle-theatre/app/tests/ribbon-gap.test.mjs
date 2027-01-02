import test from 'node:test'; import assert from 'node:assert/strict';
import { ribbonGap } from '../src/ribbon.mjs';
test('the ribbon clause follows the count of units without a place', () => {
  assert.match(ribbonGap({ not_drawn: 0 }), /no unit is without a place/);
  assert.doesNotMatch(ribbonGap({ not_drawn: 0 }), /most units/);
  assert.equal(ribbonGap({ not_drawn: 1 }), '1 unit has no place yet (open gap)');
  assert.equal(ribbonGap({ not_drawn: 1234 }), '1,234 units have no place yet (open gap)');
  assert.match(ribbonGap(undefined), /not read/);
});
test('the clause is derived, not fixed: theatre.mjs no longer states "most units"', async () => {
  const fs = await import('node:fs'); const src = fs.readFileSync(new URL('../src/theatre.mjs', import.meta.url), 'utf8');
  assert.ok(!/most units have no place/.test(src)); assert.ok(/ribbonGap\(this\.layer\.counts\)/.test(src));
});
