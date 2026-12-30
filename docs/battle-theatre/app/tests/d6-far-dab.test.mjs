// Software-GL review 2026-12-24, defect D6 (staged patch visual-d4-d7): the far level of detail of the crowd. At 700 m a division was a continuous dark band, at 420 m a row of flat grey blocks. Cause: below 3 px the flat dab of the impostor was the WHOLE
// quad (1.55 m wide: three men's width) and the quads of a rank, 0.5 to 0.6 m apart, overlapped into one band. Now the dab keeps the width of a man (never less than LOD_FAR.minPx pixels), in three tones with a brightness of its own for every man.
// Every figure is still one instance with its own dab (no cap, no culling): what is pinned here is the shape, the continuity with the baked view and that both shader ports repeat the same arithmetic.
//   node --test docs/battle-theatre/app/tests/d6-far-dab.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { LOD_DAB, LOD_FAR, LOD_FADE, dabWidthShare, dabKFar, dabFootprint } from '../src/crowd/lod.mjs';
import { IMP_VS, IMP_FS } from '../src/crowd/shaders-gl.mjs';
import { wgsl as wgslOf } from '../src/crowd/shaders-wgsl.mjs';
const wgsl = wgslOf('/*common*/ fn hsh(n0: u32) -> f32 { return 0.0; }');
// the quad of the impostor is 48 x 64 texels: its width in pixels at an apparent height hpx (the shader clamps it to 1.7 px below 3 px)
const qwPx = hpx => (hpx < 3 ? Math.max(0.75 * hpx, 1.7) : 0.75 * hpx), dabW = hpx => (1 - (1 - LOD_DAB.w) * dabKFar(hpx, qwPx(hpx))) * qwPx(hpx), oldW = hpx => { const k = (() => { const t = Math.min(1, Math.max(0, (hpx - 3) / 4)); return t * t * (3 - 2 * t); })(); return (1 - (1 - LOD_DAB.w) * k) * qwPx(hpx); };

