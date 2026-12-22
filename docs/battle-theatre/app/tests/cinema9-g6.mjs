// Round 9, gap G6 (November shadows), second probe: where do the hard-edged dark polygons of the epilogue frame (3 July 1863's critique: before/epilogue-1119.jpg) come from? The same camera, with each candidate switched off in turn:
// the shadow passes, the vegetation layer (ground cover and trees), the trees alone. A person LOOKS at the pictures. Software GL.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema9-g6.mjs <outdir>
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema9-g6'); fs.mkdirSync(OUT, { recursive: true });
const at = (m, d, h = 0, mm = 0) => ({ 11: 153 }[m] + d - 1) * 1440 + h * 60 + mm, PI = Math.PI;
const S = await startServer(10798), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1, w: 1280, h: 720 }); const res = { errors: [], frames: {} };
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n); await page.evaluate(() => window.btApp.theatre.ensureGazetteer());
  await page.evaluate(t => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'epilogue' }); }, at(11, 19, 12, 0)); await frames(3);
  await page.evaluate(([name, o]) => { const th = window.btApp.theatre, c = th.gazetteerCenter(name); th.controls.flyTo(th.viewFor(c.x, c.z, o), 0); }, ['Evergreen Cemetery gatehouse', { dist: 300, height: 50, yaw: PI * .75 }]);
  const snap = async (name, pre) => { if (pre) await page.evaluate(pre); await frames(3); await wait(page, 600); await frames(2); await page.screenshot({ path: path.join(OUT, name + '.png') }); res.frames[name] = await page.evaluate(() => { const R = window.btApp.host.R; return { shadows: R.o.flags.shadows, veg: window.btApp.theatre.vegetation.status().on }; }); console.log('frame', name, JSON.stringify(res.frames[name])); };
  await snap('default');
  await snap('trees-off', () => { window.btApp.theatre.vegetation.setPart('trees', false); });
  await snap('trees-off-ground-off', () => { window.btApp.theatre.vegetation.setPart('ground', false); });
  await snap('ground-off-trees-on', () => { window.btApp.theatre.vegetation.setPart('trees', true); });
  await snap('all-on-again', () => { window.btApp.theatre.vegetation.setPart('ground', true); });
} catch (e) { res.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
res.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'g6.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
