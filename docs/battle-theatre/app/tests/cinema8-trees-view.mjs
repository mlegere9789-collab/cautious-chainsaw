// Round 8, item 2 (DEC-CIN8-5): ONE tree seen from 5, 10 and 15 m (and from under it), before and after (BT_SNAPSHOT=<a frozen copy of the previous commit> for the before), film view, 1280 x 720 at deviceScaleFactor 1.
// The tree is the layer's own (an isolated tree of 14 to 26 m near a named place: no other tree within 16 m of it, so that nothing else stands in front); the camera is 1.7 m over the ground, as a man's eye. A person LOOKS at the pictures.
// Software GL: the real-GPU confirmation stays owed.
//   [BT_SNAPSHOT=tmp/r8head/docs/battle-theatre] tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema8-trees-view.mjs <outdir> [place] [name,name,...]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema8-trees'), PLACE = process.argv[3] || 'The Peach Orchard', ONLY = process.argv[4] ? process.argv[4].split(',') : null; fs.mkdirSync(OUT, { recursive: true });
const D0 = { 7: 30 }, at = (d, h = 0, mm = 0) => (D0[7] + d - 1) * 1440 + h * 60 + mm;
export const VIEWS = [{ name: 'tree-5m', d: 5, up: 0 }, { name: 'tree-10m', d: 10, up: 0 }, { name: 'tree-15m', d: 15, up: 0 }, { name: 'tree-under-4m', d: 4, up: 0.6 }, { name: 'tree-rim-9m', d: 9, aimF: 0.34, free: true }, { name: 'tree-rim-9m-backlit', d: 9, aimF: 0.34, free: true, side: Math.PI }, { name: 'tree-10m-low-sun', d: 10, up: 0, t: at(2, 18, 40) }, { name: 'tree-10m-backlit', d: 10, up: 0, side: Math.PI }];
if (import.meta.url === `file://${process.argv[1]}`) {
  const S = await startServer(10796), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1, w: 1280, h: 720 }); const res = { views: {}, errors: [], place: PLACE };
  try {
    await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n); await page.evaluate(() => window.btApp.theatre.ensureGazetteer());
    await page.evaluate(t => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); th.setPlaying(false); }, at(2, 14, 0)); await page.evaluate(() => { const S = window.btApp.theatre.state.settings; S.lensDof = false; S.lensBlur = false; });       // the sheet judges the crowns: no depth of field, no motion blur
    await frames(3);
    const tree = await page.evaluate(place => {
      const th = window.btApp.theatre, c = th.gazetteerCenter(place), tr = th.vegetation.trees(); if (!tr) return { err: 'no trees' }; const d = tr.data, S = tr.stride, n = tr.n; let best = null;
      for (let i = 0; i < n; i++) { const o = i * S, x = d[o], z = d[o + 1], h = d[o + 2], r = d[o + 3]; if (h < 14 || h > 26 || r < 3) continue; const dc = Math.hypot(x - c.x, z - c.z); if (dc > 260) continue;
        let ok = true; for (let j = 0; j < n && ok; j++) { if (j === i) continue; const p = j * S; if (Math.abs(d[p] - x) < 22 && Math.abs(d[p + 1] - z) < 22 && Math.hypot(d[p] - x, d[p + 1] - z) < 16 + d[p + 3]) ok = false; }
        if (ok && (!best || dc < best.dc)) best = { i, x, z, h, r, sp: d[o + 4], seed: d[o + 5], shape: d[o + 7], dc }; }
      return best || { err: 'no isolated tree near the place' };
    }, PLACE);
    if (tree.err) throw new Error(tree.err); res.tree = tree; console.log('tree', JSON.stringify(tree));
    for (const v of VIEWS) {
      if (ONLY && !ONLY.includes(v.name)) continue;
      await page.evaluate(t => { const th = window.btApp.theatre; th.setTime(t, { chapter: 'battle' }); th.setPlaying(false); }, v.t || at(2, 14, 0)); await frames(2);
      res.views[v.name] = await page.evaluate(([T, d, up, side, aimF, free]) => {
        const th = window.btApp.theatre, sd = th.light && th.light.sunDir, a = (sd ? Math.atan2(-sd[0], -sd[2]) : 0.9) + (side || 0), x = T.x - Math.sin(a) * d, z = T.z - Math.cos(a) * d,       // a: the camera stands on the SUN's side of the tree (its lit face), turned by `side` radians
           y = th.T.h(x, z) + 1.7, ay = th.T.h(T.x, T.z) + T.h * (aimF || (0.45 + up)), yaw = Math.atan2(T.x - x, T.z - z), pitch = (up > 0 || free) ? Math.atan2(ay - y, d) : Math.min(0.42, Math.atan2(ay - y, d));       // up > 0: looking up into the crown; else a man's look at the trunk and the low crown (at most 24 degrees up)
        th.controls.flyTo({ x, y, z, yaw, pitch, fov: 62 }, 0); const st = th.vegetation.status(); return { eye: [Math.round(x), Math.round(y * 10) / 10, Math.round(z)], treesNear: st.treesNear, treeTris: st.treeTris };
      }, [tree, v.d, v.up, v.side, v.aimF || 0, !!v.free]); await frames(4); await wait(page, 900); await frames(2);
      await page.screenshot({ path: path.join(OUT, v.name + '.png') }); console.log('view', v.name, JSON.stringify(res.views[v.name]));
    }
  } catch (e) { res.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
  res.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'trees.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
}
