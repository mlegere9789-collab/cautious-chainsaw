// Round 14: which pass paints the pale grey blotches on the fields? The frame of round 13 `mass-cemetery-ridge` (3 July 12:50) is drawn with one part of the picture switched off at a time:
// the vegetation ground cover (decals), the apron, the trees, the units' plates and marks (2D overlay), the weather pass (stage ext), the structures; the blotch is then in or out of the picture.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/blotch-probe14.mjs <outdir>
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/blotch-probe14'); fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const S = await startServer(+(process.env.PORT || 10851)), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1 }); const res = {};
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(([t]) => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); }, [minOf(7, 3, 12, 50)]); await frames(3);
  await page.evaluate(() => { const th = window.btApp.theatre, st = th.stage, k = th.layer.units.findIndex(u => u.id === 'us-2c-2d-hall-19ma'); const v = th.viewFor(st.cx[k], st.cz[k], { dist: 650, height: 220, yaw: st.ch[k] + Math.PI * .5 }); v.fov = 34; th.controls.flyTo(v, 0); });
  await frames(6); await wait(page, 1200); await frames(3);
  const shot = async name => { await frames(3); await wait(page, 600); await page.screenshot({ path: path.join(OUT, name + '.jpg'), type: 'jpeg', quality: 80 }); };
  await shot('0-base');
  await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = 'hidden'; }); await shot('1-overlay-off');
  const part = async (p, v) => page.evaluate(([p, v]) => window.btApp.theatre.vegetation.setPart(p, v), [p, v]);
  await part('ground', false); await shot('2-ground-off'); await part('ground', true);
  await part('apron', false); await shot('3-apron-off'); await part('apron', true);
  await part('feather', false); await shot('4-feather-off'); await part('feather', true);
  await page.evaluate(() => { const th = window.btApp.theatre; th.vegetation.setOn(false); }); await shot('5-vegetation-off'); await page.evaluate(() => window.btApp.theatre.vegetation.setOn(true));
  res.parts = await page.evaluate(() => { const th = window.btApp.theatre; return { vegParts: th.vegetation.parts(), keys: Object.keys(th).filter(k => /weather|fx|struct|ext/i.test(k)) }; });
  // the weather pass and the structures, if the host exposes a switch
  res.hostKeys = await page.evaluate(() => { const h = window.btApp.host; return Object.keys(h).filter(k => !/^_/.test(k)).slice(0, 60); });
} catch (e) { res.err = String(e && e.stack || e).slice(0, 800); }
fs.writeFileSync(path.join(OUT, 'probe.json'), JSON.stringify(res, null, 1)); console.log(JSON.stringify(res)); await ctx.close(); await B.close(); await S.close();