test('a far dab is as wide as a man and never thinner than LOD_FAR.minPx pixels (or than the old silhouette-width dab where that is narrower); the whole quad (the old dab) was nearly twice that at 3 px', () => {
  for (let h = 1.5; h <= 6.99; h += 0.25) { const w = dabW(h); assert.ok(w >= Math.min(LOD_FAR.minPx, oldW(h)) - 1e-9, `${h}: ${w}`);  /* from about 5.7 px the narrower old rule (the baked silhouette's width) is the one in force: unchanged */ assert.ok(w <= oldW(h) + 1e-9, `never wider than the old dab at ${h}`); }
  assert.ok(Math.abs(dabW(3) - LOD_FAR.minPx) < 1e-9 && oldW(3) > 1.8 * dabW(3), `at 3 px: ${dabW(3)} against ${oldW(3)}`);
  assert.equal(dabWidthShare(1000), LOD_DAB.w, 'a big quad: the width of the baked silhouette'); assert.equal(dabWidthShare(0.5), 1, 'a quad thinner than minPx is filled whole');
});
test('the dab joins the baked view without a jump: its width at the hand-over (7 px) is the old silhouette width, and k never falls as the figure grows', () => {
  assert.ok(Math.abs(dabKFar(7, qwPx(7)) - 1) < 0.02, 'k at 7 px ' + dabKFar(7, qwPx(7))); assert.ok(Math.abs(dabW(7) - dabFootprint(7, 0.075).w * qwPx(7)) < 0.05 * qwPx(7), 'the same width as before at 7 px: ' + dabW(7) + ' vs ' + dabFootprint(7, 0.075).w * qwPx(7));
  let prev = -1; for (let h = 1; h <= 7; h += 0.05) { const k = dabKFar(h, qwPx(h)); assert.ok(k >= 0 && k <= 1 + 1e-9, 'k in [0, 1] at ' + h); if (h >= 3) assert.ok(k >= prev - 1e-9, 'k is monotone from 3 px: ' + h); prev = k; }
  const w = h => dabW(h); for (let h = 3; h < 6.9; h += 0.05) assert.ok(Math.abs(w(h + 0.05) - w(h)) < 0.12, 'no jump of the width at ' + h);
});
test('a rank of men 0.55 m apart: at 700 m (2.1 px a metre) the old dabs overlapped by more than half, the new ones do not overlap; at 420 m (3.5 px a metre) a gap of the ground shows between two men', () => {
  for (const [dist, hpx] of [[700, 2.1 * 1.75], [420, 3.5 * 1.75]]) {
    const ppm = hpx / 1.75, spacing = 0.55 * ppm, wn = dabW(hpx), wo = oldW(hpx);
    if (dist === 700) { assert.ok(wo > spacing, `control: the old dab (${wo.toFixed(2)} px) is wider than the spacing (${spacing.toFixed(2)} px) at ${dist} m`); assert.ok(1 - spacing / wo > 0.5, 'and overlaps its neighbour by more than half: ' + (1 - spacing / wo).toFixed(2)); }
    assert.ok(wn <= spacing + 0.1, `the new dab (${wn.toFixed(2)} px) fits the spacing (${spacing.toFixed(2)} px) at ${dist} m`); assert.ok(wn <= wo + 1e-9, 'never wider than the old dab');
  }
  const hpx = 3.5 * 1.75; assert.ok(0.55 * 3.5 - dabW(hpx) > 0.25, 'a gap of ' + (0.55 * 3.5 - dabW(hpx)).toFixed(2) + ' px between the figures of a rank at 420 m');
});
test('both ports repeat the one formula: the width share, the k, the head / coat / leg tones and the per-man brightness (GLSL and WGSL carry the same constants, written from lod.mjs)', () => {
  const k = `(1.0 - min(1.0, max(${LOD_DAB.w.toFixed(3)}, ${LOD_FAR.minPx.toFixed(2)} / max(qw * pxPerM, 0.001)))) / ${(1 - LOD_DAB.w).toFixed(3)}`;
  assert.ok(IMP_VS.includes(k) && IMP_VS.includes(`max(smoothstep(${LOD_DAB.lowPx.toFixed(1)}, uR.w, hpx * fsc), ${k})`), 'GLSL vertex'); assert.match(IMP_VS, /vF = vec4\(lo \/ 65534\.0, dm, fv, kFar\);/);
  const tone = `${LOD_FAR.toneBase.toFixed(2)} + ${LOD_FAR.toneSpan.toFixed(2)} * fract(`; assert.ok(IMP_FS.includes(`vQ.y > ${LOD_FAR.head.toFixed(2)} ?`) && IMP_FS.includes(tone + 'vV.w * 11.3 + 0.17)') && IMP_FS.includes(`tone *= ${LOD_FAR.legTone.toFixed(2)}`), 'GLSL fragment');
  assert.ok(wgsl.includes(`max(smoothstep(${LOD_DAB.lowPx.toFixed(1)}, cfg.dab, hpx * fsc), ${k})`), 'WGSL vertex'); assert.match(wgsl, /o\.f = vec4f\(lo \/ 65534\.0, dm, fv, kFar\);/);
  assert.ok(wgsl.includes(`if (i.q.y > ${LOD_FAR.head.toFixed(2)}) { mm = `) && wgsl.includes(`${LOD_FAR.toneBase.toFixed(2)} + ${LOD_FAR.toneSpan.toFixed(2)} * fract(i.v.w * 11.3 + 0.17)`) && wgsl.includes(`tone = tone * ${LOD_FAR.legTone.toFixed(2)}`), 'WGSL fragment');
  assert.ok(fs.readFileSync(new URL('../src/crowd/shaders-wgsl.mjs', import.meta.url), 'utf8').includes('import { LOD_DAB, LOD_FAR }'), 'one source of the constants');
});
test('what the dab tones are: tone 1 is a quarter dimmer to a tenth brighter (0.84 to 1.16), the legs darker again; the brightness is the figure\'s own hash, so a rank is not one flat tone and the same man has the same tone every frame', () => {
  assert.ok(LOD_FAR.toneBase > 0.8 && LOD_FAR.toneBase + LOD_FAR.toneSpan < 1.2 && LOD_FAR.legTone < 1 && LOD_FAR.head > 0.45 && LOD_FAR.head < 0.9);
  const tone = h => LOD_FAR.toneBase + LOD_FAR.toneSpan * (((h * 11.3 + 0.17) % 1 + 1) % 1); let lo = 9, hi = 0; for (let i = 0; i < 1000; i++) { const t = tone((i * 0.6180339887) % 1); lo = Math.min(lo, t); hi = Math.max(hi, t); } assert.ok(lo >= 0.84 - 1e-9 && hi <= 1.16 + 1e-9 && hi - lo > 0.28, `spread ${lo.toFixed(2)}..${hi.toFixed(2)}`);
  assert.equal(tone(0.3), tone(0.3), 'a function of the hash alone: nothing of the frame or the pixel');
});
test('what did NOT change: the hand-over radii, the 15 percent cross-fade, one instance per figure (no cap, no culling) and the baked views; the old pins stay (crowd-lod.test.mjs)', () => {
  assert.equal(LOD_FADE.dabPx, 7); assert.deepEqual({ ...LOD_DAB }, { w: 0.21, top: 0.105, bottom: 0.018, lowPx: 3 }); assert.match(IMP_VS, /Pl p = place\(gl_InstanceID, cam\.w\);/); assert.match(IMP_VS, /if \(hpx < 3\.0\) \{ qh = max\(qh, 3\.0 \/ pxPerM\); qw = max\(qw, 1\.7 \/ pxPerM\); cover = clamp\(hpx \/ 3\.0, 0\.12, 1\.0\); \}/, 'the share kept below 3 px is the old one');
  assert.ok(!/budget|cap\(|culled/i.test(IMP_VS.replace(/\/\/[^\n]*/g, '')), 'no cap or culling in the impostor program');
});
