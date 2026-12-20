// Night sweep: the same frames and the same statistics as the first test of sky.spec.mjs (Gate Q10), at every night time of that test, WITHOUT stopping at the first failure and without asserting,
// so that two builds can be compared frame by frame (before and after a change to the grade). Writes results-night-sweep.json (BT_OUT). Not a gate: sky.spec.mjs stays the gate.
// [sky.spec.mjs header follows] Gate Q10 (night visibility) and the sky: at night times the rendered frame keeps a minimum luminance and contrast with the placeholder units in view, the sky is
// dimmed (not blackened), and the light direction follows the project's sun and moon table. The luminance floor is a parameter (Settings).
//   node --test docs/battle-theatre/app/tests/sky.spec.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { startServer, launch, open, enter, outFile } from './lib.mjs';

let S, B, page, ctx, log; const rows = [];
test.before(async () => { S = await startServer(10788); B = await launch(); ({ ctx, page, log } = await open(B, S.base, { history: 'stub', w: 1280, h: 720 })); await enter(page); });
test.after(async () => { fs.writeFileSync(outFile('results-night-sweep.json'), JSON.stringify(rows, null, 1)); await ctx.close(); await B.close(); await S.close(); });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const frames = n => page.evaluate(n => window.btApp.frames(n), n);
const region = { x: 440, y: 70, width: 820, height: 560 };
async function lumaStats(buf) {
  return page.evaluate(async b64 => { const bm = await createImageBitmap(await (await fetch('data:image/png;base64,' + b64)).blob()); const c = new OffscreenCanvas(bm.width, bm.height), g = c.getContext('2d'); g.drawImage(bm, 0, 0); const d = g.getImageData(0, 0, bm.width, bm.height).data, n = d.length / 4, h = new Uint32Array(256); let sum = 0, dark = 0;
    for (let i = 0; i < d.length; i += 4) { const y = Math.round(.2126 * d[i] + .7152 * d[i + 1] + .0722 * d[i + 2]); h[y]++; sum += y; if (y < 8) dark++; } const pc = p => { let a = 0; for (let k = 0; k < 256; k++) { a += h[k]; if (a >= p * n) return k; } return 255; };
    const p5 = pc(.05), p95 = pc(.95); return { mean: sum / n, p5, p50: pc(.5), p95, dark: dark / n, michelson: (p95 - p5) / (p95 + p5 + 1e-6) }; }, buf.toString('base64'));
}
async function at(t) { await page.locator('#bt-slider').fill(String(Math.floor(t))); await page.evaluate(() => document.activeElement && document.activeElement.blur()); await frames(6); return page.screenshot({ clip: region }); }
async function lookAtUnits() {
  await page.evaluate(() => { const a = window.btApp, th = a.theatre, st = a.stage; a.setTime(46890); }); await frames(3);
  await page.evaluate(() => { const a = window.btApp, th = a.theatre, st = a.stage; const i = st.w.units.findIndex((u, k) => st.present[k] && u.kind === 'line' && u.team === 0 && k > 8); th.controls.flyTo(th.viewFor(st.cx[i], st.cz[i], { dist: 55, height: 7 }), 0); }); await frames(3);
}

test('night sweep (no assertions)', async () => {
  await lookAtUnits(); const day = await lumaStats(await at(minOf(7, 3, 13, 30)));
  rows.push({ t: 'day 3 Jul 13:30', ...Object.fromEntries(Object.entries(day).map(([k, v]) => [k, +v.toFixed(3)])) });
  const times = [[7, 3, 20, 30], [7, 3, 22, 0], [7, 3, 23, 30], [7, 4, 1, 0], [7, 4, 2, 30], [7, 4, 3, 30], [7, 2, 0, 30], [7, 2, 23, 0], [7, 6, 1, 30], [7, 9, 0, 30]];
  for (const [m, d, h, mm] of times) {
    const s = await lumaStats(await at(minOf(m, d, h, mm))), env = await page.evaluate(() => { const th = window.btApp.theatre, sm = th.sample; return { sunAlt: sm.sunAlt, moonAlt: sm.moonAlt, moonIllum: sm.moonIllum, moonUp: sm.moonUp, exposure: th.light.exposure }; });
    rows.push({ t: `${d} Jul ${String(h).padStart(2, '0')}:${String(mm).padStart(2, '0')}`, sunAlt: +env.sunAlt.toFixed(1), moonUp: env.moonUp, moonAlt: +env.moonAlt.toFixed(1), moonIllum: +env.moonIllum.toFixed(0), exposure: +env.exposure.toFixed(2), ...Object.fromEntries(Object.entries(s).map(([k, v]) => [k, +v.toFixed(3)])) });
    console.log(`# ${d} Jul ${String(h).padStart(2, '0')}:${String(mm).padStart(2, '0')} moon ${env.moonUp ? env.moonAlt.toFixed(0) + 'deg ' + env.moonIllum.toFixed(0) + '%' : 'down'} mean ${s.mean.toFixed(1)} p5 ${s.p5} contrast ${s.michelson.toFixed(2)} near-black ${(s.dark * 100).toFixed(1)}%`);
  }
});
