// Round 12 critique frames: Pickett's division (the charge from Seminary Ridge, from the Union line at the Angle, a wide shot), the men's colours at 90, 260 and 600 m (overlay hidden and shown), the mass shots of the film view,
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
  // ---- Pickett's division (DEC-CIN12-1): marching from the Chambersburg Pike, standing at Seminary Ridge, stepping off at 15:00, at the Union line
  { name: 'pk-0900-pike', t: minOf(7, 3, 9, 0), unit: 'cs-1c-pickett-garnett-8va', dist: 420, height: 90, rel: PI * .8, film: true },
  { name: 'pk-1215-ridge', t: minOf(7, 3, 12, 15), unit: 'cs-1c-pickett-garnett-18va', dist: 300, height: 70, rel: PI * .75, film: true },
  { name: 'pk-1459-ridge-from-behind', t: minOf(7, 3, 14, 59), unit: 'cs-1c-pickett-garnett-18va', dist: 260, height: 60, rel: 0, film: true },
  { name: 'pk-1507-from-seminary', t: minOf(7, 3, 15, 7), unit: 'cs-1c-pickett-garnett-18va', dist: 240, height: 55, rel: 0, film: true },
  { name: 'pk-1507-wide', t: minOf(7, 3, 15, 7), unit: 'cs-1c-pickett-kemper-7va', dist: 900, height: 330, rel: PI * .5, film: true },
  { name: 'pk-1512-from-angle', t: minOf(7, 3, 15, 12), unit: 'cs-1c-pickett-garnett-18va', dist: 300, height: 50, rel: PI, film: true },
  { name: 'pk-1520-wall', t: minOf(7, 3, 15, 20), unit: 'cs-1c-pickett-armistead-14va', dist: 160, height: 30, rel: PI * .9, film: true },
  { name: 'pk-1507-analysis', t: minOf(7, 3, 15, 7), unit: 'cs-1c-pickett-garnett-18va', dist: 240, height: 55, rel: 0, film: false },
  // ---- the colours of the armies at 90, 260 and 600 m, with the 2D overlay hidden and shown (a Confederate and a Union regiment)
  ...[90, 260, 600].flatMap(d => [
    { name: `col-cs-${d}`, noOverlay: true, t: minOf(7, 3, 15, 5), unit: 'cs-3c-heth-pettigrew-11nc', dist: d, height: d * .18, rel: PI * .85, film: true },
    { name: `col-us-${d}`, noOverlay: true, t: minOf(7, 3, 14, 30), unit: 'us-2c-2d-hall-19ma', dist: d, height: d * .18, rel: PI * .85, film: true }]),
  { name: 'col-cs-260-analysis', noOverlay: true, t: minOf(7, 3, 15, 5), unit: 'cs-3c-heth-pettigrew-11nc', dist: 260, height: 47, rel: PI * .85, film: false },
  // ---- mass framing (the film view): a division from a raised oblique view
  { name: 'mass-charge', t: minOf(7, 3, 15, 8), unit: 'cs-1c-pickett-kemper-7va', dist: 700, height: 260, rel: PI * .55, film: true, fov: 34 },
  { name: 'mass-wheatfield', t: minOf(7, 2, 17, 40), unit: 'cs-1c-mclaws-kershaw-2sc', dist: 700, height: 240, rel: PI * .8, film: true, fov: 34 },
  { name: 'mass-cemetery-ridge', t: minOf(7, 3, 12, 50), unit: 'us-2c-2d-hall-19ma', dist: 650, height: 220, rel: PI * .5, film: true, fov: 34 },
  { name: 'mass-pike-1jul', t: minOf(7, 1, 9, 50), unit: 'cs-3c-heth-archer-14tn', dist: 700, height: 220, rel: PI * .8, film: true, fov: 34 },
  // ---- the cavalry guidon (DEC-CIN12-6): the 16th Pennsylvania Cavalry at East Cavalry Field
  { name: 'guidon-25', t: minOf(7, 3, 14, 0), unit: 'us-cav-2d-gregg-16pa', dist: 25, height: 5, rel: PI * .5, film: true },
  { name: 'guidon-8', t: minOf(7, 3, 14, 0), unit: 'us-cav-2d-gregg-16pa', dist: 9, height: 2.4, rel: PI * .4, film: true },
  // ---- the apron (DEC-CIN12-8)
  { name: 'apron-1jul-1400', t: minOf(7, 1, 14, 0), unit: 'us-1c-1d-cutler-76ny', dist: 500, height: 150, rel: PI * .85, film: true },
  { name: 'apron-wheatfield-wide', t: minOf(7, 2, 17, 40), unit: 'cs-1c-mclaws-kershaw-2sc', dist: 1400, height: 520, rel: PI * .8, film: true, fov: 50 },
  // ---- night
  { name: 'night-5jul', t: minOf(7, 5, 1, 0), unit: 'us-12c-2d-kane-111pa', dist: 150, height: 30, rel: PI * .8, film: true },
  { name: 'night-9jul', t: minOf(7, 9, 22, 0), unit: 'us-12c-2d-kane-111pa', dist: 150, height: 30, rel: PI * .8, film: true },
  { name: 'night-darkest-10jul', t: 56391, unit: 'us-12c-2d-kane-111pa', dist: 150, height: 30, rel: PI * .8, film: true },
  // ---- the round-10 list that the changes touch (day, dusk, night, rain, close, wide, smoke, the film view)
  ...R10.filter(s => ['day-close-front', 'dusk-ech-film', 'night-lrt-film', 'rain-4jul-film', 'wide-angle-film', 'smoke-cannonade-film', 'culps-0430-film'].includes(s.name)),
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
      const f = path.join(OUT, s.name + '.' + EXT); await page.screenshot({ path: f, type: FMT, ...(FMT === 'jpeg' ? { quality: 88 } : {}) }); const extra = await page.evaluate(() => { const th = window.btApp.theatre, v = th.vegetation, g = v && (v.stats || (v.gl && v.gl.stats) || (v.impl && v.impl.stats) || (v.layer && v.layer.stats)), c = th.host && th.host.crowd, cs = c && c.gl && c.gl.stats; return { veg: g ? { treesDrawn: g.treesDrawn, treesNear: g.treesNear, treesFar: g.treesFar, treeTris: g.treeTris, chunksNear: g.chunksNear, chunksFar: g.chunksFar } : null, crowd: cs ? { farCloth: cs.farCloth, farInstances: cs.farInstances } : null, frameMs: th.perf ? th.perf.frameMs : null }; });
      stats.shots[s.name] = { ...info, ...extra };
      if (s.noOverlay) { await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = 'hidden'; }); await frames(2); await page.screenshot({ path: path.join(OUT, s.name + '-nooverlay.' + EXT), type: FMT, ...(FMT === 'jpeg' ? { quality: 88 } : {}) }); await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = ''; }); }
    } catch (e) { stats.errors.push(s.name + ': ' + String(e && e.message || e).slice(0, 300)); console.error(s.name, e); }
  }
} catch (e) { stats.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
stats.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(stats, null, 1)); await ctx.close(); await B.close(); await S.close();
