// Round 13 critique frames (cinema12-shots.mjs with the Round 13 list): Pickett's division (the charge from Seminary Ridge, from the Union line at the Angle, a wide shot), the men's colours at 90, 260 and 600 m (overlay hidden and shown), the mass shots of the film view,
// night frames, and the round-11 list. Software GL, one page for all of them. A person LOOKS at every picture. Nothing is added to the product: the camera is moved and the clock is set.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema12-shots.mjs <outdir> [name,name,...]        env: SHOT_FMT=png|jpeg (default jpeg), ANALYSE=1 writes the share of violet pixels of each frame
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
import { SHOTS as R10 } from './cinema10-shots.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema12-shots'), ONLY = process.argv[3] ? process.argv[3].split(',') : null; fs.mkdirSync(OUT, { recursive: true });
const FMT = process.env.SHOT_FMT || 'jpeg', EXT = FMT === 'png' ? 'png' : 'jpg';
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const PI = Math.PI;
// rel: the camera's bearing from the unit's heading (0 = behind the men looking the way they face, pi = in front of them looking back at them); dist, height in metres from the unit's own position
export const SHOTS = [
  // ---- Round 13: the charge from three viewpoints (behind the line, from the Union line at the Angle, a wide side shot), the wall with the echelon, the mass shots of the film view (plate weight), and the round-10 list (day, dusk, night, rain, close, wide, smoke)
  { name: 'pk-1507-from-seminary', t: minOf(7, 3, 15, 7), unit: 'cs-1c-pickett-garnett-18va', dist: 240, height: 55, rel: 0, film: true },
  { name: 'pk-1512-from-angle', t: minOf(7, 3, 15, 12), unit: 'cs-1c-pickett-garnett-18va', dist: 300, height: 50, rel: PI, film: true },
  { name: 'pk-1507-wide', t: minOf(7, 3, 15, 7), unit: 'cs-1c-pickett-kemper-7va', dist: 900, height: 330, rel: PI * .5, film: true },
  { name: 'pk-1520-wall', t: minOf(7, 3, 15, 20), unit: 'cs-1c-pickett-armistead-14va', dist: 160, height: 30, rel: PI * .9, film: true },
  { name: 'mass-charge', t: minOf(7, 3, 15, 8), unit: 'cs-1c-pickett-kemper-7va', dist: 700, height: 260, rel: PI * .55, film: true, fov: 34 },
  { name: 'mass-cemetery-ridge', t: minOf(7, 3, 12, 50), unit: 'us-2c-2d-hall-19ma', dist: 650, height: 220, rel: PI * .5, film: true, fov: 34 },
  { name: 'night-9jul', t: minOf(7, 9, 22, 0), unit: 'us-12c-2d-kane-111pa', dist: 150, height: 30, rel: PI * .8, film: true },
  ...R10.filter(s => ['day-close-front', 'dusk-ech-film', 'night-lrt-film', 'rain-4jul-film', 'wide-angle-film', 'smoke-cannonade-film', 'culps-0430-film', 'day-fire-wide-film'].includes(s.name)),
];
const S = await startServer(+(process.env.PORT || 10797)), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1 }); const stats = { shots: {}, errors: [] };
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  for (const s of SHOTS) {
    if (ONLY && !ONLY.includes(s.name)) continue;
    try {
      await page.evaluate(([t, film]) => { const th = window.btApp.theatre; th.setCinema(!!film); th.setTime(t, { chapter: 'battle' }); }, [s.t, !!s.film]); await frames(3);
      const info = await page.evaluate(([id, dist, height, rel, fov]) => { const th = window.btApp.theatre, st = th.stage, k = th.layer.units.findIndex(u => u.id === id); if (k < 0) return { err: 'no unit' }; const v = th.viewFor(st.cx[k], st.cz[k], { dist, height, yaw: st.ch[k] + rel }); if (fov) v.fov = fov; th.controls.flyTo(v, 0); return { present: st.present[k], act: st.act[k], x: Math.round(st.cx[k]), z: Math.round(st.cz[k]), heading: +st.ch[k].toFixed(2) }; }, [s.unit, s.dist, s.height, s.rel, s.fov || 0]);
      await frames(6); await wait(page, 1200); await frames(3);
      const f = path.join(OUT, s.name + '.' + EXT); await page.screenshot({ path: f, type: FMT, ...(FMT === 'jpeg' ? { quality: 88 } : {}) }); const extra = await page.evaluate(() => { const th = window.btApp.theatre, v = th.vegetation, g = v && (typeof v.status === 'function' ? v.status() : v.status), c = th.host && th.host.crowd, cs = c && (c.be || c.gl) && (c.be || c.gl).stats; return { veg: g ? { treesDrawn: g.treesDrawn, treesNear: g.treesNear, treesFar: g.treesFar, treeTris: g.treeTris, chunksNear: g.chunksNear, chunksFar: g.chunksFar } : null, crowd: cs ? { farCloth: cs.farCloth, farInstances: cs.farInstances } : null, frameMs: th.perf ? th.perf.frameMs : null }; });
      stats.shots[s.name] = { ...info, ...extra };
      if (s.noOverlay) { await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = 'hidden'; }); await frames(2); await page.screenshot({ path: path.join(OUT, s.name + '-nooverlay.' + EXT), type: FMT, ...(FMT === 'jpeg' ? { quality: 88 } : {}) }); await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = ''; }); }
    } catch (e) { stats.errors.push(s.name + ': ' + String(e && e.message || e).slice(0, 300)); console.error(s.name, e); }
  }
} catch (e) { stats.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
stats.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(stats, null, 1)); await ctx.close(); await B.close(); await S.close();
