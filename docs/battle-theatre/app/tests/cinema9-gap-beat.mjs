// Round 9 (DEC-CIN9-8): the Little Round Top gap beat, played by the real director in the real shell, software GL: frames at 0.15, 0.5 and 0.9 of the shot, with the caption (the gap sentence stays on the picture). A person LOOKS at them.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema9-gap-beat.mjs <outdir>
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
import { SHOTS } from '../src/director.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema9-gap'); fs.mkdirSync(OUT, { recursive: true });
const I = SHOTS.findIndex(s => s.id === 'round-top-gap'), S = await startServer(10799), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1 }); const res = { errors: [], frames: {}, index: I };
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(i => window.btApp.theatre.playFilm(i), I); await frames(2);
  for (const u of [0.15, 0.5, 0.9]) {
    for (let n = 0; n < 400; n++) { const s = await page.evaluate(() => { const d = window.btApp.theatre.director; return { u: d.u, i: d.i, active: d.active, phase: d.phase }; }); if (s.i !== I || !s.active) { res.errors.push('left the shot: ' + JSON.stringify(s)); break; } if (s.u >= u) break; await frames(2); }
    await page.evaluate(() => window.btApp.theatre.director.pause()); await frames(3); await wait(page, 500);
    const st = await page.evaluate(() => { const th = window.btApp.theatre, d = th.director, cap = document.querySelector('#bt-cine-gap'); return { u: d.u, aim: d.aim && { x: d.aim.x, z: d.aim.z }, framing: d.framing, gapHidden: cap ? cap.hidden : null, gapText: cap ? cap.textContent.slice(0, 80) : null, cam: { x: th.cam.x, y: th.cam.y, z: th.cam.z } }; });
    await page.screenshot({ path: path.join(OUT, 'gap-' + String(u).replace('.', '_') + '.png') }); res.frames[u] = st; console.log('frame', u, JSON.stringify(st).slice(0, 300));
    await page.evaluate(() => window.btApp.theatre.director.pause()); await frames(1);
  }
} catch (e) { res.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
res.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'gap.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
