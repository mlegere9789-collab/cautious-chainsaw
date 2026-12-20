// The colour grade (src/grade.mjs): the earlier multiply is unchanged, the lift only adds light, the vignette is capped, and the night is never darker than before the change
// (the luminance floor of gate Q10 is relative to the exposure: the new layers may brighten the blacks and darken the corners by at most 16 percent, never the middle).
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { computeGrade, cornerKeep, vignetteCSS, VIGNETTE_MAX, CINEMA_VIGNETTE_MAX } from '../src/grade.mjs';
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
test('night adaptation (the low-light exposure lift) leaves the grade alone: same multiply, lift and vignette with and without it, still blue (hue kept), still a lift not a wash, at the two darkest gate minutes', () => {
  for (const [d, h, m] of [[3, 22, 0], [9, 0, 30]]) {
    const t = minOf(d, h, m), s = env.sample(t, {}), w = env.weatherAt(t, {}), on = env.light(s, { nightFloor: 0.34 }, w, {}), off = env.light(s, { nightFloor: 0.34, nightAdapt: false }, w, {});
    assert.ok(on.exposure > 1.25 * off.exposure, 'the adaptation is active here'); assert.deepEqual(computeGrade(on.tint), computeGrade(off.tint)); const g = computeGrade(on.tint);
    assert.ok(g.lift[2] > g.lift[0] && g.mul[2] > g.mul[0], 'blue night: blue above red in the lift and in the multiply'); assert.ok(g.lift.every(v => v < 48) && cornerKeep(g) >= 0.88);
    assert.ok(on.exposure <= 0.9, 'the lift is bounded well below the day exposure');
  }
});
