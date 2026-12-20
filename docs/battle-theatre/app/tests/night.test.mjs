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
  assert.ok(a.l.nightLux < 0.3 * b.l.nightLux, `${a.l.nightLux} vs ${b.l.nightLux}`); assert.ok(a.l.exposureBase < b.l.exposureBase, 'the model\'s own exposure order (before the low-light adaptation, which lifts the dim minute above it on purpose: see the adaptation tests)'); assert.ok(a.l.exposure >= 0.34 && b.l.exposure < 0.6);
  assert.ok(c.l.nightLux > b.l.nightLux, 'the fuller moon gives more light at the same altitude');
});
test('the day branch is unchanged: noon on 3 July has the earlier lum and exposure formula (dayW 1: lum = 1 - 0.32 cloud)', () => {
  const t = minOf(7, 3, 12), s = env.sample(t, {}), w = env.weatherAt(t, {}), l = env.light(s, { nightFloor: 0.34 }, w, {}); assert.ok(Math.abs(l.lum - (1 - 0.32 * (w.cloud ?? 0.3))) < 1e-9); assert.ok(Math.abs(l.exposure - Math.min(1.05, 0.34 + 0.66 * l.lum)) < 1e-9);
});

// ---- the low-light exposure adaptation (plausible-procedural; PDF p. 114 B.10.5 criterion 3: the readability floor "is an artistic exposure choice ... stated openly"). Gate Q10 asks for a mean of 24 of 255 in the open camera
// and failed on the two darkest minutes of the ten (3 Jul 22:00, 9 Jul 00:30: a low moon). The adaptation raises the exposure there, and only there, as a bounded function of the night's illuminance.
import { nightAdaptGain, NIGHT_ADAPT } from '../src/environment.mjs';
const at = (d, h, m, opts = {}) => { const t = minOf(7, d, h, m), s = env.sample(t, {}), w = env.weatherAt(t, {}); return { s, l: env.light(s, { nightFloor: 0.34, ...opts }, w, {}) }; };
test('adaptation gain: exactly 1 at and above the knee (bright night, twilight, day), never below 1, falls steadily with the light, bounded by the documented cap, continuous', () => {
  const { knee, gainMax } = NIGHT_ADAPT; assert.ok(knee > 0.001 && knee <= 0.04 && gainMax > 1.5 && gainMax <= 2.5, 'documented, bounded constants'); assert.ok(NIGHT_ADAPT.bend < NIGHT_ADAPT.ceiling && NIGHT_ADAPT.ceiling <= 0.9 && NIGHT_ADAPT.ceiling < 0.34 + 0.66 * 0.68, 'the lifted night stays under the dimmest day exposure (floor 0.34, full overcast: lum 0.68 = 0.789)');
  for (const lux of [knee, 1.5 * knee, 10 * knee, 400, 1e5]) assert.equal(nightAdaptGain(lux), 1, `no lift at ${lux} lux`);
  let prev = 1; for (let k = 0; k <= 40; k++) { const lux = knee * 10 ** (-k / 20), g = nightAdaptGain(lux); assert.ok(g >= prev - 1e-12, `non-decreasing as the light falls (${lux})`); assert.ok(g <= gainMax + 1e-12, 'cap'); assert.ok(g - prev < 0.14, `no step (${lux}: ${prev} to ${g})`); prev = g; }
  assert.ok(nightAdaptGain(LUX_STAR) > 1.8 && nightAdaptGain(LUX_STAR) <= gainMax, 'starlight alone gets the most, within the cap'); assert.ok(nightAdaptGain(0.4 * knee) > 1.05, 'a low moon is lifted');
});
test('adaptation on the real dates: the two darkest of the gate\'s ten times (3 Jul 22:00, 9 Jul 00:30) and the low-moon minutes around them are lifted, moonless nights barely (a fixed high key light already reads bright there); bright night (clear-sky illuminance at the knee or above: 2 Jul 23:00, 4 Jul 01:00 and 02:30, 2 Jul 00:30) and noon are exactly as before; the minutes just under the knee barely move', () => {
  for (const [d, h, m] of [[3, 22, 0], [9, 0, 30], [9, 2, 0], [8, 2, 0], [3, 21, 30]]) { const a = at(d, h, m), b = at(d, h, m, { nightAdapt: false }); assert.ok(a.l.exposure > 1.25 * b.l.exposure, `${d} ${h}:${m}: ${a.l.exposure} vs ${b.l.exposure}`); assert.ok(a.l.exposure <= NIGHT_ADAPT.ceiling + 1e-9 && a.l.exposure < 1.05); assert.ok(a.l.adapt > 1.25 && a.l.adapt <= NIGHT_ADAPT.gainMax); }
  for (const [d, h, m] of [[7, 23, 0], [8, 22, 0], [8, 21, 30]]) { const a = at(d, h, m), b = at(d, h, m, { nightAdapt: false }); assert.equal(a.s.moonUp, false); assert.ok(a.l.exposure / b.l.exposure < 1.12 && a.l.exposure >= b.l.exposure, `${d} ${h}:${m} moonless (the renderer\'s fixed high key already reads bright): ${a.l.exposure / b.l.exposure}`); }
  for (const [d, h, m] of [[2, 23, 0], [4, 1, 0], [4, 2, 30], [2, 0, 30], [3, 20, 30], [3, 21, 15], [3, 13, 30]]) { const a = at(d, h, m), b = at(d, h, m, { nightAdapt: false }); assert.equal(a.l.exposure, b.l.exposure, `${d} ${h}:${m} untouched`); assert.equal(a.l.adapt, 1); }
  for (const [d, h, m] of [[3, 23, 30], [6, 1, 30]]) { const a = at(d, h, m), b = at(d, h, m, { nightAdapt: false }); assert.ok(a.l.exposure / b.l.exposure < 1.06 && a.l.exposure >= b.l.exposure, `${d} ${h}:${m} barely moved: ${a.l.exposure / b.l.exposure}`); }
});
test('adaptation off (the Settings switch) is the earlier formula exactly; the floor dial keeps its meaning (exposure never below the floor, rising with it, the same at the default)', () => {
  for (const [d, h, m] of [[3, 22, 0], [9, 0, 30], [3, 23, 30], [3, 13, 30]]) for (const f of [0.15, 0.34, 0.6]) { const b = at(d, h, m, { nightAdapt: false, nightFloor: f }), a = at(d, h, m, { nightFloor: f }); assert.ok(Math.abs(b.l.exposure - Math.min(1.05, f + (1 - f) * b.l.lum)) < 1e-12, 'earlier formula'); assert.ok(a.l.exposure >= b.l.exposure - 1e-12 && a.l.exposure >= f, 'never below the earlier exposure or the floor'); }
  let prev = 0; for (const f of [0.15, 0.25, 0.34, 0.45, 0.6]) { const e = at(9, 0, 30, { nightFloor: f }).l.exposure; assert.ok(e > prev, `the dial still raises the exposure (${f})`); prev = e; }
  env.nightAdapt = false; try { assert.equal(at(9, 0, 30).l.exposure, at(9, 0, 30, { nightAdapt: false }).l.exposure, 'the Environment-wide switch (what Settings sets, shared with the effects and sky layers)'); } finally { delete env.nightAdapt; }
});
test('adaptation does not pump: over every minute of 1-9 July its own contribution to the exposure moves by at most 0.03 a minute and bends by at most 0.015 (no step, no kink; the dusk ramp itself is the twilight falling 2.6 decades in about 25 minutes), except in the four or so minutes of each moonrise and moonset, where the lift ramps with the moon\'s altitude (about 0.37 of exposure in four minutes, 0.15 at the steepest minute) just after the key light itself has jumped; it never goes below the earlier exposure, and the whole exposure never moves by more than the earlier one did plus the same bound', () => {
  let c1 = 0, c2 = 0, e1 = 0, lifted = 0, n = 0, edges = 0; const a = {}, b = {}; let p = null, pp = null, pe = null, pb = null, pu = null;
  for (let t = minOf(7, 1, 0); t < minOf(7, 9, 24); t += 1) { const s = env.sample(t, {}), w = env.weatherAt(t, {}); const ea = env.light(s, { nightFloor: 0.34 }, w, a).exposure, eb = env.light(s, { nightFloor: 0.34, nightAdapt: false }, w, b).exposure, c = ea - eb; n++;
    assert.ok(c >= -1e-12, 'never darker than before'); if (c > 1e-9) lifted++; if (a.dayW === 0) assert.ok(ea <= NIGHT_ADAPT.ceiling + 1e-9, 'night exposure under the ceiling');
    const edge = s.moonUp !== pu || (s.moonAlt > -1.5 && s.moonAlt < NIGHT_ADAPT.moonEdge + NIGHT_ADAPT.moonRamp + 0.5);   // the moon's edge: the renderer's key light itself jumps between its fixed high key and the moon here
    if (edge) edges++; pu = s.moonUp;
    if (p != null) { const d = Math.abs(c - p); if (!edge) { c1 = Math.max(c1, d); assert.ok(Math.abs(ea - pe) <= Math.abs(eb - pb) + 0.03, `whole step at minute ${t}`); } else { e1 = Math.max(e1, d); assert.ok(d <= 0.16, `moon-edge step ${d} at minute ${t}`); } }
    if (pp != null && !edge) c2 = Math.max(c2, Math.abs(c - 2 * p + pp)); pp = p; p = c; pe = ea; pb = eb; }
  assert.ok(c1 <= 0.03, `contribution step ${c1}`); assert.ok(c2 <= 0.015, `contribution bend ${c2}`); assert.ok(lifted > 0.05 * n && lifted < 0.3 * n, `the lift is for the dark minutes only: ${lifted} of ${n}`);
  console.log(`# adaptation contribution: worst one-minute change ${c1.toFixed(4)} away from the moon's edge (${e1.toFixed(4)} at it, ${edges} minutes), worst bend ${c2.toFixed(5)}, lifted ${lifted} of ${n} minutes`);
});
test('the sky glow no longer stops in one step at 18 degrees below the horizon (it used to fall from 5e-4 lux to 0 within a minute, a third of the night\'s light); it fades out by 20 degrees', () => {
  assert.ok(Math.abs(twilightLux(-17.99) - twilightLux(-18.01)) < 2e-5, `${twilightLux(-17.99)} vs ${twilightLux(-18.01)}`); assert.ok(twilightLux(-18) > 4e-4 && twilightLux(-18) < 6e-4); assert.equal(twilightLux(-20), 0); assert.equal(twilightLux(-26), 0);
  let prev = Infinity; for (let a = -17; a >= -21; a -= 0.1) { const v = twilightLux(a); assert.ok(v <= prev + 1e-15, `non-increasing at ${a}`); prev = v; }
});
test('adaptation keeps hue and the grade: sun direction and tint are identical with and without it, and the exposure is one scalar (every channel scaled alike)', () => {
  for (const [d, h, m] of [[3, 22, 0], [9, 0, 30], [3, 21, 15], [3, 23, 30]]) { const a = at(d, h, m), b = at(d, h, m, { nightAdapt: false }); assert.deepEqual(a.l.tint, b.l.tint); assert.deepEqual(a.l.sunDir, b.l.sunDir); assert.equal(a.l.lum, b.l.lum, 'the scene luminance (the day/night strip) is not changed'); assert.equal(typeof a.l.exposure, 'number'); }
});
test('the adaptation is tier-marked: plausible-procedural, with its basis naming the plan and the readability requirement', () => {
  assert.equal(NIGHT_ADAPT.tier, 'plausible-procedural'); assert.match(NIGHT_ADAPT.basis, /B\.10\.5/); assert.match(NIGHT_ADAPT.basis, /p\. ?114/); assert.match(NIGHT_ADAPT.basis, /artistic exposure choice/); assert.match(NIGHT_ADAPT.basis, /readab/i); assert.ok(NIGHT_ADAPT.label.length > 10);
});
