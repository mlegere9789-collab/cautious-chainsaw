// Round 11 critique frames: the first day's ground (G4), the crowd at film distance (G8), smoke (G3), crowns from afar and from under (G2), plus the day, dusk, night, rain, close and wide frames of the round-10 list that the round's changes touch.
// Software GL, one page for all of them. A person LOOKS at every picture. Nothing is added to the product: the camera is moved and the clock is set.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema11-shots.mjs <outdir> [name,name,...]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
import { SHOTS as R10 } from './cinema10-shots.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema11-shots'), ONLY = process.argv[3] ? process.argv[3].split(',') : null; fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const keep = ['day-close-front', 'dusk-ech-film', 'night-lrt-film', 'rain-4jul-film', 'wide-angle-film', 'smoke-cannonade-film', 'culps-0430-film'];
export const SHOTS = [
  { name: 'g4-1jul-opening-film', t: 43830, unit: 'us-1c-1d-cutler-76ny', dist: 520, height: 70, rel: Math.PI * .5, film: true },
  { name: 'g4-1jul-1400-herr', t: minOf(7, 1, 14, 0), unit: 'cs-3c-heth-archer-14tn', dist: 650, height: 170, rel: Math.PI * .9, film: true },
  { name: 'g4-1jul-1400-oak', t: minOf(7, 1, 14, 0), unit: 'us-1c-1d-cutler-76ny', dist: 500, height: 150, rel: Math.PI * .85, film: true },
  { name: 'g8-pettigrew-film', noOverlay: true, t: minOf(7, 3, 15, 15), unit: 'cs-3c-heth-pettigrew-11nc', dist: 260, height: 45, rel: Math.PI * .85, film: true },
  { name: 'g8-pettigrew-wide', noOverlay: true, t: minOf(7, 3, 15, 15), unit: 'cs-3c-heth-pettigrew-11nc', dist: 650, height: 140, rel: Math.PI * .85, film: true },
  { name: 'g8-wheatfield-film', noOverlay: true, t: minOf(7, 2, 17, 40), unit: 'cs-1c-mclaws-kershaw-2sc', dist: 300, height: 60, rel: Math.PI * .8, film: true },
  { name: 'g8-pike-1jul-film', noOverlay: true, t: minOf(7, 1, 14, 0), unit: 'cs-3c-heth-archer-14tn', dist: 320, height: 50, rel: Math.PI * .8, film: true },
  { name: 'g3-smoke-wide-film', t: minOf(7, 3, 13, 20), unit: 'us-2c-2d-hall-19ma', dist: 320, height: 70, rel: Math.PI * .7, film: true },
  { name: 'g3-smoke-night-film', t: minOf(7, 2, 21, 30), unit: 'us-5c-art-5usd', dist: 140, height: 20, rel: Math.PI * .6, film: true },
  { name: 'g2-crowns-far', t: minOf(7, 3, 9, 0), unit: 'us-12c-2d-kane-111pa', dist: 220, height: 40, rel: Math.PI * .8, film: true },
  { name: 'g2-crown-below', t: minOf(7, 3, 9, 0), unit: 'us-12c-2d-kane-111pa', dist: 30, height: 1.6, rel: Math.PI * .8, film: true },
  { name: 'g8-pettigrew-close', noOverlay: true, t: minOf(7, 3, 15, 15), unit: 'cs-3c-heth-pettigrew-11nc', dist: 90, height: 14, rel: Math.PI * .85, film: true },
  { name: 'night-darkest-10jul', t: 56391, unit: 'us-12c-2d-kane-111pa', dist: 150, height: 30, rel: Math.PI * .8, film: true },
  { name: 'night-twilight-7jul', t: minOf(7, 7, 21, 22), unit: 'us-12c-2d-kane-111pa', dist: 150, height: 30, rel: Math.PI * .8, film: true },
  { name: 'night-5jul', t: minOf(7, 5, 1, 0), unit: 'us-12c-2d-kane-111pa', dist: 150, height: 30, rel: Math.PI * .8, film: true },
  { name: 'night-9jul', t: minOf(7, 9, 22, 0), unit: 'us-12c-2d-kane-111pa', dist: 150, height: 30, rel: Math.PI * .8, film: true },
  ...R10.filter(s => keep.includes(s.name)),
];
const S = await startServer(10797), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1 }); const stats = { shots: {}, errors: [] };
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  for (const s of SHOTS) {
    if (ONLY && !ONLY.includes(s.name)) continue;
    try {
      await page.evaluate(([t, film]) => { const th = window.btApp.theatre; th.setCinema(!!film); th.setTime(t, { chapter: 'battle' }); }, [s.t, !!s.film]); await frames(3);
      const info = await page.evaluate(([id, dist, height, rel]) => { const th = window.btApp.theatre, st = th.stage, k = th.layer.units.findIndex(u => u.id === id); if (k < 0) return { err: 'no unit' }; th.controls.flyTo(th.viewFor(st.cx[k], st.cz[k], { dist, height, yaw: st.ch[k] + rel }), 0); return { present: st.present[k], act: st.act[k] }; }, [s.unit, s.dist, s.height, s.rel]);
      await frames(6); await wait(page, 1200); await frames(3);
      const after = await page.evaluate(() => { const th = window.btApp.theatre, c = th.host.crowd; return { cinema: th.state.cinema, farCloth: c && c.gl ? c.gl.stats.farCloth : null, farInstances: c && c.gl ? c.gl.stats.farInstances : null, fxEvents: th.fx && th.fx.stats ? th.fx.stats : null }; });
      await page.screenshot({ path: path.join(OUT, s.name + '.png') });
      if (s.noOverlay) { await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = 'hidden'; }); await frames(2); await page.screenshot({ path: path.join(OUT, s.name + '-nooverlay.png') }); await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = ''; }); }      // the same frame with only the 2D overlay canvas hidden: the men's own mass, without the marks stats.shots[s.name] = { ...info, after, t: s.t }; console.log('shot', s.name, JSON.stringify(after));
    } catch (e) { stats.errors.push(s.name + ': ' + String(e && e.message || e).slice(0, 300)); console.error(s.name, e); }
  }
} catch (e) { stats.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
stats.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(stats, null, 1)); await ctx.close(); await B.close(); await S.close();
