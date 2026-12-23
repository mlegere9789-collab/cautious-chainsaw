// tools/accept/lib/gpu_shots.mjs - the Battle Theatre frame set shared by the real-GPU kit (tools/accept/real_gpu_kit.mjs) and the software-GL review
// (docs/accept/SOFTWARE-GL-REVIEW-2026-12-24.md). One page for every shot; the camera is moved and the clock is set, nothing is added to the product.
// Each shot is captured at deviceScaleFactor 1, then measured: luminance of the frame (mean, 5th/50th/95th percentile, share of near-black pixels, Michelson
// contrast) and, over a window of real frames, the theatre's own frame-time record (btApp.perf()), the renderer's per-frame counts and the console.
// The rows of the kit that read this file use ONLY the thresholds that already exist: tools/accept/thresholds.json (frame time) and the Q10 numbers of
// docs/battle-theatre/app/tests/sky.spec.mjs (mean 24, p5 6, under 2 percent near black, contrast 0.2). Nothing is invented here.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const REPO = path.resolve(HERE, '..', '..', '..');
export const BT_TESTS = path.join(REPO, 'docs', 'battle-theatre', 'app', 'tests');
const PI = Math.PI;
export const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
export const novOf = (d, h = 0, mm = 0) => (153 + d - 1) * 1440 + h * 60 + mm;

/** Q10 numbers of sky.spec.mjs (night is night but never black). These are the gate's own; the kit does not choose them. */
export const Q10 = { meanMin: 24, p5Min: 6, darkShareMax: 0.02, michelsonMin: 0.2 };

/**
 * kind: unit (aimed at a regiment: dist/height/rel as in cinema15-shots), point (at: [x, z, heading]), monument (picked from the Views panel),
 * default (the normal view with the overlay: map labels and the gap tray), gaz (a gazetteer place, epilogue chapter).
 * what: the question the frame answers (printed in the report); night: Q10 applies; heavy: the frame-time row applies (dense crowd / smoke / far crowns).
 */
export const SHOTS = [
  { name: 'day-mass-ridge',     what: 'day, a whole division on Cemetery Ridge from above (sky, ground, crowd, trees together)', kind: 'unit', t: minOf(7, 3, 12, 50), unit: 'us-2c-2d-hall-19ma', dist: 650, height: 220, rel: PI * .5, film: true, fov: 34, heavy: true },
  { name: 'dusk-early',         what: 'dusk, one brigade close (the light is going; units must stay readable)', kind: 'unit', t: minOf(7, 2, 19, 25), unit: 'cs-2c-early-hays', dist: 120, height: 22, rel: PI * .8, film: true },
  { name: 'night-9jul',         what: 'night: luminance floor (gate Q10)', kind: 'unit', t: minOf(7, 9, 22, 0), unit: 'us-12c-2d-kane-111pa', dist: 150, height: 30, rel: PI * .8, film: true, night: true },
  { name: 'night-lrt',          what: 'night, Little Round Top: luminance floor (gate Q10)', kind: 'unit', t: minOf(7, 2, 22, 0), unit: 'us-5c-art-5usd', dist: 150, height: 28, rel: PI * .6, film: true, night: true },
  { name: 'smoke-cannonade',    what: 'cannonade smoke at film distance (marked smoke volume)', kind: 'unit', t: minOf(7, 3, 13, 12), unit: 'us-2c-2d-hall-19ma', dist: 120, height: 14, rel: PI * .7, film: true, heavy: true },
  { name: 'smoke-high',         what: 'cannonade smoke from above (whole bank, many far crowns)', kind: 'unit', t: minOf(7, 3, 13, 12), unit: 'us-2c-2d-hall-19ma', dist: 420, height: 160, rel: PI * .7, film: true, heavy: true },
  { name: 'dense-line-distance', what: 'a dense line at distance (Pickett-Pettigrew advance; billboards and groups)', kind: 'unit', t: minOf(7, 3, 15, 8), unit: 'cs-1c-pickett-kemper-7va', dist: 700, height: 260, rel: PI * .55, film: true, fov: 34, heavy: true },
  { name: 'close-crowd',        what: 'a close crowd: individual men, no overlay', kind: 'unit', t: minOf(7, 2, 17, 5), unit: 'us-3c-1d-trobriand-5mi', dist: 40, height: 3, rel: 0, film: true, noOverlay: true },
  { name: 'far-horizon',        what: 'the far horizon: far crowns, haze, ground edge', kind: 'unit', t: minOf(7, 3, 12, 50), unit: 'us-2c-2d-hall-19ma', dist: 2200, height: 90, rel: PI * .5, film: true, fov: 50, heavy: true },
  { name: 'monument',           what: 'a later memorial (marked as 1863-absent), flown to from the Views panel', kind: 'monument', t: minOf(7, 3, 12, 0), match: 'Pennsylvania|High Water|Copse', film: false },
  { name: 'map-overlay',        what: 'the normal view: map overlay, unit labels, the clock, label legibility', kind: 'default', t: minOf(7, 3, 13, 30), film: false },
  { name: 'gap-tray',           what: 'the Evidence-Gap tray (the visible marked gap required by law clause 7)', kind: 'default', t: minOf(7, 1, 12, 0), film: false, gapTray: true },
  { name: 'g6-steep-cover',     what: 'G6: ground cover where it meets steep ground (cracks, seams between two grounds)', kind: 'point', t: minOf(7, 3, 12, 0), at: [1765, 1206, 0.6], dist: 30, height: 9, rel: 0, film: true, noOverlay: true },
  { name: 'g6-november-fields', what: 'G6: November shadows and the hard edges of ploughed fields and woodlot floors', kind: 'gaz', t: novOf(19, 12, 0), place: 'Evergreen Cemetery gatehouse', dist: 300, height: 50, yaw: PI * .75, film: true, chapter: 'epilogue' },
];

