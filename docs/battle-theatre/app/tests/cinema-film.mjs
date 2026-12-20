// Round 2 review frames of the director's film THROUGH the real Director (placed-unit framing, canopy lift) at deviceScaleFactor 2, plus a numeric scan of every shot's camera path against the terrain
// and the vegetation layer's tree crowns. A person LOOKS at the pictures. Software GL: the real-GPU confirmation stays owed.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema-film.mjs <outdir> [shotIndex,...] [u,...]     (default: all shots, u = 0.5)
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema-film'), ONLY = process.argv[3] ? process.argv[3].split(',').map(Number) : null, US = process.argv[4] ? process.argv[4].split(',').map(Number) : [0.5]; fs.mkdirSync(OUT, { recursive: true });
const S = await startServer(10797), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: +process.env.BT_SCALE || 2 }); const res = { shots: {}, errors: [] };
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  const n = await page.evaluate(async () => (await import('./src/director.mjs')).SHOTS.length);
  for (let i = 0; i < n; i++) {
    if (ONLY && !ONLY.includes(i)) continue;
    await page.evaluate(i => { const th = window.btApp.theatre; th.setCinema(true); return th.playFilm(i); }, i);
    for (let k = 0; k < 40; k++) { await frames(2); const fr = await page.evaluate(() => { const d = window.btApp.theatre.director; return d && d.framing; }); if (fr) break; }
    await page.evaluate(() => window.btApp.theatre.director.pause(true));
    for (const u of US) {
      await page.evaluate(u => { const d = window.btApp.theatre.director; d.u = u; d.phase = 'run'; d.setVeil(0); }, u); await frames(3); await wait(page, 600); await frames(2);
      const name = `film-${i}-${u}`; await page.screenshot({ path: path.join(OUT, name + '.png') });
      res.shots[name] = await page.evaluate(() => { const th = window.btApp.theatre, d = th.director, s = d.shot, c = d.cam; return { id: s.id, t: th.state.t, framing: d.framing, aim: d.aim && { x: Math.round(d.aim.x), z: Math.round(d.aim.z), spread: Math.round(d.aim.spread), dyaw: +d.aim.dyaw.toFixed(2) }, place: d.place, k: +d.fr.k.toFixed(2), cam: { x: Math.round(c.x), y: Math.round(c.y), z: Math.round(c.z), yawDeg: Math.round(c.yaw * 180 / Math.PI) }, ground: Math.round(th.T.h(c.x, c.z)), canopyOn: !!d.fr.canopy }; });
    }
    // the whole path at the aim of this shot: clearance over the ground and over the crowns, 120 samples
    res.shots[`path-${i}`] = await page.evaluate(async () => {
      const th = window.btApp.theatre, d = th.director, m = await import('./src/director.mjs'), s = d.shot, h = th.T.h.bind(th.T), can = d.canopyFn(); let minG = 1e9, minC = 1e9, inside = 0, over = 0, outside = 0, minEdge = 1e9;
      for (let q = 0; q <= 120; q++) { const c = m.shotCamera(s, q / 120, d.pos.x, d.pos.z, h, {}, { k: d.fr.k, dyaw: d.fr.dyaw, canopy: can }); minG = Math.min(minG, c.y - h(c.x, c.z)); if (!th.geo.inside(c.x, c.z, 40)) outside++; minEdge = Math.min(minEdge, Math.min(th.T.W / 2 - Math.abs(c.x), th.T.H / 2 - Math.abs(c.z))); if (can) { const top = can(c.x, c.z); if (top > -Infinity) { over++; minC = Math.min(minC, c.y - top); if (c.y < top) inside++; } } }
      return { samplesOutsideGround: outside, minMetresFromEdge: Math.round(minEdge), minAboveGround: +minG.toFixed(1), samplesOverACrown: over, minAboveCrown: over ? +minC.toFixed(1) : null, samplesInsideACrown: inside, trees: !!can };
    });
    console.log('shot', i, JSON.stringify(res.shots[`path-${i}`]));
    await page.evaluate(() => window.btApp.theatre.director.stop('review'));
  }
} catch (e) { res.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
res.console = log.errors || [];
fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
