// Round 14: the product on WebGPU with the REAL canvas on the software adapter. The recipe the earlier lane found (tests/results/weather3d-webgpu/xvfb-probe, set H5): headed Chrome under Xvfb with
// `--use-vulkan=swiftshader --disable-vulkan-surface` besides the harness flags; with the headless default flags the first present loses the device (probe14d, a page with no product code). The frame `mass-cemetery-ridge`
// and a close frame are drawn and kept, and the page's WebGPU state is reported.
//   BT_API=webgpu tools/horde/bench.sh xvfb-run -a node docs/battle-theatre/app/tests/webgpu-real14.mjs <outdir>
import fs from 'node:fs'; import path from 'node:path';
import { chromium } from '../../../../node_modules/playwright-core/index.mjs';
import { GPU_ARGS, SW_ARGS, startServer, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/webgpu-real14'); fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const S = await startServer(+(process.env.PORT || 10931)), msgs = [];
const B = await chromium.launch({ channel: 'chrome', headless: false, args: [...GPU_ARGS, ...SW_ARGS, '--use-vulkan=swiftshader', '--disable-vulkan-surface'] });
const { ctx, page } = await open(B, S.base, { scale: 1 }); page.on('console', m => msgs.push(m.type() + ': ' + m.text().slice(0, 300)));
let res = {};
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  res.api = await page.evaluate(() => window.btApp.api);
  const SHOTS = [{ n: 'mass-cemetery-ridge', t: minOf(7, 3, 12, 50), unit: 'us-2c-2d-hall-19ma', dist: 650, height: 220, rel: Math.PI * .5, fov: 34 }, { n: 'day-close-front', t: minOf(7, 2, 17, 5), unit: 'us-3c-1d-trobriand-5mi', dist: 40, height: 3, rel: 0, fov: 0 }];
  for (const s of SHOTS) {
    await page.evaluate(([t]) => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); }, [s.t]); await frames(3);
    await page.evaluate(([id, dist, height, rel, fov]) => { const th = window.btApp.theatre, st = th.stage, k = th.layer.units.findIndex(u => u.id === id); const v = th.viewFor(st.cx[k], st.cz[k], { dist, height, yaw: st.ch[k] + rel }); if (fov) v.fov = fov; th.controls.flyTo(v, 0); }, [s.unit, s.dist, s.height, s.rel, s.fov]);
    await frames(6); await wait(page, 1500); await frames(3); await page.screenshot({ path: path.join(OUT, s.n + '.jpg'), type: 'jpeg', quality: 85 });
  }
  res.lost = await page.evaluate(() => (window.btApp.host && window.btApp.host.R && window.btApp.host.R.dev) ? 'device present' : 'no device');
} catch (e) { res.err = String(e && e.stack || e).slice(0, 800); }
fs.writeFileSync(path.join(OUT, 'real14.json'), JSON.stringify({ res, console: msgs.slice(0, 30) }, null, 1)); console.log(JSON.stringify(res)); console.log(msgs.slice(0, 12).join('\n'));
await ctx.close(); await B.close(); await S.close();