const num = (x, d = 1) => (x == null || !Number.isFinite(x) ? null : +x.toFixed(d));

/** luminance statistics of a PNG/JPEG buffer, decoded by the browser (same method as sky.spec.mjs) */
export async function lumaStats(decodePage, buf, mime = 'image/png', crop = null) {
  return decodePage.evaluate(async ([b64, mime, crop]) => {
    const blob = await (await fetch(`data:${mime};base64,` + b64)).blob(), bm = crop ? await createImageBitmap(blob, crop.x, crop.y, crop.w, crop.h) : await createImageBitmap(blob);
    const c = new OffscreenCanvas(bm.width, bm.height), g = c.getContext('2d'); g.drawImage(bm, 0, 0);
    const d = g.getImageData(0, 0, bm.width, bm.height).data, n = d.length / 4, h = new Uint32Array(256); let sum = 0, dark = 0, white = 0;
    for (let i = 0; i < d.length; i += 4) { const y = Math.round(.2126 * d[i] + .7152 * d[i + 1] + .0722 * d[i + 2]); h[y]++; sum += y; if (y < 8) dark++; if (d[i] > 250 && d[i + 1] > 250 && d[i + 2] > 250) white++; }
    const pc = (p) => { let a = 0; for (let k = 0; k < 256; k++) { a += h[k]; if (a >= p * n) return k; } return 255; };
    const p5 = pc(.05), p95 = pc(.95);
    return { w: bm.width, h: bm.height, mean: sum / n, p5, p50: pc(.5), p95, dark: dark / n, white: white / n, michelson: (p95 - p5) / (p95 + p5 + 1e-6) };
  }, [buf.toString('base64'), mime, crop]);
}

