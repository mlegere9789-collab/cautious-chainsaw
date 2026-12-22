// Round 14: what the decal shader makes of the pale patches of `mass-cemetery-ridge` (3 July 12:50, the hay field V-0301 with 47 percent trampled): the same frame drawn with the decal's output replaced (a) by its masks
// (red trampled, green lodged, blue burnt) and (b) by its unlit colour. The replacement is made on the shader source in the page before it compiles; nothing in the product is changed.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/blotch-probe14c.mjs <outdir>
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/blotch-probe14c'); fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const FROM = 'o = vec4(fogged(lit(col, 0.97, 0.0, Nb, vWp, sh, 1.0), vWp), a);';
const SHOT = process.env.SHOT === 'close' ? { t: minOf(7, 2, 17, 5), unit: 'us-3c-1d-trobriand-5mi', dist: 40, height: 3, rel: 0, fov: 0 } : { t: minOf(7, 3, 12, 50), unit: 'us-2c-2d-hall-19ma', dist: 650, height: 220, rel: Math.PI * .5, fov: 34 };
const VARIANTS = { mask: 'o = vec4(trampled, lodged, burnt, 1.0);', unlit: 'o = vec4(pow(col, vec3(1.0 / 2.2)), 1.0);', fogonly: 'o = vec4(fogged(col, vWp), a);', litonly: 'o = vec4(lit(col, 0.97, 0.0, Nb, vWp, sh, 1.0), a);' };
const S = await startServer(+(process.env.PORT || 10891)), res = {};
for (const [name, to] of Object.entries(VARIANTS)) {
  const B = await launch(), { ctx, page } = await open(B, S.base, { scale: 1 });
  try {
    res[name] = await page.evaluate(([from, to]) => { window.__repl = 0; const f = WebGL2RenderingContext.prototype.shaderSource; WebGL2RenderingContext.prototype.shaderSource = function (sh, src) { if (src.includes(from)) { window.__repl++; src = src.replace(from, to); } return f.call(this, sh, src); }; return 'patched'; }, [FROM, to]);
    await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
    await page.evaluate(([t]) => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); }, [SHOT.t]); await frames(3);
    await page.evaluate(([id, dist, height, rel, fov]) => { const th = window.btApp.theatre, st = th.stage, k = th.layer.units.findIndex(u => u.id === id); const v = th.viewFor(st.cx[k], st.cz[k], { dist, height, yaw: st.ch[k] + rel }); if (fov) v.fov = fov; th.controls.flyTo(v, 0); document.querySelector('#bt-overlay').style.visibility = 'hidden'; }, [SHOT.unit, SHOT.dist, SHOT.height, SHOT.rel, SHOT.fov]);
    await frames(6); await wait(page, 1200); await frames(4); res[name] = { replaced: await page.evaluate(() => window.__repl) };
    await page.screenshot({ path: path.join(OUT, name + '.jpg'), type: 'jpeg', quality: 80 });
  } catch (e) { res[name] = { err: String(e && e.stack || e).slice(0, 400) }; }
  await ctx.close(); await B.close();
}
fs.writeFileSync(path.join(OUT, 'probe.json'), JSON.stringify(res, null, 1)); console.log(JSON.stringify(res)); await S.close();
