// Round 7: what are the flat pink and purple quads at the feet of the men in the motion sheet? The same frame (a regiment at the halt, 30 m broadside) with one layer switched off at a time; the count of pixels of the quads' colours in the
// strip of the picture where the men stand says which switch removes them. Reports and pictures only.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema-motion-probe.mjs <outdir>
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema-probe'); fs.mkdirSync(OUT, { recursive: true });
const S = await startServer(10793), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1, w: 1280, h: 720 }); const res = { cases: {}, errors: [] };
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(() => { const S = window.btApp.theatre.state.settings; S.lensDof = false; S.lensBlur = false; });
  const k = await page.evaluate(() => window.btApp.theatre.layer.units.findIndex(u => u.id === 'us-1c-1d-meredith-24mi'));
  const t = 2632818.39789697 / 60 + 14 / 60;
  await page.evaluate(t => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); }, t); await frames(3);
  const cam = async () => page.evaluate(async k => { const th = window.btApp.theatre, st = th.stage, w = st.w.units[k], q = [0, 0, 0], P = []; for (let i = 0; i < 24; i++) { st.individualPlace(w.first + Math.min(w.count - 1, Math.floor(i * (w.count - 1) / 23)), q); P.push([q[0], q[1]]); }
    let mx = 0, mz = 0; for (const p of P) { mx += p[0] / P.length; mz += p[1] / P.length; } let sxx = 0, szz = 0, sxz = 0; for (const p of P) { sxx += (p[0] - mx) ** 2; szz += (p[1] - mz) ** 2; sxz += (p[0] - mx) * (p[1] - mz); } const ang = 0.5 * Math.atan2(2 * sxz, sxx - szz), px = -Math.sin(ang), pz = Math.cos(ang);
    th.controls.flyTo(th.viewFor(mx, mz, { dist: 30, height: 3.5, yaw: Math.atan2(-px, -pz) }), 0); return [Math.round(mx), Math.round(mz)]; }, k);
  res.mid = await cam(); await frames(3); await wait(page, 500); await frames(1);
  const count = async name => { const b = await page.screenshot({ path: path.join(OUT, name + '.png') }); return page.evaluate(async b64 => { const im = new Image(); im.src = 'data:image/png;base64,' + b64; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); const d = g.getImageData(0, 250, im.width, 250).data; let pink = 0, purp = 0; for (let i = 0; i < d.length; i += 4) { const r = d[i], gg = d[i + 1], bb = d[i + 2]; if (r > 150 && gg < 120 && bb > 80 && bb < 190 && r - gg > 60) pink++; if (bb > 90 && bb - gg > 35 && r < 130 && gg < 90) purp++; } return { pinkPx: pink, purplePx: purp }; }, b.toString('base64')); };
  const cases = {
    base: async () => { },
    overlay_hidden: async () => { await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = 'hidden'; }); },
    vegetation_off: async () => { await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = ''; window.btApp.theatre.vegetation.setOn(false); }); },
    all_near_lod: async () => { await page.evaluate(() => { window.btApp.theatre.vegetation.setOn(true); window.btApp.theatre.host.setLod(5000, 6000); }); },
    all_mid_lod: async () => { await page.evaluate(() => { window.btApp.theatre.host.setLod(0.5, 6000); }); },
    shadows_off: async () => { await page.evaluate(() => { const th = window.btApp.theatre; th.host.setLod(40, 300); th.host.R.o.flags.shadows = 0; }); },
  };
  for (const [name, fn] of Object.entries(cases)) { await fn(); await frames(3); await wait(page, 300); await frames(1); res.cases[name] = await count(name); console.log(name, JSON.stringify(res.cases[name])); }
} catch (e) { res.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
fs.writeFileSync(path.join(OUT, 'probe.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