/** mean absolute difference (0..255, over R, G and B) and the share of pixels that differ by more than 24 in any channel, of two PNG buffers of the same size, decoded by the browser `page` */
export async function meanAbsDiff(page, bufA, bufB) {
  return page.evaluate(async ([a64, b64]) => {
    const load = async (b) => { const bm = await createImageBitmap(await (await fetch('data:image/png;base64,' + b)).blob()); const c = new OffscreenCanvas(bm.width, bm.height), g = c.getContext('2d'); g.drawImage(bm, 0, 0); return { w: bm.width, h: bm.height, d: g.getImageData(0, 0, bm.width, bm.height).data }; };
    const A = await load(a64), B = await load(b64); if (A.w !== B.w || A.h !== B.h) return { error: `sizes differ: ${A.w}x${A.h} against ${B.w}x${B.h}` };
    let sum = 0, over = 0; const n = A.w * A.h;
    for (let i = 0; i < A.d.length; i += 4) { const r = Math.abs(A.d[i] - B.d[i]), g = Math.abs(A.d[i + 1] - B.d[i + 1]), b = Math.abs(A.d[i + 2] - B.d[i + 2]); sum += r + g + b; if (r > 24 || g > 24 || b > 24) over++; }
    return { meanAbs: sum / (3 * n), over24: over / n, w: A.w, h: A.h };
  }, [bufA.toString('base64'), bufB.toString('base64')]);
}

/** Q10 on one measured frame: returns the list of the numbers that are outside the gate's window (empty = inside) */
export function q10Misses(s) {
  const m = [];
  if (s.mean < Q10.meanMin) m.push(`mean ${s.mean.toFixed(1)} < ${Q10.meanMin}`);
  if (s.p5 < Q10.p5Min) m.push(`p5 ${s.p5} < ${Q10.p5Min}`);
  if (s.dark > Q10.darkShareMax) m.push(`near-black share ${(s.dark * 100).toFixed(1)}% > ${Q10.darkShareMax * 100}%`);
  if (s.michelson < Q10.michelsonMin) m.push(`contrast ${s.michelson.toFixed(2)} < ${Q10.michelsonMin}`);
  return m;
}

/**
 * Capture the frames. opts: { out, only, fmt ('png'|'jpeg'), perfFrames (frames in the timing window, 0 = none), api ('webgl2'|'webgpu'|null), port, w, h, say }
 * Uses the Battle Theatre test library (static server, system Chrome, console capture) so that the launch flags, the software fallback and the renderer
 * string are exactly those of the repository's own specs. BT_GL=gpu makes launch() refuse to fall back to software.
 */
