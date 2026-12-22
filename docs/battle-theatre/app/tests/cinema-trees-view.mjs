// Round 7, item 2: the same ten camera positions, the crowns before and after (BT_SNAPSHOT=<a frozen copy of the previous commit> for the before), with the numbers the layer reports (trees drawn near and far, triangles),
// at deviceScaleFactor 1, film view. A person LOOKS at the pictures. Software GL: the real-GPU confirmation stays owed.
//   [BT_SNAPSHOT=tmp/r7head/docs/battle-theatre] tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema-trees-view.mjs <outdir> [name,name,...]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema-trees'), ONLY = process.argv[3] ? process.argv[3].split(',') : null; fs.mkdirSync(OUT, { recursive: true });
const D0 = { 6: 0, 7: 30, 8: 61, 9: 92, 10: 122, 11: 153 }, at = (m, d, h = 0, mm = 0) => (D0[m] + d - 1) * 1440 + h * 60 + mm, PI = Math.PI;
export const VIEWS = [
  { name: 'lrt-wood-near', t: at(7, 2, 15, 0), place: 'Little Round Top', dist: 34, height: 12, yaw: PI * .45 },
  { name: 'lrt-wood-mid', t: at(7, 2, 15, 0), place: 'Little Round Top', dist: 70, height: 18, yaw: PI * .8 },
  { name: 'culps-wood-60', t: at(7, 2, 14, 0), place: "Culp's Hill", dist: 60, height: 14, yaw: -PI * .25 },
  { name: 'peach-orchard-40', t: at(7, 2, 14, 0), place: 'The Peach Orchard', dist: 40, height: 7, yaw: PI * .5 },
  { name: 'copse-55', t: at(7, 3, 11, 0), place: 'The Angle', dist: 55, height: 12, yaw: PI * .5 },
  { name: 'devils-den-90', t: at(7, 2, 14, 0), place: "Devil's Den", dist: 90, height: 22, yaw: PI * .86 },
  { name: 'wood-far-300', t: at(7, 2, 14, 0), place: 'Little Round Top', dist: 300, height: 60, yaw: PI * .5 },
  { name: 'wood-dusk-80', t: at(7, 2, 19, 30), place: "Culp's Hill", dist: 80, height: 16, yaw: -PI * .25 },
  { name: 'wood-backlit-60', t: at(7, 3, 17, 0), place: 'Little Round Top', dist: 60, height: 12, yaw: -PI * .5 },
  { name: 'wood-night-70', t: at(7, 3, 23, 0), place: "Culp's Hill", dist: 70, height: 20, yaw: PI * .25 },
];
if (import.meta.url === `file://${process.argv[1]}`) {
  const S = await startServer(10796), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1, w: 1280, h: 720 }); const res = { views: {}, errors: [] };
  try {
    await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n); await page.evaluate(() => window.btApp.theatre.ensureGazetteer());
    for (const v of VIEWS) {
      if (ONLY && !ONLY.includes(v.name)) continue;
      if (!await page.evaluate(n => !!window.btApp.theatre.gazetteerCenter(n), v.place)) { res.views[v.name] = { skipped: v.place }; continue; }
      await page.evaluate(t => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); }, v.t); await frames(3);
      // the camera is placed as the film places it, then lifted to 5 m above the tallest crown it is over (never inside a crown: the view of the crowns, not of the inside of one)
      await page.evaluate(async ([name, o]) => { const th = window.btApp.theatre, c = th.gazetteerCenter(name), D = await import('./src/director.mjs'), can = new D.Director(th).canopyFn(), view = th.viewFor(c.x, c.z, o); if (can) { const top = can(view.x, view.z); if (top > -Infinity) view.y = Math.max(view.y, top + 5); } th.controls.flyTo(view, 0); }, [v.place, { dist: v.dist, height: v.height, yaw: v.yaw }]);
      await frames(4); await wait(page, 800); await frames(2);
      await page.screenshot({ path: path.join(OUT, v.name + '.png') });
      res.views[v.name] = await page.evaluate(() => { const th = window.btApp.theatre, s = th.vegetation && th.vegetation.status(); return { t: th.state.t, cam: [th.cam.x, th.cam.y, th.cam.z].map(Math.round), veg: s && { status: s.status, trees: s.trees, treesDrawn: s.treesDrawn, treesNear: s.treesNear, treesFar: s.treesFar, treeTris: s.treeTris, chunksNear: s.chunksNear, chunksFar: s.chunksFar } }; });
      console.log('view', v.name, JSON.stringify(res.views[v.name].veg));
    }
  } catch (e) { res.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
  res.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
}
