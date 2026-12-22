// Cinema review frames: key moments at deviceScaleFactor 2, saved as PNG plus a JSON of pixel statistics (mean luminance, fraction under a floor), for the candid
// critique (GOVERNANCE/horde/CINEMA-CRITIQUE-*.md). A person LOOKS at the images. Software GL: the picture is what SwiftShader draws, the real-GPU confirmation stays owed.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema-shots.mjs <outdir> [name,name,...]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, ready, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema-shots'), ONLY = process.argv[3] ? process.argv[3].split(',') : null; fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61, 9: 92, 10: 122, 11: 153 }[m] + d - 1) * 1440 + h * 60 + mm;
// places are looked up by name in the gazetteer (centres from repository files); the cameras are plain eye positions with a yaw (0 south, pi/2 east, pi north, -pi/2 west)
export const SHOTS = [
  { name: 'day-overview', t: minOf(7, 2, 15), view: 'overview' },
  { name: 'close-line', t: minOf(7, 2, 16, 30), unit: 'union-regiment' },
  { name: 'cannonade-3jul', t: minOf(7, 3, 13, 40), place: 'Cemetery Ridge', dist: 220, height: 24, yaw: -Math.PI / 2 },
  { name: 'cannonade-wide', t: minOf(7, 3, 14, 10), place: 'The Angle', dist: 700, height: 160, yaw: -Math.PI / 2 },
  { name: 'dusk', t: minOf(7, 2, 19, 25), place: 'Little Round Top', dist: 420, height: 90, yaw: Math.PI * .75 },
  { name: 'night', t: minOf(7, 2, 23, 30), place: 'Cemetery Hill', dist: 260, height: 40, yaw: Math.PI * .75 },
  { name: 'angle-charge', t: minOf(7, 3, 15, 10), place: 'The Angle', dist: 420, height: 50, yaw: -Math.PI / 2 },
  { name: 'epilogue', t: minOf(11, 19, 12), place: 'Evergreen Cemetery gatehouse', dist: 300, height: 50, yaw: Math.PI * .75, chapter: 'epilogue' },
  { name: 'chrome-ui', t: minOf(7, 1, 12), view: 'overview', ui: true },
  // the same moments through the director (src/director.mjs: shot index, parameter u) with the cinema view on; absent in a build that has no director
  { name: 'film-mcpherson', film: 0, u: .55 }, { name: 'film-devils-den', film: 1, u: .55 }, { name: 'film-dusk', film: 3, u: .5 }, { name: 'film-night', film: 4, u: .5 },
  { name: 'film-cannonade', film: 5, u: .55 }, { name: 'film-angle', film: 6, u: .6 }, { name: 'film-cemetery', film: 7, u: .5 },
];
if (import.meta.url === `file://${process.argv[1]}`) {
  const S = await startServer(10795), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 2 }); const stats = { shots: {}, errors: [] };
  try {
    if (!ONLY || ONLY.includes('loading')) { const t0 = Date.now(); await page.click('[data-bt-enter]'); await page.waitForTimeout(1500); await page.screenshot({ path: path.join(OUT, 'loading.png') }); await ready(page, 90000, t0); } else await enter(page);
    const frames = n => page.evaluate(n => window.btApp.frames(n), n);
    const gz = await (await fetch(`${S.base.replace('index.html', '')}data/gazetteer.json`)).json(), place = n => gz.places.find(p => p.name === n)?.center;
    for (const s of SHOTS) {
      if (ONLY && !ONLY.includes(s.name)) continue;
      await page.evaluate(([t, ch]) => window.btApp.theatre.setTime(t, { chapter: ch || (t >= 153 * 1440 ? 'epilogue' : 'battle') }), [s.t, s.chapter]); await frames(3);
      if (s.film != null) await page.evaluate(async ([i, u]) => {
        const th = window.btApp.theatre, m = await import('./src/director.mjs'), sh = m.SHOTS[i]; await th.ensureGazetteer(); const c = th.gazetteerCenter(sh.place); th.setTime(sh.t, { chapter: sh.chapter || 'battle' }); const cam = m.shotCamera(sh, u, c.x, c.z, th.T.h.bind(th.T), {}); th.cam.set(cam.x, cam.y, cam.z, cam.yaw, cam.pitch, cam.fov); th.setCinema(true);
        th.bus.emit('film-shot', { i, shot: sh });
      }, [s.film, s.u]);
      else if (s.view) await page.evaluate(v => window.btApp.theatre.setView(v, true), s.view);
      else if (s.unit) await page.evaluate(() => { const th = window.btApp.theatre, st = th.stage; let best = -1; for (let k = 0; k < th.layer.units.length; k++) if (st.present[k] && th.layer.units[k].drawn && th.layer.units[k].level === 'regiment' && th.layer.units[k].side === 'union') { best = k; break; } if (best >= 0) th.controls.flyTo(th.viewFor(st.cx[best], st.cz[best], { dist: 45, height: 16, yaw: st.ch[best] + Math.PI * .8 }), 0); });
      else { const c = place(s.place); await page.evaluate(([lng, lat, o]) => { const th = window.btApp.theatre, [x, z] = th.geo.xz(lng, lat); th.controls.flyTo(th.viewFor(x, z, o), 0); }, [c.lng, c.lat, { dist: s.dist, height: s.height, yaw: s.yaw }]); }
      await frames(4); await wait(page, 800); await frames(2);
      if (s.ui) await page.click('[data-panel=events]').catch(() => { }), await wait(page, 600);
      const buf = await page.screenshot({ path: path.join(OUT, s.name + '.png') });
      const lum = await page.evaluate(async b64 => { const bl = await (await fetch('data:image/png;base64,' + b64)).blob(), bm = await createImageBitmap(bl), W = 480, H = Math.round(480 * bm.height / bm.width), c = new OffscreenCanvas(W, H), g = c.getContext('2d'); g.drawImage(bm, 0, 0, W, H); const d = g.getImageData(0, 0, W, H).data, hist = new Uint32Array(256); let sum = 0; for (let i = 0; i < d.length; i += 4) { const y = Math.round(.2126 * d[i] + .7152 * d[i + 1] + .0722 * d[i + 2]); hist[y]++; sum += y; } const n = W * H; let acc = 0, p5 = 0; for (let k = 0; k < 256; k++) { acc += hist[k]; if (acc >= n * .05) { p5 = k; break; } } let dark = 0; for (let k = 0; k < 8; k++) dark += hist[k]; return { mean: +(sum / n).toFixed(1), p5, nearBlack: +(dark / n).toFixed(4) }; }, buf.toString('base64'));
      stats.shots[s.name] = await page.evaluate(lum => { const th = window.btApp.theatre; return { lum, t: th.state.t, present: window.btApp.present().filter(Boolean).length, light: { exposure: th.light.exposure, lum: th.light.lum, tint: th.light.tint }, sample: th.sample && { alt: th.sample.sunAlt, moon: th.sample.moonAlt }, wx: th.wx && { cloud: th.wx.cloud, precip: th.wx.precip?.kind } }; }, lum);
      console.log('shot', s.name);
    }
  } catch (e) { stats.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
  stats.console = (log.errors || log.slice?.(0, 20) || []);
  fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(stats, null, 1));
  await ctx.close(); await B.close(); await S.close();
}
