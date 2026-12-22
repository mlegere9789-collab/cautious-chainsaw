// Frames for gate Q23.3 (the marks at the default overlay state) and Q23.6 (the marks at night), and the epilogue chapter as a person sees it. Saves PNGs and a JSON of pixel statistics;
// a person looks at the images (U-10). Software GL: the marks are 2D canvas drawing over the picture, so the check holds on any renderer; the real-GPU confirmation stays owed.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/q23-frames.spec.mjs [outdir]          (T0_CHROME=/usr/bin/google-chrome)
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const HERE = path.dirname(fileURLToPath(import.meta.url)), OUT = path.resolve(process.argv[2] || path.join(HERE, 'results', 'q23-frames')); fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61, 9: 92, 10: 122, 11: 153 }[m] + d - 1) * 1440 + h * 60 + mm;
const S = await startServer(10793), B = await launch(), { ctx, page, log } = await open(B, S.base); const stats = { frames: {}, errors: [] };
try {
  await enter(page);
  const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  const at = async t => { await page.evaluate(t => window.btApp.theatre.setTime(t, { chapter: t >= 153 * 1440 ? 'epilogue' : 'battle' }), t); await frames(3); };
  const shot = async name => { await page.screenshot({ path: path.join(OUT, name + '.png') }); };
  // pixel statistics of the overlay canvas: how many pixels of each tier colour are drawn (outline pixels with full alpha), and sample positions for the night contrast
  const marks = () => page.evaluate(() => {
    const cv = document.querySelector('#bt-overlay'), c = cv.getContext('2d'), W = cv.width, H = cv.height, d = c.getImageData(0, 0, W, H).data;
    const T = { documented: [0x6f, 0xcf, 0x97], inferred: [0xe0, 0xb2, 0x50], 'plausible-procedural': [0xb7, 0x9c, 0xf2], 'open gap': [0xef, 0x7d, 0x6b] }, out = { W, H, px: {}, sample: {}, drawn: 0 };
    for (const t in T) { out.px[t] = 0; out.sample[t] = []; }
    const hit = (i, k) => Math.abs(d[i * 4] - k[0]) < 6 && Math.abs(d[i * 4 + 1] - k[1]) < 6 && Math.abs(d[i * 4 + 2] - k[2]) < 6;
    for (let i = 0, n = W * H; i < n; i++) { const a = d[i * 4 + 3]; if (!a) continue; out.drawn++; if (a < 200) continue; for (const t in T) if (hit(i, T[t])) out.px[t]++; }
    for (const t in T) { const stride = Math.max(1, Math.floor(out.px[t] / 400)); let k = 0; for (let i = 0, n = W * H; i < n; i++) { if (d[i * 4 + 3] >= 200 && hit(i, T[t]) && (k++ % stride === 0) && out.sample[t].length < 400) out.sample[t].push([i % W, Math.floor(i / W)]); } }
    const o = window.btApp.theatre.overlay; out.individualsDrawn = o.individualsDrawn; out.gapTray = o.gapTray; out.overlayOn = window.btApp.state.overlay; return out;
  });
  const closeup = async () => {
    const i = await page.evaluate(() => { const th = window.btApp.theatre, st = th.stage; let best = -1; for (let k = 0; k < th.layer.units.length; k++) if (st.present[k] && th.layer.units[k].drawn && th.layer.units[k].level === 'regiment' && th.layer.units[k].side === 'union') { best = k; break; } return best; });
    stats.closeupUnit = i; await page.evaluate(i => { const th = window.btApp.theatre, st = th.stage; th.controls.flyTo(th.viewFor(st.cx[i], st.cz[i], { dist: 45, height: 16, yaw: st.ch[i] + Math.PI * .8 }), 0); }, i); await frames(4);
  };
  // 1. default state, a day hour: overview, then a close view of one regiment
  await at(minOf(7, 2, 15)); await page.evaluate(() => window.btApp.theatre.setView('overview', true)); await frames(3);
  stats.frames.defaultOverview = Object.assign(await marks(), { shot: 'day-overview' }); await shot('day-overview');
  await closeup(); stats.frames.dayCloseup = Object.assign(await marks(), { shot: 'day-closeup' }); await shot('day-closeup');
  // 2. night: the same two views with the overlay on (no scene without it) and a second shot with the overlay off for the contrast of the marks against the picture beneath them
  await at(minOf(7, 2, 23, 30)); stats.frames.nightCloseup = Object.assign(await marks(), { shot: 'night-closeup' }); await shot('night-closeup');
  await page.evaluate(() => window.btApp.theatre.setOverlay(false, true)); await frames(3); await shot('night-closeup-bare'); await page.evaluate(() => window.btApp.theatre.setOverlay(true, true)); await frames(2);
  await page.evaluate(() => window.btApp.theatre.setView('overview', true)); await frames(3);
  stats.frames.nightOverview = Object.assign(await marks(), { shot: 'night-overview' }); await shot('night-overview');
  await page.evaluate(() => window.btApp.theatre.setOverlay(false, true)); await frames(3); await shot('night-overview-bare'); await page.evaluate(() => window.btApp.theatre.setOverlay(true, true)); await frames(2);
  if (process.env.Q23_QUICK) throw new Error('quick run: stopped after the night frames');
  // 3. the gap tray at the default state is in the day overview; the About panel with the marks of the scene classes
  await page.click('[data-panel=info]'); await wait(page, 600); await page.evaluate(() => { const b = document.querySelector('#in-scene'); b && b.scrollIntoView(); }); await wait(page, 300); stats.about = (await page.locator('#in-scene').innerText()); await shot('about-scene-marks'); await page.keyboard.press('Escape');
  // 4. the epilogue chapter: the Events list with the rows, the card of E-004 (a window, a conflict) and E-011 (the Address: gaps)
  await page.click('[data-panel=events]'); await wait(page, 600); await page.locator('#ev-q').fill('E-0'); await wait(page, 500); stats.epilogueList = await page.locator('#ev-list').innerText(); await shot('epilogue-list');
  await page.click('button.item[data-id="E-004"]'); await wait(page, 600); stats.e004 = await page.locator('#ev-pin').innerText(); stats.chapterAfterE004 = await page.evaluate(() => [window.btApp.state.chapter, window.btApp.state.t]); await shot('epilogue-e004');
  await page.click('button.item[data-id="E-011"]'); await wait(page, 600); stats.e011 = await page.locator('#ev-pin').innerText(); await page.locator('#ev-pin [data-epilogue-card]').scrollIntoViewIfNeeded(); await shot('epilogue-e011');
  stats.readout = await page.locator('#bt-last, #bt-readout').first().innerText().catch(() => null);
  await page.keyboard.press('Escape'); await at(minOf(11, 19, 12)); await shot('epilogue-chapter-scene');
} catch (e) { stats.errors.push(String(e && e.stack || e).slice(0, 800)); }
stats.console = log.errors ? log.errors.slice(0, 20) : (log.slice ? log.slice(0, 20) : []);
fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(stats, null, 1));
await ctx.close(); await B.close(); await S.close(); console.log(JSON.stringify({ out: OUT, errors: stats.errors, frames: Object.fromEntries(Object.entries(stats.frames).map(([k, v]) => [k, { px: v.px, individualsDrawn: v.individualsDrawn, gapTray: v.gapTray, overlayOn: v.overlayOn }])) }, null, 1));
