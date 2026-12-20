// The night illuminance model (src/environment.mjs): physical shape (more moon = more light, higher moon = more light, a dim moon at the horizon, twilight falls steadily), the 0.05 to 0.35 look range, the day branch untouched,
// and the real dates: the moon's share and altitude on 2-4 July 1863 come from the ephemeris table, the moon was far brighter at 23:30 than at 22:00 on 3 July (it was low then), and an overcast night is dimmer, not black.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { Environment, moonLux, twilightLux, nightLux, nightLum, LUX_STAR } from '../src/environment.mjs'; import { minOf } from '../src/clock.mjs';
const root = new URL('../../', import.meta.url), env = new Environment(JSON.parse(fs.readFileSync(new URL('environment/ephemeris_1863.json', root))), JSON.parse(fs.readFileSync(new URL('environment/weather_timeline.json', root))));
test('moonLux: full moon near the zenith is a few tenths of a lux, the phase law is steep, altitude and air mass dim a low moon, nothing below the horizon', () => {
  const full = moonLux(100, 80); assert.ok(full > 0.15 && full < 0.3, `full moon high: ${full}`);
  assert.ok(moonLux(88, 40) < 0.5 * moonLux(100, 40), 'an 88 percent moon gives well under half the light of the full moon'); assert.ok(moonLux(50, 40) < 0.15 * moonLux(100, 40), 'a quarter moon is a small fraction');
  let prev = 0; for (const a of [2, 7, 15, 25, 40, 60, 85]) { const v = moonLux(94, a); assert.ok(v > prev, `rises with altitude at ${a}`); prev = v; }
  assert.ok(moonLux(94, 7) < 0.15 * moonLux(94, 40)); assert.equal(moonLux(100, -3), 0); assert.equal(moonLux(100, 0), 0);
});
test('twilightLux falls steadily after sunset through the usual values, and starlight is the floor', () => {
  let prev = Infinity; for (const a of [-0.5, -3, -6, -9, -12, -15, -18]) { const v = twilightLux(a); assert.ok(v < prev, `falls at ${a}`); prev = v; }
  assert.ok(twilightLux(-6) > 2 && twilightLux(-6) < 5); assert.ok(twilightLux(-12) > 0.004 && twilightLux(-12) < 0.02); assert.equal(twilightLux(-25), 0);
  assert.equal(nightLux({ sunAlt: -40, moonUp: false }, 0), LUX_STAR);
});
test('nightLum stays in 0.05 to 0.35 and rises with the light; cloud dims the night but never blackens it', () => {
  assert.ok(Math.abs(nightLum(LUX_STAR) - 0.05) < 1e-9 || nightLum(LUX_STAR) >= 0.05); assert.ok(nightLum(1e9) <= 0.35 + 1e-9 && nightLum(1e-9) >= 0.05 - 1e-9); assert.ok(nightLum(0.1) > nightLum(0.01) && nightLum(0.01) > nightLum(0.001));
  const s = { sunAlt: -25, moonUp: true, moonIllum: 94, moonAlt: 30 }; assert.ok(nightLux(s, 1) < nightLux(s, 0) && nightLux(s, 1) > 0.4 * nightLux(s, 0));
});
test('the real dates: 3 July 22:00 (moon 7 degrees up) is dimmer than 23:30 (22 degrees), and 2 July 23:00 (94 percent, 22 degrees) is about as bright as 3 July 23:30 (88 percent, 22 degrees)', () => {
  const L = (d, h, m) => { const s = env.sample(minOf(7, d, h, m), {}), l = env.light(s, { nightFloor: 0.34 }, env.weatherAt(minOf(7, d, h, m), {}), {}); return { s, l }; };
  const a = L(3, 22, 0), b = L(3, 23, 30), c = L(2, 23, 0); assert.equal(a.s.src, 'table'); assert.ok(a.s.moonAlt > 5 && a.s.moonAlt < 10 && a.s.moonIllum > 85 && a.s.moonIllum < 91, 'the table: the moon is low and 88 percent lit at 22:00 on 3 July');
  assert.ok(a.l.nightLux < 0.3 * b.l.nightLux, `${a.l.nightLux} vs ${b.l.nightLux}`); assert.ok(a.l.exposure < b.l.exposure); assert.ok(a.l.exposure >= 0.34 && b.l.exposure < 0.6);
  assert.ok(c.l.nightLux > b.l.nightLux, 'the fuller moon gives more light at the same altitude');
});
test('the day branch is unchanged: noon on 3 July has the earlier lum and exposure formula (dayW 1: lum = 1 - 0.32 cloud)', () => {
  const t = minOf(7, 3, 12), s = env.sample(t, {}), w = env.weatherAt(t, {}), l = env.light(s, { nightFloor: 0.34 }, w, {}); assert.ok(Math.abs(l.lum - (1 - 0.32 * (w.cloud ?? 0.3))) < 1e-9); assert.ok(Math.abs(l.exposure - Math.min(1.05, 0.34 + 0.66 * l.lum)) < 1e-9);
});
