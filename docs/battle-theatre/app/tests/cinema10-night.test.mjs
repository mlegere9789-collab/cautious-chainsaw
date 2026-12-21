// Round 10 (DEC-CIN10-1): the night margin. The canopy reveal thins the crowns in a disc and shows the ground under them; the crowns' SHADOWS stayed whole, so the ground that the reveal shows was lit as if
// a full canopy still stood over it (the moon key and the day sun blocked), and every night frame of the Q10 fixture lost 0.3 to 4.5 of 255 (round 9: minimum 26.32, floor 24). A crown that is thinned lets light through in the
// share it is thinned: the shadow pass drops the same fraction of the crown's fragments as the colour pass (the shadow filter averages the holes into a lighter shadow, as it already does for a thin or bare crown).
// Plausible-procedural, marked by the reveal notice; the floor of Q10 is untouched.
//   node --test docs/battle-theatre/app/tests/cinema10-night.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
const src = fs.readFileSync(new URL('../src/ext/vegetation/gl.mjs', import.meta.url), 'utf8');
const between = (a, b) => { const i = src.indexOf(a); assert.ok(i >= 0, a); const j = src.indexOf(b, i + a.length); assert.ok(j > i, b); return src.slice(i, j); };
test('one function gives the share of a crown that the reveal removes, and the colour pass and the shadow pass both call it', () => {
  assert.ok(src.includes('float revealShare(vec2 xz, vec4 R)'), 'the shared function'); assert.equal((src.match(/float revealShare\(/g) || []).length, 1, 'defined once');
  const col = between('const TREE_FS = ', '// ---------'); assert.ok(/revealShare\(vWp\.xz, uReveal\)/.test(col), 'the colour pass calls it');
  const sh = between('const TREE_SHADOW_FS = ', 'const TREE_FS = '); assert.ok(/revealShare\(vWs\.xz, uReveal\)/.test(sh), 'the shadow pass calls it'); assert.ok(sh.includes('uniform vec4 uReveal;') && sh.includes('in vec3 vWs;'), 'with the uniform and the world position');
});
test('the shadow pass drops the same share (0.9 of it) as the colour pass, by the same rule, so that the shadow thins where the crown does', () => {
  const col = between('const TREE_FS = ', '// ---------'), sh = between('const TREE_SHADOW_FS = ', 'const TREE_FS = ');
  const rule = /< 0\.9 \* rv\) discard/; assert.ok(rule.test(col), 'colour: 0.9 of the share'); assert.ok(rule.test(sh), 'shadow: the same 0.9');
  assert.ok(src.includes('out vec3 vWs;') && /vWs = wp;/.test(between('const TREE_SHADOW_VS = ', 'const TREE_SHADOW_FS = ')), 'the shadow vertex program passes the world position');
});
test('the shadow program is given the reveal each frame (the same disc as the colour pass), and is told it in the uniform list', () => {
  assert.ok(/shadow: Object\.fromEntries\(\[[^\]]*'uReveal'/.test(src), 'the shadow uniform list has uReveal');
  const f = between('  shadow(gl, cascade, R, cam) {', '  destroy() {'); assert.ok(/gl\.uniform4f\(U\.uReveal, rv\.x, rv\.z, rv\.r, rv\.w\)/.test(f), 'set in the shadow pass'); assert.ok(/this\.reveal \|\|/.test(f), 'from the same disc');
});
test('the colour pass drops its share through the same function, by the share it computed once at the top of main (rvS), so that what is drawn and what is shadowed are one rule', () => {
  const col = between('const TREE_FS = ', '// ---------'); assert.ok(/float rvS = uReveal\.w > 0\.0 \? revealShare\(vWp\.xz, uReveal\) : 0\.0;/.test(col)); assert.ok(/if \(rvS > 0\.0\) \{ float rv = rvS; if \(hsh\(/.test(col), 'the discard reads rvS'); assert.ok(/ao = mix\(ao, 1\.0, rvS\)/.test(col), 'and the sky light of what the reveal shows');
});
test('a full canopy keeps its whole shadow: with no reveal (w 0) nothing is dropped', () => {
  const sh = between('const TREE_SHADOW_FS = ', 'const TREE_FS = '); assert.ok(/uReveal\.w > 0\.0/.test(sh), 'guarded by the strength');
});

// ---- the shadow lift in the reveal's disc (DEC-CIN10-1, second part): the eye looking into the shadow of a thinned wood at night
import { computeGrade, withRevealShadow, REVEAL_SHADOW, SHADOW_LIFT } from '../src/grade.mjs';
const tintN = { night: 0.7, warm: 0, grey: 0, shadow: 0 };
test('withRevealShadow: zero by day, at dusk, with no reveal and with the adaptation off; never lower than the adaptation already gives; bounded by REVEAL_SHADOW', () => {
  assert.deepEqual(withRevealShadow({ night: 0, warm: 0, grey: 0, shadow: 0 }, 1), { night: 0, warm: 0, grey: 0, shadow: 0 }, 'no night, no lift');
  assert.equal(withRevealShadow(tintN, 0), tintN, 'no reveal: the very same tint'); assert.equal(withRevealShadow(tintN, 1, false), tintN, 'adaptation off: the same tint'); assert.equal(withRevealShadow(tintN, NaN), tintN);
  assert.ok(withRevealShadow({ ...tintN, shadow: 0.9 }, 1).shadow === 0.9, 'a stronger adaptation weight is kept'); const full = withRevealShadow({ ...tintN, night: 1 }, 1).shadow; assert.ok(Math.abs(full - REVEAL_SHADOW) < 1e-12, 'full night, full reveal: REVEAL_SHADOW'); assert.ok(REVEAL_SHADOW <= 1);
  let p = 0; for (let w = 0; w <= 1.0001; w += 0.1) { const v = withRevealShadow(tintN, w).shadow || 0; assert.ok(v >= p - 1e-12, 'monotone in the reveal strength'); p = v; } assert.equal(withRevealShadow(tintN, 7).shadow, withRevealShadow(tintN, 1).shadow, 'w clamped at 1');
});
test('the lift is proportional to the strength of the reveal and to how much night there is (not a switch): half the reveal is half the lift, a night of 0.4 gives half the lift of a night of 0.8', () => {
  const at = (n, w) => withRevealShadow({ night: n, warm: 0, grey: 0, shadow: 0 }, w).shadow || 0; assert.ok(Math.abs(at(0.8, 0.5) - 0.5 * at(0.8, 1)) < 1e-12, 'half the reveal'); assert.ok(Math.abs(at(0.4, 1) - 0.5 * at(0.8, 1)) < 1e-12, 'half the night'); assert.ok(at(0.8, 0.25) < at(0.8, 0.5) && at(0.8, 0.5) < at(0.8, 1));
});
test('the lift it makes stays a lift, not a wash: every channel is at most the grade\'s own bound and the total stays under 48', () => {
  const base = computeGrade(tintN), g = computeGrade(withRevealShadow(tintN, 1)); g.lift.forEach((v, i) => { assert.ok(v >= base.lift[i] && v - base.lift[i] <= SHADOW_LIFT * REVEAL_SHADOW + 0.11); assert.ok(v < 48); }); assert.deepEqual(g.mul, base.mul, 'the hue of the night is untouched'); assert.equal(g.vignette, base.vignette);
});
test('the theatre gives the grade the reveal strength of the last frame and the Settings switch of the adaptation', () => {
  const t = fs.readFileSync(new URL('../src/theatre.mjs', import.meta.url), 'utf8'); assert.ok(/computeGrade\(withRevealShadow\(lt\.tint, rw, this\.state\.settings\.nightAdapt !== false\)/.test(t)); assert.ok(/this\.vegetation\.revealNow\(\) \|\| \{\}\)\.w/.test(t));
});

// ---- the night floor dial's default (DEC-CIN10-1, third part): the moonless evening twilight of 5 to 9 July (sun 14 to 19 degrees down, no moon: the exposure's trough) was 28.5 to 29.0 of 255 on the Q10 fixture in rounds 5 to 10, 4.5 to 5.0 over the gate's
// floor of 24: no reveal acts there (the men in the fixture's disc are too few), so nothing of the reveal's can lift it. The dial that is the product's own "night floor (never black)" (Settings; exposure = floor + (1 - floor) x scene luminance) is raised from 0.34 to 0.38.
import { DEFAULTS } from '../src/config.mjs'; import { Environment } from '../src/environment.mjs';
test('the night floor dial\'s default is 0.38 in the configuration and in the environment\'s own fallback (it was 0.34); the gate\'s floor of 24 is a different number and is in no constant here', () => {
  assert.equal(DEFAULTS.nightFloor, 0.38); const env = fs.readFileSync(new URL('../src/environment.mjs', import.meta.url), 'utf8'); assert.ok(env.includes('const floor = opts.nightFloor ?? 0.38,'), 'the fallback is the same number');
});
test('a higher floor is a higher exposure at every night minute and never lowers the day: exposure(0.38) is never under exposure(0.34) on 4,000 minutes of 1 to 10 July and is over it at nearly all of them', async () => {
  const root = new URL('../../', import.meta.url), env = new Environment(JSON.parse(fs.readFileSync(new URL('environment/ephemeris_1863.json', root))), JSON.parse(fs.readFileSync(new URL('environment/weather_timeline.json', root)))); let more = 0, n = 0;
  for (let t = 43000; t < 56400; t += 3) { const s = env.sample(t, {}), w = env.weatherAt(t, {}), a = env.light(s, { nightFloor: 0.34 }, w, {}).exposure, b = env.light(s, { nightFloor: 0.38 }, w, {}).exposure; assert.ok(b >= a - 1e-9, 'minute ' + t); n++; if (b > a + 1e-6) more++; }
  assert.ok(n > 4000 && more / n > 0.95, `brighter at ${more} of ${n} minutes`);
});
