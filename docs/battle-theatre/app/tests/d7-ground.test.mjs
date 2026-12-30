// Software-GL review 2026-12-24, defect D7 (staged patch visual-d4-d7): the ground that the 1863 cover does not draw (render/prototype/src/webgl2.mjs terrainFS, shaders.mjs terrainWGSL) at a grazing angle and at low sun.
// Cause found (probes on the frames, `?fx=off` and the ground-cover switch): (1) the aerial base the terrain shows where no cover is drawn is smeared into streaks along the view by its footprint ratio, which the driver's anisotropic filtering
// has to undo (the sampler asked for a fixed 8); (2) the two octaves of procedural detail added to it (cells of 1.11 m and 0.2 m) were weighted by the distance alone, so at a grazing angle a pixel spans many cells and the octave was white noise at pixel scale
// (streaks and shimmer) whatever the driver does. The pale lilac-grey blotch of day-mass-ridge is NOT this shader: it stays with the ground cover switched off and goes with the effects switched off (`?fx=off`), it is the effects pass's far-smoke fog
// (see the review's D7 row).
// The patch: each octave fades with the pixel's footprint on the ground (dFdx / dpdx of the world position), as a mip map does, in both shader ports; the anisotropy asked for is the driver's maximum up to 16 (GL) and 16 (WebGPU).
//   node --test docs/battle-theatre/app/tests/d7-ground.test.mjs
import { execFileSync } from 'node:child_process'; import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url'; import path from 'node:path';
const HERE = path.dirname(fileURLToPath(import.meta.url)), P = f => fs.readFileSync(path.join(HERE, '../../render/prototype/src', f), 'utf8').replace(/\r\n/g, '\n');
const GL = P('webgl2.mjs'), WG = P('shaders.mjs'), GP = P('webgpu.mjs');
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const weight = (fw, cell) => 1 - smooth(0.5, 1.5, fw / cell);         // the shader's w1 (cell 1.11) and w2 (cell 0.2)
const terrain = s => { const a = Math.max(s.indexOf('const terrainFS'), s.indexOf('export const terrainWGSL')); assert.ok(a >= 0, 'the terrain program is in the file'); return s.slice(a, s.indexOf('`;', s.indexOf('`', a + 30) + 1) + 2); };

