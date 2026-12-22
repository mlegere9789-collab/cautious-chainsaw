// Round 14: do the pale patches come from the terrain mesh showing through the ground-cover decals? The decal is lifted over the exact height field (CPU, hAt) by 0.03 m + 0.0011 m per metre of distance; the terrain the renderer draws
// is a level-of-detail mesh whose surface can lie higher than that between its vertices. The shader source is patched in the page before it compiles (lift: factor 4 and 12 times larger); the frames `mass-cemetery-ridge` and
// `day-close-front` are drawn with each. Nothing in the product is changed.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/blotch-probe14d.mjs <outdir>
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/blotch-probe14d'); fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const FROM = 'float lift = 0.03 + a.w * 0.045 + dist * 0.0011 * (1.0 + a.w * 0.5);';
const VARIANTS = { lift4: 'float lift = 0.03 + a.w * 0.045 + dist * 0.0044 * (1.0 + a.w * 0.5);', lift12: 'float lift = 0.03 + a.w * 0.045 + dist * 0.0132 * (1.0 + a.w * 0.5);' };
const SHOTS = [{ n: 'mass', t: minOf(7, 3, 12, 50), unit: 'us-2c-2d-hall-19ma', dist: 650, height: 220, rel: Math.PI * .5, fov: 34 }, { n: 'close', t: minOf(7, 2, 17, 5), unit: 'us-3c-1d-trobriand-5mi', dist: 40, height: 3, rel: 0, fov: 0 }];
const S = await startServer(+(process.env.PORT || 10911)), res = {};
for (const [name, to] of Object.entries(VARIANTS)) {
  const B = await launch(), { ctx, page } = await open(B, S.base, { scale: 1 });
  try {
    await page.evaluate(([from, to]) => { window.__repl = 0; const f = WebGL2RenderingContext.prototype.shaderSource; WebGL2RenderingContext.prototype.shaderSource = function (sh, src) { if (src.includes(from)) { window.__repl++; src = src.replace(from, to); } return f.call(this, sh, src); }; }, [FROM, to]);
    await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n); res[name] = {};
    for (const s of SHOTS) {
      await page.evaluate(([t]) => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); }, [s.t]); await frames(3);
      await page.evaluate(([id, dist, height, rel, fov]) => { const th = window.btApp.theatre, st = th.stage, k = th.layer.units.findIndex(u => u.id === id); const v = th.viewFor(st.cx[k], st.cz[k], { dist, height, yaw: st.ch[k] + rel }); if (fov) v.fov = fov; th.controls.flyTo(v, 0); document.querySelector('#bt-overlay').style.visibility = 'hidden'; }, [s.unit, s.dist, s.height, s.rel, s.fov]);
      await frames(6); await wait(page, 1200); await frames(4); await page.screenshot({ path: path.join(OUT, name + '-' + s.n + '.jpg'), type: 'jpeg', quality: 80 });
    }
    res[name].replaced = await page.evaluate(() => window.__repl);
  } catch (e) { res[name] = { err: String(e && e.stack || e).slice(0, 400) }; }
  await ctx.close(); await B.close();
}
fs.writeFileSync(path.join(OUT, 'probe.json'), JSON.stringify(res, null, 1)); console.log(JSON.stringify(res)); await S.close();
