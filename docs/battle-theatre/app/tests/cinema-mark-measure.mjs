// Round 7, item 1: the contrast of the per-man mark in the film view, MEASURED on real frames (software GL, deviceScaleFactor 1).
// For each scene the bare frame (overlay canvas hidden) is screenshotted once, and the real overlay reports where every man's mark falls (markDebug). Each candidate style is then PAINTED on the bare frame with the
// product's own painter (overlay.mjs paintMark), in two ways: (a) ISOLATED: a thinning of the real centres to marks at least 14 px apart, so that each mark can be measured alone; (b) DENSE: every man's mark, as drawn
// in the crowd. Per isolated mark: the peak WCAG contrast ratio between a marked pixel and the same bare pixel in a 9 x 9 window (the best-seen part of its outline), the CIE76 colour difference. For the dense crowd: the mean
// colour difference over the region the marks cover (how much of the crowd's own picture the marks replace). The full-strength mark is measured the same way; the one real frame with the full marks is also saved and looked at.
// The floor of the chosen style (DEC-CIN7-1) is read off this output. The frames themselves are kept and LOOKED AT.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema-mark-measure.mjs <outdir> [scene,scene,...]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema-mark'), ONLY = process.argv[3] ? process.argv[3].split(',') : null; fs.mkdirSync(OUT, { recursive: true });
const D0 = { 6: 0, 7: 30, 8: 61, 9: 92, 10: 122, 11: 153 }, at = (m, d, h = 0, mm = 0) => (D0[m] + d - 1) * 1440 + h * 60 + mm, PI = Math.PI;
export const SCENES = [
  { name: 'angle-day', t: at(7, 3, 15, 25), place: 'The Angle', dist: 110, height: 14, yaw: -PI / 2 },
  { name: 'ridge-day', t: at(7, 3, 13, 20), place: 'Cemetery Ridge', dist: 110, height: 14, yaw: -PI / 2 },
  { name: 'lrt-day', t: at(7, 2, 17, 40), place: 'Little Round Top', dist: 110, height: 14, yaw: PI * .4 },
  { name: 'wheatfield-day', t: at(7, 2, 17, 45), place: 'The Wheatfield', dist: 110, height: 14, yaw: PI * .6 },
  { name: 'dusk', t: at(7, 3, 19, 30), place: 'Cemetery Ridge', dist: 110, height: 14, yaw: -PI / 2 },
  { name: 'night', t: at(7, 3, 23, 0), place: 'Cemetery Hill', dist: 110, height: 14, yaw: PI * .75 },
  { name: 'haze-4jul', t: at(7, 4, 14, 0), place: 'Seminary Ridge', dist: 110, height: 14, yaw: PI * .5 },
];
export const CANDIDATES = [
  { name: 'full', full: true },
  { name: 'film', style: { alpha: 0.85, r: 3, fill: 0x14, haloW: 1.8, haloA: 0.55, lineW: 1.0 } },
  { name: 'film-a90', style: { alpha: 0.9, r: 3, fill: 0x14, haloW: 1.8, haloA: 0.55, lineW: 1.0 } },
  { name: 'film-a80', style: { alpha: 0.8, r: 3, fill: 0x14, haloW: 1.8, haloA: 0.55, lineW: 1.0 } },
  { name: 'film-a70', style: { alpha: 0.7, r: 3, fill: 0x14, haloW: 1.8, haloA: 0.55, lineW: 1.0 } },
  { name: 'film-h24', style: { alpha: 0.85, r: 3, fill: 0x14, haloW: 2.4, haloA: 0.6, lineW: 1.0 } },
  { name: 'film-w8', style: { alpha: 0.85, r: 3, fill: 0x14, haloW: 1.8, haloA: 0.55, lineW: 0.8 } },
  { name: 'film-r26', style: { alpha: 0.85, r: 2.6, fill: 0x14, haloW: 1.8, haloA: 0.55, lineW: 1.0 } },
  { name: 'nf-a85-h18-w10', style: { alpha: 0.85, r: 3, fill: 0, haloW: 1.8, haloA: 0.55, lineW: 1.0 } },
];
if (import.meta.url === `file://${process.argv[1]}`) {
  const S = await startServer(10799), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1, w: 1280, h: 720 }); const res = { scenes: {}, errors: [], candidates: CANDIDATES }; const save = () => fs.writeFileSync(path.join(OUT, 'measure.json'), JSON.stringify(res, null, 1));
  try {
    await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
    await page.evaluate(() => window.btApp.theatre.ensureGazetteer());
    for (const sc of SCENES) {
      if (ONLY && !ONLY.includes(sc.name)) continue;
      if (!await page.evaluate(n => !!window.btApp.theatre.gazetteerCenter(n), sc.place)) { res.scenes[sc.name] = { skipped: 'place not on the loaded ground' }; continue; }
      await page.evaluate(t => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); }, sc.t); await frames(3);
      // the camera: close to the placed, drawn unit of the most men near the place (so that the men are in the close view, under INDIVIDUAL_MARK_DIST); the one with the most men within 40 m of the first choice
      const foc = await page.evaluate(([name, o]) => {
        const th = window.btApp.theatre, st = th.stage, c = th.gazetteerCenter(name), L = th.layer.units; let best = -1, bd = 1e9;
        for (let k = 0; k < L.length; k++) { if (!st.present[k] || L[k].drawn === false) continue; const w = st.w && st.w.units && st.w.units[k]; if (!w || w.count < 60) continue; const d = Math.hypot(st.cx[k] - c.x, st.cz[k] - c.z); if (d < bd) { bd = d; best = k; } }
        if (best < 0) return null; th.controls.flyTo(th.viewFor(st.cx[best], st.cz[best], o), 0); return { unit: L[best].id, men: st.w.units[best].count, away: Math.round(bd) };
      }, [sc.place, { dist: sc.dist, height: sc.height, yaw: sc.yaw }]);
      if (!foc) { res.scenes[sc.name] = { skipped: 'no unit of 60 men or more placed near ' + sc.place }; console.log('skip', sc.name); save(); continue; }
      await frames(4); await wait(page, 600); await frames(2);
      const shot = async (file) => (await page.screenshot({ path: path.join(OUT, file) })).toString('base64');
      await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = 'hidden'; }); await frames(1);
      const bare = await shot(sc.name + '-bare.png'); await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = ''; });
      await page.evaluate(() => { const o = window.btApp.theatre.overlay; o.filmMark = false; o.markDebug = []; }); await frames(1);
      const info = await page.evaluate(() => { const o = window.btApp.theatre.overlay, r = document.querySelector('#bt-overlay').getBoundingClientRect(), d = o.markDebug; o.markDebug = null; o.filmMark = true; return { n: o.individualsDrawn, ox: r.left, oy: r.top, pts: Array.from(d) }; });
      await shot(sc.name + '-full.png'); fs.writeFileSync(path.join(OUT, 'pts-' + sc.name + '.json'), JSON.stringify({ ox: info.ox, oy: info.oy, pts: info.pts }));
      res.scenes[sc.name] = { focus: foc, candidates: await page.evaluate(async ([bareB64, info, cands]) => {
        const { paintMark, FILM_MARK } = await import('./src/overlay.mjs'); void FILM_MARK;
        const im = new Image(); im.src = 'data:image/png;base64,' + bareB64; await im.decode(); const W = im.width, H = im.height;
        const base = document.createElement('canvas'); base.width = W; base.height = H; const bg = base.getContext('2d', { willReadFrequently: true }); bg.drawImage(im, 0, 0); const A = bg.getImageData(0, 0, W, H);
        const lin = v => { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }, LUM = new Float32Array(256).map((_, i) => lin(i));
        const Y = (d, i) => 0.2126 * LUM[d[i]] + 0.7152 * LUM[d[i + 1]] + 0.0722 * LUM[d[i + 2]];
        const lab = (d, i) => { const r = LUM[d[i]], g = LUM[d[i + 1]], b = LUM[d[i + 2]], x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047, y = 0.2126 * r + 0.7152 * g + 0.0722 * b, z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883, f = t => t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116; return [116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))]; };
        const all = []; for (let k = 0; k < info.pts.length; k += 2) all.push([info.pts[k] + info.ox, info.pts[k + 1] + info.oy]);
        const uniq = []; { const seen = new Set(); for (const p of all) { const key = Math.round(p[0] * 2) + ',' + Math.round(p[1] * 2); if (!seen.has(key)) { seen.add(key); uniq.push(p); } } }
        // thinned to isolated marks (at least 14 px apart), over the men's region
        const iso = []; for (const p of uniq) { if (p[0] < 6 || p[1] < 6 || p[0] > W - 6 || p[1] > H - 6) continue; let ok = true; for (const q of iso) if (Math.abs(q[0] - p[0]) < 14 && Math.abs(q[1] - p[1]) < 14) { ok = false; break; } if (ok) iso.push(p); }
        const halo = (c, w) => { c.setLineDash([]); c.strokeStyle = 'rgba(8,10,18,.6)'; c.lineWidth = w; c.stroke(); c.lineWidth = 1.4; };
        const paint = (pts, F) => { const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const c = cv.getContext('2d', { willReadFrequently: true }); const r = F ? F.r : 3; c.beginPath(); for (const [x, y] of pts) { c.moveTo(x, y - r); c.lineTo(x + r * .95, y + r * .8); c.lineTo(x - r * .95, y + r * .8); c.closePath(); } paintMark(c, F, halo); const o = c.getImageData(0, 0, W, H).data, M = new Uint8ClampedArray(A.data); for (let i = 0; i < M.length; i += 4) { const a = o[i + 3] / 255; if (a > 0) { M[i] = M[i] * (1 - a) + o[i] * a; M[i + 1] = M[i + 1] * (1 - a) + o[i + 1] * a; M[i + 2] = M[i + 2] * (1 - a) + o[i + 2] * a; } } return M; };
        const q = (a, p) => { if (!a.length) return null; const s = [...a].sort((x, y) => x - y); return +s[Math.min(s.length - 1, Math.floor(p * s.length))].toFixed(3); };
        const out = {};
        for (const cd of cands) {
          const F = cd.full ? null : cd.style, Mi = paint(iso, F), peaks = [], des = []; const R = 4;
          for (const [px, py] of iso) { const cx = Math.round(px), cy = Math.round(py); let peak = 1, sumE = 0, cnt = 0; for (let y = cy - R; y <= cy + R; y++) for (let x = cx - R; x <= cx + R; x++) { const i = (y * W + x) * 4, y1 = Y(A.data, i), y2 = Y(Mi, i), ratio = (Math.max(y1, y2) + 0.05) / (Math.min(y1, y2) + 0.05); if (ratio > peak) peak = ratio; const l1 = lab(A.data, i), l2 = lab(Mi, i); sumE += Math.hypot(l1[0] - l2[0], l1[1] - l2[1], l1[2] - l2[2]); cnt++; } peaks.push(peak); des.push(sumE / cnt); }
          // dense: every man (deduplicated centres), the mean colour difference over the pixels within 4 px of a mark
          const Md = paint(uniq.filter(p => p[0] > 4 && p[1] > 4 && p[0] < W - 4 && p[1] < H - 4), F), cov = new Uint8Array(W * H); for (const [px, py] of uniq) { const cx = Math.round(px), cy = Math.round(py); for (let y = cy - 4; y <= cy + 4; y++) for (let x = cx - 4; x <= cx + 4; x++) if (x >= 0 && y >= 0 && x < W && y < H) cov[y * W + x] = 1; }
          let sE = 0, nE = 0, sR = 0; for (let p = 0; p < W * H; p++) if (cov[p]) { const i = p * 4, l1 = lab(A.data, i), l2 = lab(Md, i); sE += Math.hypot(l1[0] - l2[0], l1[1] - l2[1], l1[2] - l2[2]); const y1 = Y(A.data, i), y2 = Y(Md, i); sR += (Math.max(y1, y2) + 0.05) / (Math.min(y1, y2) + 0.05); nE++; }
          out[cd.name] = { isolatedMarks: iso.length, peakRatio: { p10: q(peaks, 0.1), median: q(peaks, 0.5), min: q(peaks, 0) }, shareAtLeast3: +(peaks.filter(v => v >= 3).length / Math.max(1, peaks.length)).toFixed(3), isoDeltaE: { median: q(des, 0.5) }, dense: { menMarked: uniq.length, regionPx: nE, meanDeltaE: +(sE / Math.max(1, nE)).toFixed(2), meanRatio: +(sR / Math.max(1, nE)).toFixed(2) } };
        }
        let ym = 0, c2 = 0; for (let i = 0; i < A.data.length; i += 68) { ym += Y(A.data, i); c2++; } out.frameMeanLum = +(ym / c2).toFixed(4);
        return out;
      }, [bare, info, CANDIDATES])};
      const r = res.scenes[sc.name].candidates; console.log('scene', sc.name, JSON.stringify(foc), 'full iso p10', r.full.peakRatio.p10, 'film', r['film'].peakRatio.p10, 'lum', r.frameMeanLum); save();
    }
  } catch (e) { res.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
  res.console = (log.errors || []).slice(0, 20); save(); await ctx.close(); await B.close(); await S.close();
}
