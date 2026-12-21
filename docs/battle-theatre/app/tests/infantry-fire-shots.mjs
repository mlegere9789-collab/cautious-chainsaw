// Review frames of the infantry fire (DEC-INFFIRE-6): a firing line in the film view, in software GL, with the control frames before and after the window of the same regiment. A person LOOKS at the images and writes what is wrong
// (GOVERNANCE/horde/INFANTRY-FIRE-FRAMES-2026-12-21.md). The picture is what SwiftShader draws; the real-GPU confirmation stays owed.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/infantry-fire-shots.mjs <outdir> [name,name,...]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/infantry-fire-shots'), ONLY = process.argv[3] ? process.argv[3].split(',') : null; fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
// unit: roster id; dist / height in metres, yaw relative to the unit's heading (pi: from behind its front, 0: from its front)
export const SHOTS = [
  { name: 'five-mi-before', t: minOf(7, 2, 16, 20), unit: 'us-3c-1d-trobriand-5mi', dist: 70, height: 20, rel: Math.PI * .8 },
  { name: 'five-mi-fire-close', t: minOf(7, 2, 16, 40), unit: 'us-3c-1d-trobriand-5mi', dist: 55, height: 16, rel: Math.PI * .8 },
  { name: 'five-mi-fire-side', t: minOf(7, 2, 16, 45), unit: 'us-3c-1d-trobriand-5mi', dist: 90, height: 22, rel: Math.PI * .5 },
  { name: 'five-mi-fire-wide', t: minOf(7, 2, 16, 50), unit: 'us-3c-1d-trobriand-5mi', dist: 260, height: 80, rel: Math.PI * .8 },
  { name: 'seven-mi-fire', t: minOf(7, 2, 17, 10), unit: 'us-2c-2d-hall-7mi', dist: 70, height: 20, rel: Math.PI * .8 },
  { name: 'seven-mi-after', t: minOf(7, 2, 19, 50), unit: 'us-2c-2d-hall-7mi', dist: 70, height: 20, rel: Math.PI * .8 },
  { name: 'culps-0430', t: minOf(7, 3, 4, 30), unit: 'us-12c-2d-kane-111pa', dist: 75, height: 20, rel: Math.PI * .8 },
  { name: 'culps-1005', t: minOf(7, 3, 10, 5), unit: 'us-12c-2d-candy-29oh', dist: 75, height: 20, rel: Math.PI * .8 },
  { name: 'culps-line', t: minOf(7, 3, 6, 0), unit: 'us-12c-2d-greene-149ny', dist: 240, height: 70, rel: Math.PI * .8 },
  { name: 'five-mi-ground', t: minOf(7, 2, 17, 5), unit: 'us-3c-1d-trobriand-5mi', dist: 22, height: 2.5, rel: Math.PI * .9 },
  { name: 'five-mi-ground-front', t: minOf(7, 2, 17, 5), unit: 'us-3c-1d-trobriand-5mi', dist: 40, height: 3, rel: 0 },
];
if (import.meta.url === `file://${process.argv[1]}`) {
  const S = await startServer(10797), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1 }); const stats = { shots: {}, errors: [] };
  try {
    await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
    for (const s of SHOTS) {
      if (ONLY && !ONLY.includes(s.name)) continue;
      await page.evaluate(([t]) => window.btApp.theatre.setTime(t, { chapter: 'battle' }), [s.t]); await frames(3);
      const info = await page.evaluate(([id, dist, height, rel]) => { const th = window.btApp.theatre, st = th.stage, k = th.layer.units.findIndex(u => u.id === id); if (k < 0) return { err: 'no unit' }; th.controls.flyTo(th.viewFor(st.cx[k], st.cz[k], { dist, height, yaw: st.ch[k] + rel }), 0); return { present: st.present[k], act: st.act[k], x: st.cx[k], z: st.cz[k] }; }, [s.unit, s.dist, s.height, s.rel]);
      await frames(6); await wait(page, 1200); await frames(3);
      const after = await page.evaluate(id => { const th = window.btApp.theatre, st = th.stage, k = th.layer.units.findIndex(u => u.id === id); const fx = window.btApp.fx; return { act: st.act[k], present: st.present[k], count: th.layer.units[k].strength.drawn, smoke: fx && fx.store ? fx.store.n : null }; }, s.unit);
      await page.screenshot({ path: path.join(OUT, s.name + '.png') }); stats.shots[s.name] = { ...info, after, t: s.t }; console.log('shot', s.name, JSON.stringify(after));
    }
  } catch (e) { stats.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
  stats.console = (log.errors || log.slice?.(0, 20) || []);
  fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(stats, null, 1));
  await ctx.close(); await B.close(); await S.close();
}
