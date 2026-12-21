// Round 9 (gap G9): the flags at 1 to 3 m, in the real shell, software GL. For the national colour, the regimental colour (the marked gap) and the Confederate battle flag, the bearer's flag in a calm and in a breeze (the wind is forced
// through the host's own setFlagWind, as the weather timeline would give it), at 2.5 m and at 1.2 m, and the same flag from the other side. A person LOOKS at the pictures. Nothing is added to the product: the camera is moved and the clock is set.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema9-flags-shots.mjs <outdir> [minute: 2 Jul 17:05 by default]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema9-flags'); fs.mkdirSync(OUT, { recursive: true });
const T = (+process.argv[3]) || ((30 + 2 - 1) * 1440 + 17 * 60 + 5);
const S = await startServer(10797), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1 }); const res = { errors: [], frames: {} };
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(t => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); th.setPlaying(false); }, T); await frames(4);
  // the bearers: a figure whose outfit variant carries a flag kind; one of each kind that stands on the field now
  const bearers = await page.evaluate(() => {
    const th = window.btApp.theatre, D = th.host.crowd.D, st = th.stage, L = th.layer, out = {}; if (!D || !D.inst) return { err: 'no crowd data' };
    for (let i = 0; i < L.units.length; i++) { if (!st.present[i] || L.units[i].children.length) continue; const w = st.w.units[i]; if (!w || !w.count) continue;
      for (let k = 0; k < w.count; k++) { const f = w.first + k, v = D.inst[f * 4] & 65535, kind = D.varInfo[v * 4 + 3] >> 8; if (kind > 0 && !out[kind]) { out[kind] = { ui: i, id: L.units[i].id, k, f, kind }; break; } } }
    return out;
  }); res.bearers = bearers; console.log('bearers', JSON.stringify(bearers));
  const force = async (speed, wx, wz) => page.evaluate(([s, x, z]) => { const th = window.btApp.theatre, h = th.host; if (!h.__setFlagWind) h.__setFlagWind = h.setFlagWind.bind(h); h.setFlagWind = o => h.__setFlagWind({ ...o, speed: s, x, z }); }, [speed, wx, wz]);
  // the camera stands d metres in front of the bearer (turned `side` x 0.5 rad to one side) at h metres up and looks at 2 m over his feet: the cloth, which hangs from the staff beside him, fills the lower left of the picture
  const shoot = async (name, b, d, side, h = 1.7) => {
    const cam = await page.evaluate(([ui, k, d, side, h]) => { const th = window.btApp.theatre, st = th.stage, q = [0, 0, 0], w = st.w.units[ui]; st.individualPlace(w.first + k, q); const mx = q[0], mz = q[1], yaw0 = q[2] + Math.PI + side * 0.5, x = mx - Math.sin(yaw0) * d, z = mz - Math.cos(yaw0) * d, y = th.T.h(x, z) + h, ay = th.T.h(mx, mz) + 2.0; th.controls.flyTo({ x, y, z, yaw: Math.atan2(mx - x, mz - z), pitch: Math.atan2(ay - y, d), fov: 50 }, 0); th.focusOverrideM = d; return { man: [mx, mz], eye: [x, y, z] }; }, [b.ui, b.k, d, side, h]);
    await frames(3); await wait(page, 500); await frames(2); await page.screenshot({ path: path.join(OUT, name + '.png') }); res.frames[name] = { ...cam, d, side, kind: b.kind, unit: b.id }; console.log('frame', name);
  };
  for (const [kind, nm] of [[1, 'national'], [2, 'regimental'], [4, 'battle']]) { const b = bearers[kind]; if (!b) { res.errors.push('no bearer of kind ' + kind); continue; }
    await force(0, 0, 1); await shoot(`${nm}-calm-2_5`, b, 2.5, 0.6); await force(7, 0.6, 0.8); await shoot(`${nm}-breeze-2_5`, b, 2.5, 0.6); await shoot(`${nm}-breeze-1_2`, b, 1.2, 0.6, 1.9); }
} catch (e) { res.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
res.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'flags.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
