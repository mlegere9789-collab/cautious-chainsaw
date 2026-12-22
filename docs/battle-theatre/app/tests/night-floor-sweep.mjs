// Q10 investigation (2026-12-20, round 3): what does the night-floor setting (Settings, 0.15 to 0.6, default 0.34) do to the frame mean at the night times where the gate's mean-24 assertion fails with a valid
// (above-the-crowns) camera? (The settings panel is closed before each frame is taken: an open panel covers part of the measured region.) Reports only; it asserts nothing and no constant is changed. The camera is the open fixture of sky.spec.mjs (mirrored here, not imported: that file runs its tests on import).
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/night-floor-sweep.mjs <out.json> [d:h:m,...] [floor,...]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/night-floor-sweep.json'), TIMES = (process.argv[3] || '3:22:0,9:0:30,3:21:15').split(',').map(s => s.split(':').map(Number)), FLOORS = (process.argv[4] || '0.34,0.38,0.42,0.46,0.5').split(',').map(Number);
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm, region = { x: 440, y: 70, width: 820, height: 560 };
const S = await startServer(10797), B = await launch(), { ctx, page } = await open(B, S.base, { history: 'stub', w: 1280, h: 720 }); const res = [];
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(() => window.btApp.setTime(46890)); await frames(3);
  await page.evaluate(async () => { const a = window.btApp, th = a.theatre, st = a.stage, m = await import('./src/director.mjs'), tr = th.vegetation.trees(), can = m.canopyIndex(tr, th.T.h.bind(th.T)), i = st.w.units.findIndex((u, k) => st.present[k] && u.kind === 'line' && u.team === 0 && k > 8), v = th.viewFor(st.cx[i], st.cz[i], { dist: 55, height: 7 }), top = can(v.x, v.z); if (top > -Infinity) { v.y = Math.max(v.y, top + 4); v.pitch = Math.atan2(th.T.h(st.cx[i], st.cz[i]) + 3 - v.y, Math.hypot(st.cx[i] - v.x, st.cz[i] - v.z)); } th.controls.flyTo(v, 0); }); await frames(3);
  const stats = async buf => page.evaluate(async b64 => { const bm = await createImageBitmap(await (await fetch('data:image/png;base64,' + b64)).blob()), c = new OffscreenCanvas(bm.width, bm.height), g = c.getContext('2d'); g.drawImage(bm, 0, 0); const d = g.getImageData(0, 0, bm.width, bm.height).data, n = d.length / 4, h = new Uint32Array(256); let sum = 0, dark = 0; for (let i = 0; i < d.length; i += 4) { const y = Math.round(.2126 * d[i] + .7152 * d[i + 1] + .0722 * d[i + 2]); h[y]++; sum += y; if (y < 8) dark++; } const pc = p => { let a = 0; for (let k = 0; k < 256; k++) { a += h[k]; if (a >= p * n) return k; } return 255; }; const p5 = pc(.05), p95 = pc(.95); return { mean: +(sum / n).toFixed(1), p5, p95, dark: +(dark / n).toFixed(4), michelson: +((p95 - p5) / (p95 + p5 + 1e-6)).toFixed(3) }; }, buf.toString('base64'));
  for (const [d, h, m] of TIMES) {
    await page.locator('#bt-slider').fill(String(Math.floor(minOf(7, d, h, m)))); await page.evaluate(() => document.activeElement && document.activeElement.blur()); await frames(6);
    const env = await page.evaluate(() => { const th = window.btApp.theatre, s = th.sample; return { sunAlt: +s.sunAlt.toFixed(1), moonUp: s.moonUp, moonAlt: +s.moonAlt.toFixed(1), moonIllum: +s.moonIllum.toFixed(0), nightLux: th.light.nightLux, lum: +th.light.lum.toFixed(3) }; });
    const row = { t: `${d} Jul ${h}:${String(m).padStart(2, '0')}`, env, floors: [] };
    for (const f of FLOORS) { await page.click('[data-panel=settings]'); await page.locator('#st-floor').fill(String(f)); await page.keyboard.press('Escape'); await page.evaluate(() => document.activeElement && document.activeElement.blur()); await frames(8); const s = await stats(await page.screenshot({ clip: region })), ex = await page.evaluate(() => +window.btApp.theatre.light.exposure.toFixed(3)); row.floors.push({ floor: f, exposure: ex, ...s }); console.log(row.t, f, JSON.stringify({ exposure: ex, ...s })); }
    await page.click('[data-panel=settings]'); await page.locator('#st-floor').fill('0.34'); await page.keyboard.press('Escape'); res.push(row);
  }
} catch (e) { console.error(e); res.push({ error: String(e && e.stack || e).slice(0, 500) }); }
fs.writeFileSync(OUT, JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
