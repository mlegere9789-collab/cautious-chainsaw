// Round 12 (DEC-CIN12-6): the guidon bearer of a cavalry regiment, found by his instance flag, seen from 6 and 14 m at the height of a man standing, the lens focused on him, the 2D overlay hidden.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema12-guidon-shot.mjs <outdir> [unit]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/guidon'), UNIT = process.argv[3] || 'us-cav-2d-gregg-16pa'; fs.mkdirSync(OUT, { recursive: true });
const S = await startServer(+(process.env.PORT || 10797)), B = await launch(), { ctx, page } = await open(B, S.base, { scale: 1 }); const res = {};
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(() => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(((30 + 3 - 1) * 1440) + 14 * 60, { chapter: 'battle' }); }); await frames(3);
  for (const [name, side, dist, up] of [['guidon-6m', 0.5, 6, 1.9], ['guidon-14m', 0.5, 14, 2.6]]) {
    const info = await page.evaluate(([id, side, dist, up]) => {
      const a = window.btApp, th = a.theatre, st = th.stage, k = th.layer.units.findIndex(u => u.id === id), w = st.w.units[k], c = th.host.crowd, q = [0, 0, 0]; if (k < 0 || !c || !c.inst) return { err: 'no unit or crowd' };
      let b = -1; for (let j = 0; j < w.count; j++) if ((c.inst[(w.first + j) * 4 + 3] & 1) === 1) { b = j; break; } if (b < 0) return { err: 'no bearer' };
      st.individualPlace(w.first + b, q); const gx = q[0], gz = q[1], gy = th.T.h(gx, gz), yaw = st.ch[k] + side * Math.PI, ex = gx + Math.sin(yaw) * dist, ez = gz + Math.cos(yaw) * dist, ey = th.T.h(ex, ez) + up;
      const dx = gx - ex, dy = gy + 2.4 - ey, dz = gz - ez; th.cam.set(ex, ey, ez, Math.atan2(dx, dz), Math.atan2(dy, Math.hypot(dx, dz)), 38); th.focusOverrideM = dist; return { bearer: b, x: Math.round(gx), z: Math.round(gz), unitCount: w.count };
    }, [UNIT, side, dist, up]);
    await frames(6); await wait(page, 800); await frames(3); await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = 'hidden'; }); await frames(2);
    await page.screenshot({ path: path.join(OUT, name + '.jpg'), type: 'jpeg', quality: 90 }); await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = ''; }); res[name] = info;
  }
} catch (e) { res.error = String(e && e.stack || e).slice(0, 600); console.error(e); }
fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
