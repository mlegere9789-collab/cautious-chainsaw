// Round 6 review frames: the film view (cinema on, panels away) at key moments of every day, deviceScaleFactor 1 (software GL), plus per-shot frame times and pixel statistics.
// A person LOOKS at the pictures; the numbers only say what changed. Software GL: the real-GPU confirmation stays owed.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema-round6.mjs <outdir> [name,name,...]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema-round6'), ONLY = process.argv[3] ? process.argv[3].split(',') : null; fs.mkdirSync(OUT, { recursive: true });
const D0 = { 6: 0, 7: 30, 8: 61, 9: 92, 10: 122, 11: 153 };
const at = (m, d, h = 0, mm = 0) => (D0[m] + d - 1) * 1440 + h * 60 + mm;
const PI = Math.PI;
export const SHOTS = [
  { name: '1jul-dawn-herr', t: at(7, 1, 5, 5), place: 'McPherson Ridge', dist: 500, height: 60, yaw: PI * .5 },
  { name: '1jul-mcpherson-0900', t: at(7, 1, 9, 30), place: 'McPherson Ridge', dist: 260, height: 26, yaw: -PI * .35 },
  { name: '1jul-town-1500', t: at(7, 1, 15, 30), place: 'The Diamond', dist: 320, height: 60, yaw: PI * .1 },
  { name: '1jul-cemetery-hill-dusk', t: at(7, 1, 19, 40), place: 'Cemetery Hill', dist: 300, height: 50, yaw: PI * .75 },
  { name: '2jul-dawn-cemetery-hill', t: at(7, 2, 4, 50), place: 'Cemetery Hill', dist: 340, height: 60, yaw: -PI * .25 },
  { name: '2jul-wheatfield-1745', t: at(7, 2, 17, 45), place: 'The Wheatfield', dist: 200, height: 28, yaw: PI * .6 },
  { name: '2jul-devils-den-1645', t: at(7, 2, 16, 45), place: "Devil's Den", dist: 220, height: 30, yaw: -PI * .1 },
  { name: '2jul-lrt-1740', t: at(7, 2, 17, 40), place: 'Little Round Top', dist: 170, height: 24, yaw: PI * .4 },
  { name: '2jul-peach-orchard-1800', t: at(7, 2, 18, 0), place: 'The Peach Orchard', dist: 240, height: 30, yaw: PI * .5 },
  { name: '2jul-culps-2030', t: at(7, 2, 20, 30), place: "Culp's Hill", dist: 220, height: 30, yaw: PI * .25 },
  { name: '2jul-night-2300', t: at(7, 2, 23, 0), place: "Culp's Hill", dist: 240, height: 34, yaw: -PI * .25 },
  { name: '3jul-culps-0600', t: at(7, 3, 6, 0), place: "Culp's Hill", dist: 240, height: 34, yaw: PI * .25 },
  { name: '3jul-cannonade-1320', t: at(7, 3, 13, 20), place: 'Cemetery Ridge', dist: 220, height: 24, yaw: -PI / 2 },
  { name: '3jul-cannonade-1340-wide', t: at(7, 3, 13, 40), place: 'The Angle', dist: 700, height: 160, yaw: -PI / 2 },
  { name: '3jul-advance-1500', t: at(7, 3, 15, 0), place: 'The Angle', dist: 520, height: 60, yaw: -PI / 2 },
  { name: '3jul-angle-1525', t: at(7, 3, 15, 25), place: 'The Angle', dist: 160, height: 22, yaw: -PI / 2 },
  { name: '3jul-dusk-1930', t: at(7, 3, 19, 30), place: 'Cemetery Ridge', dist: 400, height: 60, yaw: -PI / 2 },
  { name: '3jul-night-2300', t: at(7, 3, 23, 0), place: 'Cemetery Hill', dist: 260, height: 40, yaw: PI * .75 },
  { name: '4jul-dawn-0430', t: at(7, 4, 4, 30), place: 'Cemetery Ridge', dist: 400, height: 50, yaw: -PI / 2 },
  { name: '4jul-seminary-1400', t: at(7, 4, 14, 0), place: 'Seminary Ridge', dist: 400, height: 50, yaw: PI * .5 },
  { name: '5jul-hagerstown-0600', t: at(7, 5, 6, 0), place: 'Hagerstown Road', dist: 400, height: 50, yaw: PI * .5 },
  { name: '4jul-chambersburg-1400', t: at(7, 4, 14, 0), place: 'Chambersburg Pike', dist: 400, height: 50, yaw: PI * .5 },
  { name: 'hospital-spangler-0900', t: at(7, 3, 9, 0), place: 'Spangler farm', dist: 140, height: 22, yaw: PI * .25 },
  { name: 'hospital-trostle-1900', t: at(7, 2, 19, 0), place: 'Trostle house', dist: 140, height: 22, yaw: PI * .25 },
  { name: 'epilogue-1119', t: at(11, 19, 12, 0), place: 'Evergreen Cemetery gatehouse', dist: 300, height: 50, yaw: PI * .75, chapter: 'epilogue' },
];
if (import.meta.url === `file://${process.argv[1]}`) {
  const S = await startServer(10798), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1, w: 1280, h: 720 }); const stats = { shots: {}, errors: [] };
  try {
    await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
    await page.evaluate(() => window.btApp.theatre.ensureGazetteer());
    for (const s of SHOTS) {
      if (ONLY && !ONLY.includes(s.name)) continue;
      const ch = s.chapter || 'battle';
      if (!await page.evaluate(n => !!window.btApp.theatre.gazetteerCenter(n), s.place)) { stats.shots[s.name] = { skipped: 'place not on the loaded ground: ' + s.place }; console.log('skip', s.name, s.place); continue; }
      await page.evaluate(([t, ch]) => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: ch }); }, [s.t, ch]); await frames(3);
      await page.evaluate(([name, o]) => { const th = window.btApp.theatre, c = th.gazetteerCenter(name); if (!c) throw new Error('place ' + name); th.controls.flyTo(th.viewFor(c.x, c.z, o), 0); }, [s.place, { dist: s.dist, height: s.height, yaw: s.yaw }]);
      await frames(4); await wait(page, 800); await frames(2);
      const ft = await page.evaluate(async () => { const a = window.btApp, o = []; for (let i = 0; i < 5; i++) { const t0 = performance.now(); await a.frames(1); o.push(Math.round(performance.now() - t0)); } return o; });
      await page.screenshot({ path: path.join(OUT, s.name + '.png') });
      stats.shots[s.name] = Object.assign({ frameMs: ft }, await page.evaluate(() => { const th = window.btApp.theatre; return { t: th.state.t, present: window.btApp.present().filter(Boolean).length, light: { exposure: th.light.exposure, lum: th.light.lum }, sample: th.sample && { alt: th.sample.sunAlt, moon: th.sample.moonAlt }, wx: th.wx && { cloud: th.wx.cloud, precip: th.wx.precip && th.wx.precip.kind } }; }));
      console.log('shot', s.name, ft.join(','));
    }
  } catch (e) { stats.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
  stats.console = (log.errors || []).slice(0, 20); stats.pageerrors = log.pageerrors || [];
  fs.writeFileSync(path.join(OUT, 'stats' + (ONLY ? '-' + ONLY.join('+').slice(0, 40) : '') + '.json'), JSON.stringify(stats, null, 1)); await ctx.close(); await B.close(); await S.close();
}
