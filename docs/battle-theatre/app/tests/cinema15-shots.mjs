// Round 15 critique frames (cinema14-shots.mjs with the round 15 list: the dusk shot in four framings, the cover close to steep ground (cracks), the plates, the smoke, the night). A shot may be aimed at a POINT (at: [x, z, heading]) instead of a unit. Original header: Round 14 critique frames: cinema13-shots.mjs with the unit of a shot RESOLVED BY ITS DRAWN DESCENDANTS (a shot aimed at a brigade or division id that has no placement of its own is framed on the centroid of its drawn regiments, heading the mean of theirs; a shot that finds nothing drawn says so in stats.json and is not rendered, instead of framing empty ground: the dusk shot of round 13), and the Round 14 additions. Round 13 list (cinema12-shots.mjs with the Round 13 list): Pickett's division (the charge from Seminary Ridge, from the Union line at the Angle, a wide shot), the men's colours at 90, 260 and 600 m (overlay hidden and shown), the mass shots of the film view,
// night frames, and the round-11 list. Software GL, one page for all of them. A person LOOKS at every picture. Nothing is added to the product: the camera is moved and the clock is set.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema14-shots.mjs <outdir> [name,name,...]        env: SHOT_FMT=png|jpeg (default jpeg), ANALYSE=1 writes the share of violet pixels of each frame
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
import { SHOTS as R10 } from './cinema10-shots.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema12-shots'), ONLY = process.argv[3] ? process.argv[3].split(',') : null; fs.mkdirSync(OUT, { recursive: true });
const FMT = process.env.SHOT_FMT || 'jpeg', EXT = FMT === 'png' ? 'png' : 'jpg';
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const PI = Math.PI;
// rel: the camera's bearing from the unit's heading (0 = behind the men looking the way they face, pi = in front of them looking back at them); dist, height in metres from the unit's own position
export const SHOTS = [
  { name: 'mass-cemetery-ridge', t: minOf(7, 3, 12, 50), unit: 'us-2c-2d-hall-19ma', dist: 650, height: 220, rel: PI * .5, film: true, fov: 34 },
  { name: 'pk-1520-wall', t: minOf(7, 3, 15, 20), unit: 'cs-1c-pickett-armistead-14va', dist: 160, height: 30, rel: PI * .9, film: true },
  { name: 'pk-1512-from-angle', t: minOf(7, 3, 15, 12), unit: 'cs-1c-pickett-garnett-18va', dist: 300, height: 50, rel: PI, film: true },
  { name: 'mass-charge', t: minOf(7, 3, 15, 8), unit: 'cs-1c-pickett-kemper-7va', dist: 700, height: 260, rel: PI * .55, film: true, fov: 34 },
  { name: 'smoke-cannonade-film', t: minOf(7, 3, 13, 12), unit: 'us-2c-2d-hall-19ma', dist: 120, height: 14, rel: PI * .7, film: true },
  { name: 'smoke-cannonade-high', t: minOf(7, 3, 13, 12), unit: 'us-2c-2d-hall-19ma', dist: 420, height: 160, rel: PI * .7, film: true },
  { name: 'day-close-front', t: minOf(7, 2, 17, 5), unit: 'us-3c-1d-trobriand-5mi', dist: 40, height: 3, rel: 0, film: true, noOverlay: true },
  { name: 'dusk-early-film', t: minOf(7, 2, 19, 25), unit: 'cs-2c-early-hays', dist: 120, height: 22, rel: PI * .8, film: true },      // round 15: 120 m, 22 m up (it was 260 m, 50 m: the five regiments were slivers on a smeared ground)
  { name: 'steep-cover-1', t: minOf(7, 3, 12, 0), at: [1765, 1206, 0.6], dist: 30, height: 9, rel: 0, film: true, noOverlay: true },
  { name: 'steep-cover-2', t: minOf(7, 3, 12, 0), at: [1925, 716, 2.0], dist: 40, height: 12, rel: 0, film: true, noOverlay: true },
  { name: 'night-9jul', t: minOf(7, 9, 22, 0), unit: 'us-12c-2d-kane-111pa', dist: 150, height: 30, rel: PI * .8, film: true },
  { name: 'night-lrt-film', t: minOf(7, 2, 22, 0), unit: 'us-5c-art-5usd', dist: 150, height: 28, rel: PI * .6, film: true },
];
const S = await startServer(+(process.env.PORT || 10797)), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1 }); const stats = { shots: {}, errors: [] };
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  if (process.env.SET_PARTS) { const r = await page.evaluate(sp => { const v = window.btApp.theatre.vegetation; return sp.split(',').map(kv => { const [k, x] = kv.split(':'); return k + '=' + v.setPart(k, x === '1'); }); }, process.env.SET_PARTS); console.log('parts', r.join(' ')); await frames(3); }      // e.g. SET_PARTS=feather:0,trees:0 (the probes of round 15)
  for (const s of SHOTS) {
    if (ONLY && !ONLY.includes(s.name)) continue;
    try {
      await page.evaluate(([t, film]) => { const th = window.btApp.theatre; th.setCinema(!!film); th.setTime(t, { chapter: 'battle' }); }, [s.t, !!s.film]); await frames(3);
      const info = await page.evaluate(([id, dist, height, rel, fov, at]) => {
        const th = window.btApp.theatre, st = th.stage, U = th.layer.units, k = U.findIndex(u => u.id === id);
        if (at) { const v = th.viewFor(at[0], at[1], { dist, height, yaw: at[2] + rel }); if (fov) v.fov = fov; th.controls.flyTo(v, 0); return { present: 1, how: 'point', act: 'none', x: at[0], z: at[1], heading: at[2] };      // aimed at a point
        }
        if (k < 0) return { err: 'no unit' };
        let x = st.cx[k], z = st.cz[k], hd = st.ch[k], n = st.present[k] ? 1 : 0, how = 'own';
        if (!n) { let sx = 0, sz = 0, sc = 0, ss = 0; n = 0; for (let j = 0; j < U.length; j++) if (st.present[j] && U[j].id.startsWith(id + '-')) { sx += st.cx[j]; sz += st.cz[j]; sc += Math.cos(st.ch[j]); ss += Math.sin(st.ch[j]); n++; } if (n) { x = sx / n; z = sz / n; hd = Math.atan2(ss, sc); how = 'centroid of ' + n + ' drawn descendants'; } }
        if (!n) return { err: 'nothing of this unit is drawn at this minute', present: 0 };
        const v = th.viewFor(x, z, { dist, height, yaw: hd + rel }); if (fov) v.fov = fov; th.controls.flyTo(v, 0); return { present: n, how, act: st.act[k], x: Math.round(x), z: Math.round(z), heading: +hd.toFixed(2) };
      }, [s.unit, s.dist, s.height, s.rel, s.fov || 0, s.at || null]);
      if (info.err) { stats.shots[s.name] = info; stats.errors.push(s.name + ': ' + info.err); continue; }
      await frames(6); await wait(page, 1200); await frames(3);
      const f = path.join(OUT, s.name + '.' + EXT); await page.screenshot({ path: f, type: FMT, ...(FMT === 'jpeg' ? { quality: 88 } : {}) }); const extra = await page.evaluate(() => { const th = window.btApp.theatre, v = th.vegetation, g = v && (typeof v.status === 'function' ? v.status() : v.status), c = th.host && th.host.crowd, cs = c && (c.be || c.gl) && (c.be || c.gl).stats; return { veg: g ? { treesDrawn: g.treesDrawn, treesNear: g.treesNear, treesFar: g.treesFar, treeTris: g.treeTris, chunksNear: g.chunksNear, chunksFar: g.chunksFar } : null, crowd: cs ? { farCloth: cs.farCloth, farInstances: cs.farInstances } : null, frameMs: th.perf ? th.perf.frameMs : null }; });
      stats.shots[s.name] = { ...info, ...extra };
      if (s.noOverlay) { await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = 'hidden'; }); await frames(2); await page.screenshot({ path: path.join(OUT, s.name + '-nooverlay.' + EXT), type: FMT, ...(FMT === 'jpeg' ? { quality: 88 } : {}) }); await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = ''; }); }
    } catch (e) { stats.errors.push(s.name + ': ' + String(e && e.message || e).slice(0, 300)); console.error(s.name, e); }
  }
} catch (e) { stats.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
stats.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(stats, null, 1)); await ctx.close(); await B.close(); await S.close();
