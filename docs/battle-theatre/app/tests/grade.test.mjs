// The colour grade (src/grade.mjs): the earlier multiply is unchanged, the lift only adds light, the vignette is capped, and the night is never darker than before the change
// (the luminance floor of gate Q10 is relative to the exposure: the new layers may brighten the blacks and darken the corners by at most 16 percent, never the middle).
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { computeGrade, cornerKeep, vignetteCSS, VIGNETTE_MAX, CINEMA_VIGNETTE_MAX, SHADOW_LIFT, SKY_AMBIENT } from '../src/grade.mjs';
import { Environment } from '../src/environment.mjs';
const root = new URL('../../', import.meta.url), eph = JSON.parse(fs.readFileSync(new URL('environment/ephemeris_1863.json', root))), wx = JSON.parse(fs.readFileSync(new URL('environment/weather_timeline.json', root)));
const env = new Environment(eph, wx), minOf = (d, h, m = 0) => (30 + d - 1) * 1440 + h * 60 + m;
const grade = (t, o) => { const s = env.sample(t, {}), w = env.weatherAt(t, {}), l = env.light(s, { nightFloor: 0.34 }, w, {}); return { g: computeGrade(l.tint, o), l, s }; };
test('multiply layer is the earlier formula (white at noon is not darkened by the lift)', () => {
  const { g } = grade(minOf(3, 12)); assert.ok(g.mul.every(v => v >= 200)); assert.deepEqual(g.lift, [0, 0, 0]);
});
test('night: cool lift, multiply as before, nothing darker than the picture it grades', () => {
  const { g, l } = grade(minOf(2, 23, 30)); assert.ok(g.lift[2] > g.lift[0], 'cool: blue lift above red'); assert.ok(g.lift.every(v => v >= 0 && v < 48), 'a lift, not a wash');
  assert.ok(l.exposure >= 0.34, 'the luminance floor of the exposure is untouched'); assert.ok(g.mul.every(v => v >= 90), 'the multiply of the night stays as the earlier grade (not darker than 0.35)');
});
test('golden hour: warm lift', () => { const { g } = grade(minOf(2, 19, 25)); assert.ok(g.lift[0] > g.lift[2], 'warm: red lift above blue'); });
test('vignette is capped everywhere in the window, day and cinema, and keeps at least 84 percent of the corner light', () => {
  let worst = 1, worstC = 1;
  for (let t = minOf(1, 0); t < minOf(4, 24); t += 7) { const { g } = grade(t), c = grade(t, { cinema: true }).g; assert.ok(g.vignette <= VIGNETTE_MAX + 1e-9 && g.vignette > 0); assert.ok(c.vignette <= CINEMA_VIGNETTE_MAX + 1e-9); worst = Math.min(worst, cornerKeep(g)); worstC = Math.min(worstC, cornerKeep(c)); }
  assert.ok(worst >= 0.88 && worstC >= 0.84, `corner keep ${worst} / ${worstC}`);
});
test('lift never darkens: screen of any colour with a non-negative lift is at least the input; the vignette centre is fully transparent', () => {
  for (const t of [minOf(2, 3), minOf(2, 12), minOf(2, 19, 25), minOf(2, 23, 30)]) { const { g } = grade(t); for (const v of g.lift) assert.ok(v >= 0); assert.match(vignetteCSS(g), /rgba\(6,8,16,0\) 58%/); }
});
test('night adaptation (the low-light exposure lift) leaves the multiply and the vignette alone and adds a bounded shadow lift: same hue (blue), only more light in the shadows, never a wash, at the two darkest gate minutes', () => {
  for (const [d, h, m] of [[3, 22, 0], [9, 0, 30]]) {
    const t = minOf(d, h, m), s = env.sample(t, {}), w = env.weatherAt(t, {}), on = env.light(s, { nightFloor: 0.34 }, w, {}), off = env.light(s, { nightFloor: 0.34, nightAdapt: false }, w, {});
    assert.ok(on.exposure > 1.25 * off.exposure, 'the adaptation is active here'); const a = computeGrade(on.tint), b = computeGrade(off.tint);
    assert.deepEqual(a.mul, b.mul, 'multiply (the hue of the night) untouched'); assert.equal(a.vignette, b.vignette); assert.equal(off.tint.shadow, 0, 'adaptation off: no shadow lift');
    assert.ok(on.tint.shadow > 0.2 && on.tint.shadow <= 1, `shadow weight ${on.tint.shadow}`); const add = a.lift.map((v, i) => v - b.lift[i]); assert.ok(add.every(v => v > 0), 'more light in every channel'); assert.ok(add.every(v => v <= SHADOW_LIFT + 1e-9), `bounded: ${add}`);
    assert.ok(add[2] > add[1] && add[1] > add[0], 'the sky ambient colour: blue above green above red'); for (let i = 0; i < 3; i++) assert.ok(Math.abs(add[i] / add[2] - SKY_AMBIENT[i] / SKY_AMBIENT[2]) < 0.1 / add[2] + 0.02, 'hue = the sky ambient colour');
    assert.ok(a.lift[2] > a.lift[0] && a.mul[2] > a.mul[0], 'blue night: blue above red in the lift and in the multiply'); assert.ok(a.lift.every(v => v < 48) && cornerKeep(a) >= 0.88, 'a lift, not a wash'); assert.ok(on.exposure <= 0.9, 'the lift is bounded well below the day exposure');
  }
});
test('the shadow lift is zero (the grade is the earlier one to the digit) wherever the adaptation does nothing: noon, dusk, the bright nights, and with the Settings switch off', () => {
  for (const t of [minOf(3, 13, 30), minOf(3, 20, 0), minOf(3, 21, 15), minOf(2, 23, 0), minOf(4, 1, 0), minOf(4, 2, 30), minOf(2, 0, 30), minOf(8, 20, 30)]) { const s = env.sample(t, {}), w = env.weatherAt(t, {}), l = env.light(s, { nightFloor: 0.34 }, w, {}); assert.equal(l.adapt, 1, `no adaptation at ${t}`); assert.equal(l.tint.shadow, 0); const { shadow, ...old } = l.tint; assert.deepEqual(computeGrade(l.tint), computeGrade(old), 'identical to the grade without the term'); }
  const t = minOf(3, 22, 0), s = env.sample(t, {}), w = env.weatherAt(t, {}); assert.equal(computeGrade({ ...env.light(s, { nightAdapt: false }, w, {}).tint }).lift.join(), computeGrade((({ shadow, ...o }) => o)(env.light(s, { nightAdapt: false }, w, {}).tint)).lift.join());
});
test('the shadow lift is continuous in time and bounded on every minute of 1-10 July: the lift moves by at most 1.2 levels of 255 a minute (the earlier integer rounding is one), the total never reaches 48, and the shadow weight itself moves by at most 0.05 a minute', () => {
  let prev = null, pl = null, worst = 0, worstSh = 0, max = 0, lifted = 0;
  for (let t = minOf(1, 0); t < minOf(10, 24); t++) { const s = env.sample(t, {}), w = env.weatherAt(t, {}), l = env.light(s, { nightFloor: 0.34 }, w, {}), g = computeGrade(l.tint); max = Math.max(max, ...g.lift); if (l.tint.shadow > 0) lifted++; if (prev) { worst = Math.max(worst, ...g.lift.map((v, i) => Math.abs(v - pl[i]))); worstSh = Math.max(worstSh, Math.abs(l.tint.shadow - prev)); } prev = l.tint.shadow; pl = g.lift; }
  assert.ok(max < 48, `lift max ${max}`); assert.ok(worst <= 1.2, `lift step ${worst}`); assert.ok(worstSh <= 0.05, `shadow weight step ${worstSh}`); assert.ok(lifted > 500, `the term is in play for ${lifted} minutes`);
  console.log(`# shadow lift: worst one-minute step of any lift channel ${worst.toFixed(2)} levels, of the weight ${worstSh.toFixed(4)}, largest lift channel ${max}, in play for ${lifted} minutes`);
});
test('the shadow lift is bounded whatever the tint says (a weight above 1 or below 0 is clamped), adds nothing at 0, and never touches the multiply or the vignette', () => {
  const base = { night: 0.8, warm: 0, grey: 0 }, z = computeGrade({ ...base, shadow: 0 }), none = computeGrade(base);
  assert.deepEqual(z, none, 'shadow 0 and no shadow are the earlier grade'); for (const w of [-4, 0.5, 1, 1.0001, 9, NaN, undefined]) { const g = computeGrade({ ...base, shadow: w }); assert.deepEqual(g.mul, none.mul); assert.equal(g.vignette, none.vignette); g.lift.forEach((v, i) => { assert.ok(v >= none.lift[i] && v <= none.lift[i] + SHADOW_LIFT + 1e-9, `lift ${v} at weight ${w}`); }); }
  assert.deepEqual(computeGrade({ ...base, shadow: 9 }).lift, computeGrade({ ...base, shadow: 1 }).lift, 'clamped at 1'); assert.deepEqual(computeGrade({ ...base, shadow: -4 }).lift, none.lift, 'clamped at 0');
  const d = computeGrade({ night: 0, warm: 0, grey: 0, shadow: 1 }).lift; assert.ok(d[2] > 0, 'a defined shadow weight lifts even where the night tint is 0: the weight, not the tint, decides (the environment gives 0 by day)');
});
