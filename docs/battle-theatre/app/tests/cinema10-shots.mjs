// Round 10 (critique frames, copied from cinema8-shots.mjs with the round-10 list: day, dusk, night, rain, smoke, close, wide, film view). Round 8 review frames: the cases of the infantry fire record's frame list that looked wrong (a low front camera inside the unit's plate, a firing line past 90 m, the canopy over the 12th Corps at 240 m, Culp's Hill at 04:30), in the
// normal view and in the film view, with the unit cue, the plate and the canopy reveal as the product draws them. A person LOOKS at the pictures. Software GL: the real-GPU confirmation stays owed.
//   [BT_SNAPSHOT=tmp/r8head/docs/battle-theatre] tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema8-shots.mjs <outdir> [name,name,...]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema8-shots'), ONLY = process.argv[3] ? process.argv[3].split(',') : null; fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
// unit: roster id; dist / height in metres; rel: yaw relative to the unit's heading (0 = along it); film: the film view (depth of field, film mark, reveal on by default)
export const SHOTS = [
  { name: 'day-close-front', t: minOf(7, 2, 17, 5), unit: 'us-3c-1d-trobriand-5mi', dist: 40, height: 3, rel: 0, film: true, noOverlay: true },
  { name: 'day-fire-side', t: minOf(7, 2, 16, 45), unit: 'us-3c-1d-trobriand-5mi', dist: 90, height: 22, rel: Math.PI * .5 },
  { name: 'day-fire-wide-film', t: minOf(7, 2, 16, 50), unit: 'us-3c-1d-trobriand-5mi', dist: 260, height: 80, rel: Math.PI * .8, film: true },
  { name: 'culps-0430-film', t: minOf(7, 3, 4, 30), unit: 'us-12c-2d-kane-111pa', dist: 160, height: 55, rel: Math.PI * .8, film: true },
  { name: 'culps-0430-normal', t: minOf(7, 3, 4, 30), unit: 'us-12c-2d-kane-111pa', dist: 160, height: 55, rel: Math.PI * .8 },
  { name: 'dusk-ech-film', t: minOf(7, 2, 19, 25), unit: 'cs-2c-early-hays', dist: 220, height: 45, rel: Math.PI * .75, film: true },
  { name: 'night-lrt-film', t: minOf(7, 2, 22, 0), unit: 'us-5c-art-5usd', dist: 150, height: 28, rel: Math.PI * .6, film: true },
  { name: 'night-lrt-normal', t: minOf(7, 2, 22, 0), unit: 'us-5c-art-5usd', dist: 150, height: 28, rel: Math.PI * .6 },
  { name: 'rain-4jul-film', t: minOf(7, 4, 15, 0), unit: 'us-12c-2d-greene-149ny', dist: 180, height: 40, rel: Math.PI * .8, film: true },
  { name: 'smoke-cannonade-film', t: minOf(7, 3, 13, 12), unit: 'us-2c-2d-hall-19ma', dist: 120, height: 14, rel: Math.PI * .7, film: true },
  { name: 'wide-angle-film', t: minOf(7, 3, 15, 50), unit: 'us-2c-2d-webb-71pa', dist: 420, height: 130, rel: Math.PI * .85, film: true },
];
if (import.meta.url === `file://${process.argv[1]}`) {
  const S = await startServer(10797), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1 }); const stats = { shots: {}, errors: [] };
  try {
    await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
    for (const s of SHOTS) {
      if (ONLY && !ONLY.includes(s.name)) continue;
      await page.evaluate(([t, film]) => { const th = window.btApp.theatre; th.setCinema(!!film); th.setTime(t, { chapter: 'battle' }); }, [s.t, !!s.film]); await frames(3);
      const info = await page.evaluate(([id, dist, height, rel]) => { const th = window.btApp.theatre, st = th.stage, k = th.layer.units.findIndex(u => u.id === id); if (k < 0) return { err: 'no unit' }; th.controls.flyTo(th.viewFor(st.cx[k], st.cz[k], { dist, height, yaw: st.ch[k] + rel }), 0); return { present: st.present[k], act: st.act[k] }; }, [s.unit, s.dist, s.height, s.rel]);
      await frames(6); await wait(page, 1200); await frames(3);
      const after = await page.evaluate(() => { const th = window.btApp.theatre; return { fireCues: th.overlay.fireCues, cuePlan: th.overlay.cuePlan, cueClusters: th.overlay.cueClusters, labelsSkipped: th.overlay.labelsSkipped, reveal: th.vegetation && th.vegetation.revealNow && th.vegetation.revealNow(), cinema: th.state.cinema }; });
      await page.screenshot({ path: path.join(OUT, s.name + '.png') });
      if (s.noOverlay) { await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = 'hidden'; }); await frames(2); await page.screenshot({ path: path.join(OUT, s.name + '-nooverlay.png') }); await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = ''; }); }       // the same frame with only the 2D overlay canvas hidden: what is the overlay's and what is the scene's
      stats.shots[s.name] = { ...info, after, t: s.t }; console.log('shot', s.name, JSON.stringify(after));
    }
  } catch (e) { stats.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
  stats.console = (log.errors || log.slice?.(0, 20) || []);
  fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(stats, null, 1));
  await ctx.close(); await B.close(); await S.close();
}
