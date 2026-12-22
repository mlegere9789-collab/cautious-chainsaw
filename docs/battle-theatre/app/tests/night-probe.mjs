// Night probe: the frames of gate Q10 (sky.spec.mjs: placeholder units in view, 1280 x 720, history stub) saved as pictures with their luminance statistics, for a person to look at.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/night-probe.mjs <outdir> [d:h:m,...]      e.g. 3:22:0,3:23:30      (OPEN=1: camera above the crowns; ADAPT=off: low-light adaptation off)
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/night-probe'), TIMES = (process.argv[3] || '3:13:30,3:20:30,3:22:0,3:23:30,4:1:0,4:2:30').split(',').map(s => s.split(':').map(Number)); fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm; const region = { x: 440, y: 70, width: 820, height: 560 };
const S = await startServer(10798), B = await launch(), { ctx, page } = await open(B, S.base, { history: 'stub', w: 1280, h: 720 }); const res = {};
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(() => window.btApp.setTime(46890)); await frames(3);
  await page.evaluate(() => { const a = window.btApp, th = a.theatre, st = a.stage; const i = st.w.units.findIndex((u, k) => st.present[k] && u.kind === 'line' && u.team === 0 && k > 8); th.controls.flyTo(th.viewFor(st.cx[i], st.cz[i], { dist: 55, height: 7 }), 0); }); await frames(3);
  if (process.env.OPEN) {      // the same view lifted above the tree crowns it would sit in (src/director.mjs canopyIndex): the gate's own camera stands inside a crown, where there is nothing to see
    const o = await page.evaluate(async () => { const a = window.btApp, th = a.theatre, st = a.stage, m = await import('./src/director.mjs'), tr = th.vegetation && th.vegetation.trees && th.vegetation.trees(); if (!tr) return { error: 'no trees' }; const can = m.canopyIndex(tr, th.T.h.bind(th.T)); const i = st.w.units.findIndex((u, k) => st.present[k] && u.kind === 'line' && u.team === 0 && k > 8); const v = th.viewFor(st.cx[i], st.cz[i], { dist: 55, height: 7 }), top = can(v.x, v.z); if (top > -Infinity) { v.y = Math.max(v.y, top + 4); v.pitch = Math.atan2(th.T.h(st.cx[i], st.cz[i]) + 3 - v.y, Math.hypot(st.cx[i] - v.x, st.cz[i] - v.z)); } th.controls.flyTo(v, 0); return { i, top, y: v.y }; });
    console.log('open view', JSON.stringify(o)); await frames(4);
  }
  if (process.env.ADAPT === 'off') await page.evaluate(() => { window.btApp.theatre.state.settings.nightAdapt = false; });     // ADAPT=off: the earlier exposure (the low-light adaptation switched off in Settings), for before/after pictures
  for (const [d, h, m] of TIMES) {
    await page.locator('#bt-slider').fill(String(Math.floor(minOf(7, d, h, m)))); await page.evaluate(() => document.activeElement && document.activeElement.blur()); await frames(6);
    const buf = await page.screenshot({ clip: region, path: path.join(OUT, `n-${d}-${h}-${m}.png`) });
    res[`${d}/${h}:${m}`] = await page.evaluate(async b64 => { const bm = await createImageBitmap(await (await fetch('data:image/png;base64,' + b64)).blob()), c = new OffscreenCanvas(bm.width, bm.height), g = c.getContext('2d'); g.drawImage(bm, 0, 0); const dd = g.getImageData(0, 0, bm.width, bm.height).data, n = dd.length / 4, hh = new Uint32Array(256); let sum = 0, dark = 0; for (let i = 0; i < dd.length; i += 4) { const y = Math.round(.2126 * dd[i] + .7152 * dd[i + 1] + .0722 * dd[i + 2]); hh[y]++; sum += y; if (y < 8) dark++; } const pc = p => { let a = 0; for (let k = 0; k < 256; k++) { a += hh[k]; if (a >= p * n) return k; } return 255; }; const p5 = pc(.05), p95 = pc(.95); const th = window.btApp.theatre; return { mean: +(sum / n).toFixed(1), p5, p95, dark: +(dark / n).toFixed(4), michelson: +((p95 - p5) / (p95 + p5)).toFixed(3), exposure: +th.light.exposure.toFixed(3), lum: +th.light.lum.toFixed(3), sunAlt: +th.sample.sunAlt.toFixed(1), moon: th.sample.moonUp ? [+th.sample.moonAlt.toFixed(0), +th.sample.moonIllum.toFixed(0)] : null }; }, buf.toString('base64'));
    console.log(`${d}/${h}:${m}`, JSON.stringify(res[`${d}/${h}:${m}`]));
  }
} catch (e) { console.error(e); res.error = String(e && e.stack || e).slice(0, 600); }
fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