export async function captureShots(opts = {}) {
  const lib = await import(path.join(BT_TESTS, 'lib.mjs'));
  const { startServer, launch, open, enter, wait, RENDER } = lib;
  const out = path.resolve(opts.out), fmt = opts.fmt || 'png', ext = fmt === 'png' ? 'png' : 'jpg', mime = fmt === 'png' ? 'image/png' : 'image/jpeg';
  const say = opts.say || ((m) => console.log(m));
  fs.mkdirSync(out, { recursive: true });
  const only = opts.only && opts.only.length ? new Set(opts.only) : null;
  const S = await startServer(opts.port || 10760), B = await launch();
  const res = { renderer: RENDER.renderer, software: !!RENDER.software, webgpu: RENDER.webgpu, api: null, w: opts.w || 1440, h: opts.h || 900, shots: {}, errors: [], console: null, startedAt: new Date().toISOString() };
  const { ctx, page, log } = await open(B, S.base, { scale: 1, w: res.w, h: res.h, extra: opts.api ? 'api=' + opts.api : '' });
  const decode = await ctx.newPage(); await decode.goto('about:blank');
  const frames = (n) => page.evaluate((n) => window.btApp.frames(n), n);
  try {
    await enter(page, opts.enterTimeout || 180000);
    res.api = await page.evaluate(() => window.btApp.api);
    res.adapter = await page.evaluate(() => { const a = window.btApp; return a.host && a.host.info ? a.host.info : null; });
    await page.evaluate(() => window.btApp.theatre.ensureGazetteer && window.btApp.theatre.ensureGazetteer());
    for (const s of SHOTS) {
      if (only && !only.has(s.name)) continue;
      const rec = { what: s.what, night: !!s.night, heavy: !!s.heavy };
      res.shots[s.name] = rec;
      try {
        await page.evaluate(([t, film, chapter]) => { const th = window.btApp.theatre; th.setCinema(!!film); th.setTime(t, { chapter: chapter || 'battle' }); }, [s.t, !!s.film, s.chapter || null]);
        await frames(3);
        if (s.kind === 'unit') {
          const info = await page.evaluate(([id, dist, height, rel, fov]) => {
            const th = window.btApp.theatre, st = th.stage, U = th.layer.units, k = U.findIndex((u) => u.id === id);
            if (k < 0) return { err: 'no unit ' + id };
            let x = st.cx[k], z = st.cz[k], hd = st.ch[k], n = st.present[k] ? 1 : 0;
            if (!n) { let sx = 0, sz = 0, sc = 0, ss = 0; for (let j = 0; j < U.length; j++) if (st.present[j] && U[j].id.startsWith(id + '-')) { sx += st.cx[j]; sz += st.cz[j]; sc += Math.cos(st.ch[j]); ss += Math.sin(st.ch[j]); n++; } if (n) { x = sx / n; z = sz / n; hd = Math.atan2(ss, sc); } }
            if (!n) return { err: 'nothing of this unit is drawn at this minute' };
            const v = th.viewFor(x, z, { dist, height, yaw: hd + rel }); if (fov) v.fov = fov; th.controls.flyTo(v, 0); return { x: Math.round(x), z: Math.round(z), heading: +hd.toFixed(2) };
          }, [s.unit, s.dist, s.height, s.rel, s.fov || 0]);
          if (info.err) { rec.error = info.err; res.errors.push(`${s.name}: ${info.err}`); continue; }
          Object.assign(rec, info);
        } else if (s.kind === 'point') {
          await page.evaluate(([at, dist, height, rel]) => { const th = window.btApp.theatre; th.controls.flyTo(th.viewFor(at[0], at[1], { dist, height, yaw: at[2] + rel }), 0); }, [s.at, s.dist, s.height, s.rel]);
        } else if (s.kind === 'gaz') {
          const r = await page.evaluate(([name, dist, height, yaw]) => { const th = window.btApp.theatre, c = th.gazetteerCenter(name); if (!c) return { err: 'no place ' + name }; th.controls.flyTo(th.viewFor(c.x, c.z, { dist, height, yaw }), 0); return { x: Math.round(c.x), z: Math.round(c.z) }; }, [s.place, s.dist, s.height, s.yaw]);
          if (r.err) { rec.error = r.err; res.errors.push(`${s.name}: ${r.err}`); continue; }
          Object.assign(rec, r);
        } else if (s.kind === 'default') {
          await page.evaluate(() => window.btApp.theatre.setView('overview', true));
        } else if (s.kind === 'monument') {
          const r = await page.evaluate(([re]) => { const th = window.btApp.theatre, B = th.bookmarks.monuments, m = B.find((x) => new RegExp(re, 'i').test(x.name)) || B[0], M = th.sitePlaces && th.sitePlaces.memorials; if (!M) return { err: 'the later-memorial layer is not loaded' }; M.setOn(true); M.select(m.no); M.flyTo(m.no); return { monument: m.name, no: m.no, layerOn: M.isOn() }; }, [s.match || '^$']);
          if (r.err) { rec.error = r.err; res.errors.push(`${s.name}: ${r.err}`); continue; }
          Object.assign(rec, r);
        }
        await frames(6); await wait(page, 1200); await frames(3);
        if (s.noOverlay) { await page.evaluate(() => { const o = document.querySelector('#bt-overlay'); if (o) o.style.visibility = 'hidden'; }); await frames(2); }
        if (opts.perfFrames) { await page.evaluate(() => window.btApp.resetPerf()); await frames(opts.perfFrames); rec.perf = await page.evaluate(() => { const q = window.btApp.perf(); return q ? { frames: q.frames, p50: q.p50, p95: q.p95, p99: q.p99, max: q.max, cpuP95: q.cpuP95, gpuP95: q.gpuP95 ?? null } : null; }); }
        const file = path.join(out, `${s.name}.${ext}`);
        const buf = await page.screenshot({ path: file, type: fmt, ...(fmt === 'jpeg' ? { quality: 88 } : {}) });
        rec.file = path.relative(REPO, file).split(path.sep).join('/');
        // the film view's black bars above and below the picture (overlay.insetTop) are not part of the picture: every luminance number is taken over the picture alone
        const inset = Math.max(0, Math.round(await page.evaluate(() => (window.btApp.theatre.overlay && window.btApp.theatre.overlay.insetTop) || 0))), crop = inset > 0 ? { x: 0, y: inset, w: res.w, h: res.h - 2 * inset } : null; rec.inset = inset;
        rec.luma = await lumaStats(decode, buf, mime, crop);
        // the 3D canvas ALONE (every other element hidden): a canvas that holds one flat colour is a renderer that drew nothing (a lost WebGPU device, a failed swap chain), which the overlay and panels on top would hide
        try {
          await page.evaluate(() => { const c = window.btApp.host && window.btApp.host.canvas; if (c) c.setAttribute('data-kit-scene', '1'); });
          const sty = await page.addStyleTag({ content: '*{visibility:hidden !important}[data-kit-scene]{visibility:visible !important}' }); await frames(2);
          const sbuf = await page.screenshot({ type: 'png', path: path.join(out, `${s.name}.scene.png`) }); await sty.evaluate((n) => n.remove()); rec.sceneFile = path.relative(REPO, path.join(out, `${s.name}.scene.png`)).split(path.sep).join('/');
          rec.scene = await lumaStats(decode, sbuf, 'image/png', crop); for (const k of Object.keys(rec.scene)) rec.scene[k] = num(rec.scene[k], 4);
        } catch (e) { rec.scene = null; rec.sceneError = String(e && e.message || e).slice(0, 160); }
        for (const k of Object.keys(rec.luma)) rec.luma[k] = num(rec.luma[k], 4);
        rec.counts = await page.evaluate(() => {
          const a = window.btApp, th = a.theatre, rs = th.rs || {}, v = th.vegetation, vs = v && (typeof v.status === 'function' ? v.status() : v.stat) || null, ov = th.overlay || {};
          return { soldiers: a.stats && a.stats.soldiers, nearFoot: rs.nearFoot, midFoot: rs.midFoot, farFoot: rs.farFoot, tris: rs.tris, veg: vs, gapTray: ov.gapTray || null, gapTrayCompact: ov.gapTrayCompact ?? null, labelsPlaced: ov.labelsPlaced ?? null, labelsSkipped: ov.labelsSkipped ?? null };
        });
        if (s.noOverlay) await page.evaluate(() => { const o = document.querySelector('#bt-overlay'); if (o) o.style.visibility = ''; });
        say(`  ${s.name}: mean luma ${rec.luma.mean}, near-black ${(rec.luma.dark * 100).toFixed(1)}%${rec.perf ? `, p95 ${num(rec.perf.p95)} ms` : ''}`);
      } catch (e) { rec.error = String(e && e.message || e).slice(0, 300); res.errors.push(`${s.name}: ${rec.error}`); say(`  ${s.name}: ERROR ${rec.error}`); }
    }
  } catch (e) { res.errors.push('session: ' + String(e && e.stack || e).slice(0, 800)); }
  res.console = { errors: (log.errors || []).slice(0, 40), pageerrors: (log.pageerrors || []).slice(0, 20), failed: (log.failed || []).slice(0, 20), warnings: (log.warnings || []).slice(0, 20) };
  res.finishedAt = new Date().toISOString();
  try { await ctx.close(); } catch { /* gone */ } try { await B.close(); } catch { /* gone */ } try { await S.close(); } catch { /* gone */ }
  return res;
}
