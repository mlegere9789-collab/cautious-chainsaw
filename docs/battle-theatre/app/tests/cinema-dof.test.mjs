// Round 6 (cinema): the depth-of-field gather of the post pass is depth-aware (render/prototype/src/webgl2.mjs postFS, shaders.mjs postWGSL). The JS below is the reference of the weights; the shader texts are held to it
// by the constants they must share. (The pictures: GOVERNANCE/horde/cinema-2026-12-20/round6/; the WGSL is compiled by the browser in tests/cinema-wgsl-post.mjs.)
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url'; import path from 'node:path';
const HERE = path.dirname(fileURLToPath(import.meta.url)), P = f => fs.readFileSync(path.join(HERE, '../../render/prototype/src', f), 'utf8');
const GL = P('webgl2.mjs'), WG = P('shaders.mjs'), CMAX = 14;
// the circle of confusion in pixels at linear depth l, focus f, strength k, picture height h (the formula the pass always had)
const coc = (l, f, k, h) => Math.min(CMAX, Math.max(0, k * Math.abs(l - f) / l * 0.5 * h * 0.002));
// the weight of one tap: its blur must reach the pixel (cover), a tap behind the pixel is held to the pixel's own blur, energy by 1 / area
const tapWeight = ({ r, cTap, lTap, lPix, cPix }) => { const c = lTap > lPix ? Math.min(cTap, cPix) : cTap; return Math.min(1, Math.max(0, c - r + 1)) / Math.max(c * c, 1); };
test('a blurred thing in front reaches a sharp pixel behind it, up to its own radius and no further (a soft edge, not a hard one)', () => {
  const near = { cTap: 10, lTap: 20, lPix: 300, cPix: 0 };
  assert.ok(tapWeight({ ...near, r: 4 }) > 0, 'inside its disc'); assert.equal(tapWeight({ ...near, r: 11.5 }), 0, 'beyond its disc');
  let last = 1; for (let r = 8; r <= 11; r += 0.25) { const w = tapWeight({ ...near, r }); assert.ok(w <= last + 1e-12, 'falls off monotonically at the rim'); last = w; }
});
test('a tap behind a sharper, nearer pixel cannot blur over it (no bleeding of the far into the near, no dark ring around a crown)', () => {
  const w = tapWeight({ r: 3, cTap: 14, lTap: 3000, lPix: 80, cPix: 0.5 }); assert.equal(w, 0, 'the far, blurred tap does not reach a nearly sharp near pixel');
  assert.ok(tapWeight({ r: 3, cTap: 14, lTap: 3000, lPix: 80, cPix: 14 }) > 0, 'but a pixel that is itself blurred as much does take it');
  assert.ok(tapWeight({ r: 3, cTap: 14, lTap: 20, lPix: 80, cPix: 0.5 }) > 0, 'a nearer tap is not held to the pixel\'s blur');
});
test('energy: bigger discs weigh less per tap (1 / area, never above 1 at a radius under one pixel), the weight is within [0, 1]', () => {
  assert.ok(tapWeight({ r: 0, cTap: 2, lTap: 1, lPix: 2, cPix: 2 }) > tapWeight({ r: 0, cTap: 8, lTap: 1, lPix: 2, cPix: 8 })); assert.equal(tapWeight({ r: 0, cTap: 0, lTap: 1, lPix: 2, cPix: 0 }), 1);
  for (let k = 0; k < 500; k++) { const w = tapWeight({ r: k % 15, cTap: (k * 7) % 15, lTap: 1 + (k * 13) % 400, lPix: 1 + (k * 29) % 400, cPix: (k * 3) % 15 }); assert.ok(w >= 0 && w <= 1); }
  assert.equal(coc(100, 100, 1, 1080), 0, 'at the focus distance there is no blur'); assert.ok(coc(3, 100, 1, 1080) === CMAX, 'capped at 14 px');
});
test('both shader texts hold the same gather: 12 probes on rings of 7 and 12 px, the 0.8 reach test, the 0.98 nearer test, 12 golden-angle taps, the radius never under 0.6 px for the wide path, the 14 px cap', () => {
  for (const [name, src] of [['GLSL', GL], ['WGSL', WG]]) {
    for (const re of [/12\.0/, /7\.0/, /1\.0472/, /0\.5236/, /ring \* 0\.8/, /lc \* 0\.98/, /2\.39996/, /R >= 0\.6/, /max\(c \* c, 1\.0\)/, /clamp\(c - r \+ 1\.0, 0\.0, 1\.0\)/, /14\.0/]) assert.match(src, re, `${name}: ${re}`);
    assert.match(src, /k < 12|k < 12;/, name + ': 12 probes'); assert.match(src, /nG/, name + ': the taps');
  }
  assert.match(GL, /if \(l > lc\) c = min\(c, coc\)/); assert.match(WG, /if \(l > lc\) \{ c = min\(c, coc\); \}/);
  assert.doesNotMatch(GL, /float r = sqrt\(\(float\(i\) \+ 0\.5\) \/ float\(nT\)\) \* coc/, 'the old equal-weight disc is gone from the GLSL'); assert.doesNotMatch(WG, /let r = sqrt\(\(f32\(i\) \+ 0\.5\) \/ f32\(nT\)\) \* coc/, 'and from the WGSL');
});
test('with no blur at all (depth of field off or everything at the focus) the pass takes the earlier path: motion blur taps only, equal weights', () => {
  assert.match(GL, /else \{ const int nT = 8;/); assert.match(WG, /else \{\s*let nT = 8;/); assert.match(GL, /useDOF && R >= 0\.6/); assert.match(WG, /useDOF && R >= 0\.6/);
});