test('the weight of an octave: 1 while a pixel is under half a cell, 0 from one and a half cells, smooth and falling between (a mip map for procedural detail)', () => {
  for (const cell of [1.11, 0.2]) {
    assert.equal(weight(0.4 * cell, cell), 1); assert.equal(weight(0.5 * cell, cell), 1); assert.equal(weight(1.5 * cell, cell), 0); assert.equal(weight(10 * cell, cell), 0);
    let prev = 1; for (let k = 0.5; k <= 1.5; k += 0.01) { const w = weight(k * cell, cell); assert.ok(w <= prev + 1e-12, 'monotone at ' + k); assert.ok(Math.abs(w - prev) < 0.03, 'no jump at ' + k); prev = w; }
  }
});
test('what it removes: the amplitude of detail that cannot be resolved. A ground line sampled at one pixel per 0.9 m (a pixel at a grazing angle) carried 0.45 of white noise from the 0.2 m octave; now none, and the 1.11 m octave keeps most of its amplitude', () => {
  const fw = 0.9; assert.equal(weight(fw, 0.2), 0, 'the fine octave is gone at 0.9 m a pixel'); assert.ok(weight(fw, 1.11) > 0.7, 'the coarse one stays ' + weight(fw, 1.11));
  // the variance of an octave seen at pixel spacing fw (value noise: one random value per cell, smooth between): with the weight it falls to zero where the old code left it whole (control)
  const hv = i => { let x = (i * 73856093) >>> 0; x ^= x >>> 13; x = Math.imul(x, 1274126177) >>> 0; return (x ^ (x >>> 16)) / 4294967296; };
  const vnoise = x => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return hv(i) * (1 - u) + hv(i + 1) * u; }, variance = (cell, fw2, w) => { let m = 0, m2 = 0, n = 4000; for (let k = 0; k < n; k++) { const v = (vnoise((k * fw2 + 17.3) / cell) - 0.5) * 0.45 * w; m += v; m2 += v * v; } m /= n; return m2 / n - m * m; };
  const old = variance(0.2, 0.9, 1), now = variance(0.2, 0.9, weight(0.9, 0.2)); assert.ok(old > 0.004, 'control: the old octave still carried variance ' + old); assert.equal(now, 0, 'the filtered octave carries none');
  const near = variance(0.2, 0.05, weight(0.05, 0.2)), nearOld = variance(0.2, 0.05, 1); assert.ok(Math.abs(near - nearOld) < 1e-12, 'close to the ground (5 cm a pixel) nothing changes');
});
test('the GLSL and the WGSL terrain programs repeat one formula: the footprint is the larger of |dFdx| and |dFdy| of the ground position, the cells are 1.11 m and 0.2 m, the fade is smoothstep(0.5, 1.5, footprint / cell), both octaves are weighted', () => {
  const g = terrain(GL), w = terrain(WG);
  assert.ok(g.includes('vec2 fpw = max(abs(dFdx(wp.xz)), abs(dFdy(wp.xz))); float fw = max(fpw.x, fpw.y), w1 = 1.0 - smoothstep(0.5, 1.5, fw / 1.11), w2 = 1.0 - smoothstep(0.5, 1.5, fw / 0.2);'), 'GLSL weights');
  assert.ok(g.includes('(n1 - 0.5) * 0.5 * w1 + (n2 - 0.5) * 0.45 * w2'), 'GLSL uses them');
  assert.ok(w.includes('let fpw = max(abs(dpdx(wp.xz)), abs(dpdy(wp.xz))); let fw = max(fpw.x, fpw.y); let w1 = 1.0 - smoothstep(0.5, 1.5, fw / 1.11); let w2 = 1.0 - smoothstep(0.5, 1.5, fw / 0.2);'), 'WGSL weights');
  assert.ok(w.includes('(n1 - 0.5) * 0.5 * w1 + (n2 - 0.5) * 0.45 * w2'), 'WGSL uses them');
  assert.ok(g.includes('vnoise(wp.xz * 0.9)') && g.includes('vnoise(wp.xz * 5.0)') && w.includes('vnoise(wp.xz * 0.9)') && w.includes('vnoise(wp.xz * 5.0)'), '1/0.9 = 1.11 m and 1/5 = 0.2 m are the octaves\' own cells');
  assert.ok(g.includes('near * ((n1') && w.includes('near * ((n1'), 'still faded by distance too (the old rule is kept, the footprint is added)'); assert.ok(g.includes('float near = 1.0 - smoothstep(10.0, 220.0, dist)') && w.includes('let near = 1.0 - smoothstep(10.0, 220.0, dist)'));
});
test('the derivatives are taken where the whole quad runs the same code (WGSL needs uniform control flow): in the body of the fragment function, before any branch', () => {
  const w = terrain(WG), i = w.indexOf('dpdx(wp.xz)'), fn = w.indexOf('@fragment fn fs'); assert.ok(fn > 0 && i > fn); assert.ok(!/\bif\s*\(/.test(w.slice(fn, i)), 'no branch before the derivative');
});
test('anisotropy: the aerial asks for the driver\'s maximum up to 16 (it was a fixed 8), the WebGPU sampler for 16; the extension is still optional (no extension: nothing is set, as before)', () => {
  assert.ok(GL.includes("const an = gl.getExtension('EXT_texture_filter_anisotropic'); if (an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(16, gl.getParameter(an.MAX_TEXTURE_MAX_ANISOTROPY_EXT) || 8));"), 'GL');
  assert.ok(GP.includes("addressModeU: 'repeat', addressModeV: 'repeat', maxAnisotropy: 16 }"), 'WebGPU'); assert.ok(!GL.includes('MAX_ANISOTROPY_EXT, 8)'), 'control: the fixed 8 is gone');
  // WebGPU requires every filter of an anisotropic sampler to be linear: the wrap sampler's are
  const m = /wrap: this\.dev\.createSampler\(\{([^}]*)\}\)/.exec(GP); assert.ok(m && /magFilter: 'linear'/.test(m[1]) && /minFilter: 'linear'/.test(m[1]) && /mipmapFilter: 'linear'/.test(m[1]), 'all linear');
});
test('nothing else of the terrain program changed: the aerial lookup, the normal from the height field, the light, the fog (the diff of the program is the two lines above)', () => {
  const g = terrain(GL); for (const t of ['texture(uAerial, uv).rgb', 'float e = 3.0;', 'vec3 col = lit(alb * vec3(1.0, 1.02, 0.95), 0.9, 0.0, N, wp, shadowAt(wp), 1.0); o = vec4(fogged(col, wp), 1.0);']) assert.ok(g.includes(t), t);
  const w = terrain(WG); for (const t of ['textureSample(aerialTex, wrapS, uv).rgb', 'let e = 3.0;', 'var col = lit(alb * vec3f(1.0, 1.02, 0.95), 0.9, 0.0, N, wp, sh, 1.0);']) assert.ok(w.includes(t), t);
});
test('the three render files the patch touches parse as modules (a first version put a // comment in the middle of the aerial line and swallowed the rest of it: the strings above were right and the theatre did not start)', () => {
  for (const f of ['webgl2.mjs', 'shaders.mjs', 'webgpu.mjs']) execFileSync(process.execPath, ['--check', path.join(HERE, '../../render/prototype/src', f)], { stdio: 'pipe' });
  assert.match(GL, /MAX_TEXTURE_MAX_ANISOTROPY_EXT\) \|\| 8\)\);\/\* D7: [^\n]*\*\/ this\.t\.aerial = t;/, 'the code after the anisotropy line is still on the line, not in a comment');
});
