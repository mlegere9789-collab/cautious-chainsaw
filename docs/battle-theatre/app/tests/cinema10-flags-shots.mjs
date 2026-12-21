// Round 10 (gap G9): the flags again, this time with a bearer of each kind that stands ON the loaded ground (round 9's Confederate bearer stood at the edge of it, over 3 km from the middle, and its cloth never came into a frame), at 2.5 m, 1.2 m and at distance (25, 60, 100 m)
// so that the scale of a flag from afar is seen. The wind is forced through the host's own setFlagWind. Software GL. A person LOOKS at the pictures. Nothing is added to the product: the camera is moved and the clock is set.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema10-flags-shots.mjs <outdir> [kinds: 1,2,4] [minute: default 3 Jul 15:30]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema10-flags'); fs.mkdirSync(OUT, { recursive: true });
const KINDS = (process.argv[3] || '1,2,4').split(',').map(Number), T = (+process.argv[4]) || ((30 + 3 - 1) * 1440 + 15 * 60 + 30);
const S = await startServer(10797), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1 }); const res = { errors: [], frames: {}, T };
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(t => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); th.setPlaying(false); }, T); await frames(4);
  if (process.env.ANYWHERE) await page.evaluate(() => { window.__anywhere = true; });      // round 11: a bearer anywhere on the stage (a Union cavalry regiment's guidon stands outside the loaded ground at the sampled minutes; the apron has ground under it now)
  const bearers = await page.evaluate(() => {
    const th = window.btApp.theatre, D = th.host.crowd.D, st = th.stage, L = th.layer, out = {}; if (!D || !D.inst) return { err: 'no crowd data' }; const q = [0, 0, 0];
    for (let i = 0; i < L.units.length; i++) { if (!st.present[i] || L.units[i].children.length) continue; const w = st.w.units[i]; if (!w || !w.count) continue;
      for (let k = 0; k < w.count; k++) { const f = w.first + k, v = D.inst[f * 4] & 65535, kind = D.varInfo[v * 4 + 3] >> 8; if (kind <= 0) continue; st.individualPlace(w.first + k, q); if (!window.__anywhere && !th.geo.inside(q[0], q[1], 400)) continue; const d = Math.hypot(q[0], q[1]); if (!out[kind] || d < out[kind].d) out[kind] = { ui: i, id: L.units[i].id, k, f, kind, d: Math.round(d) }; } }
    return out;
  }); res.bearers = bearers; console.log('bearers', JSON.stringify(bearers));
  const force = async (speed, wx, wz) => page.evaluate(([s, x, z]) => { const th = window.btApp.theatre, h = th.host; if (!h.__setFlagWind) h.__setFlagWind = h.setFlagWind.bind(h); h.setFlagWind = o => h.__setFlagWind({ ...o, speed: s, x, z }); }, [speed, wx, wz]);
  const shoot = async (name, b, d, side, h = 1.7, fov = 50, aimH = 2.0) => {
    const cam = await page.evaluate(([ui, k, d, side, h, fov, aimH]) => { const th = window.btApp.theatre, st = th.stage, q = [0, 0, 0], w = st.w.units[ui]; st.individualPlace(w.first + k, q); const mx = q[0], mz = q[1], yaw0 = q[2] + Math.PI + side * 0.5, x = mx - Math.sin(yaw0) * d, z = mz - Math.cos(yaw0) * d, y = th.T.h(x, z) + h, ay = th.T.h(mx, mz) + aimH; th.controls.flyTo({ x, y, z, yaw: Math.atan2(mx - x, mz - z), pitch: Math.atan2(ay - y, d), fov }, 0); th.focusOverrideM = d; return { man: [mx, mz], eye: [x, y, z] }; }, [b.ui, b.k, d, side, h, fov, aimH]);
    await frames(3); await wait(page, 500); await frames(2); await page.screenshot({ path: path.join(OUT, name + '.png') }); res.frames[name] = { ...cam, d, side, kind: b.kind, unit: b.id }; console.log('frame', name);
  };
  if (process.env.ONLY) { const b = bearers[KINDS[0]]; for (const spec of process.env.ONLY.split(';')) { const [nm, d, side, h, fov, aimH] = spec.split(',').map((v, i) => i ? +v : v); await force(7, 0.6, 0.8); await shoot(nm, b, d, side, h, fov, aimH); } throw new Error('ONLY done'); }
  const names = { 1: 'national', 2: 'regimental', 4: 'battle' };
  for (const kind of KINDS) { const b = bearers[kind], nm = names[kind] || 'k' + kind; if (!b) { res.errors.push('no bearer of kind ' + kind + ' on the ground'); continue; }
    await force(7, 0.6, 0.8); await shoot(`${nm}-breeze-4`, b, 4.0, 1.0, 3.0, 45, 2.0); await shoot(`${nm}-breeze-2_5`, b, 2.5, 1.2, 2.6, 50, 2.1);
    await force(0, 0, 1); await shoot(`${nm}-calm-4`, b, 4.0, 1.0, 3.0, 45, 2.0);
    await force(7, 0.6, 0.8); await shoot(`${nm}-d25`, b, 25, 1.0, 5.0, 25, 2.0); await shoot(`${nm}-d100`, b, 100, 1.0, 9.0, 12, 2.0);
  }
} catch (e) { res.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
res.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'flags.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
