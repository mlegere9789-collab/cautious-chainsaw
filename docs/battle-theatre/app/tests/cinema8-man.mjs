// Round 8: a still sequence of ONE man at the shot, 5 m from him (the open item of rounds 6 and 7: the recoil of a man's body at the shot could not be judged at 30 m). The unit, the man and the shot are the layer's: the unit's own
// infantry fire plan (the record's window, the plan's pace; plausible-procedural) says when this man fires; frames are taken at offsets around that shot time with the clock paused between them. Software GL: a person LOOKS at the
// pictures; the real-GPU confirmation stays owed. Nothing is added to the product: the camera is moved and the clock is set, as a viewer could.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema8-man.mjs <outdir> [unitId] [t_minute_offset_into_window] [rel_yaw_in_pi: the camera's turn to one side of the man's front] [figure_fraction]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema8-man'), UNIT = process.argv[3] || 'us-3c-1d-trobriand-5mi', T0 = +(process.argv[4] || 35), REL = +(process.argv[5] || 0.18) * Math.PI, FRAC = +(process.argv[6] || 0.4);
fs.mkdirSync(OUT, { recursive: true });
const OFFS = [-3, -1, -0.4, -0.12, 0, 0.12, 0.3, 0.6, 1.2, 3];
const S = await startServer(10795), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1 }); const res = { errors: [], unit: UNIT, frames: {} };
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  const t0 = await page.evaluate(([id, off]) => { const th = window.btApp.theatre, L = th.layer, ws = L.infantryFireWindows(th.stage.choices || {}), w = ws.find(x => x.units.includes(id)); return w ? { from: w.from_min, to: w.to_min, id: w.id, tier: w.tier } : null; }, [UNIT, T0]);
  if (!t0) throw new Error('no window for ' + UNIT); res.window = t0; const tStart = t0.from + T0;
  await page.evaluate(t => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); th.setPlaying(false); }, tStart); await frames(4);
  // the man: the one nearest the middle of the line, among those that nothing stands between the camera and (the camera is at the man's front, REL radians to one side, D metres off), then his shot: the unit's own plan
  const D = 5, pick = await page.evaluate(([id, frac, tMin, rel, D]) => {
    const th = window.btApp.theatre, st = th.stage, ui = th.layer.units.findIndex(u => u.id === id), ua = th.host.crowd.driver.ua[ui]; if (!ua) return { err: 'no animator' };
    const tS = tMin * 60, seg = ua.segs.find((s, i) => s.plan && s.activity === 'fire' && tS >= s.t0 && (i + 1 >= ua.segs.length || tS < ua.segs[i + 1].t0)); if (!seg) return { err: 'no fire segment at the minute', segs: ua.segs.map(s => [s.activity, s.t0]) };
    const p = seg.plan, n = p.n, w = st.w.units[ui], q = [0, 0, 0], P = []; for (let g = 0; g < n; g++) { st.individualPlace(w.first + g, q); P.push([q[0], q[1], q[2]]); }
    const eyeOf = g => { const yaw = P[g][2] + Math.PI + rel; return { yaw, x: P[g][0] - Math.sin(yaw) * D, z: P[g][1] - Math.cos(yaw) * D }; };
    const occl = g => { const e = eyeOf(g), dx = Math.sin(e.yaw), dz = Math.cos(e.yaw); let c = 0; for (let j = 0; j < n; j++) { if (j === g) continue; const ax = P[j][0] - e.x, az = P[j][1] - e.z, al = ax * dx + az * dz; if (al > 0.2 && al < D + 0.2) { const lat = Math.abs(ax * dz - az * dx); if (lat < 0.45) c++; } } return c; };
    let best = -1, bd = 1e9; const target = Math.floor(n * frac); for (let g = 0; g < n; g++) { if (occl(g) === 0) { const d = Math.abs(g - target); if (d < bd) { bd = d; best = g; } } }
    if (best < 0) return { err: 'every man has another between him and the camera' };
    const i = best, k = p.firstShotIndexAfter(i, tS), ts = p.shotTime(i, k), b = p.boundary(i, k);
    return { ui, n, i, k, ts, b, yawMan: P[i][2], cycleS: p.cycleBase[i], describe: p.describe(), shotsOfMan: [0, 1, 2].map(j => p.shotTime(i, k + j)) };
  }, [UNIT, FRAC, tStart, REL, D]);
  if (pick.err) throw new Error(JSON.stringify(pick)); res.pick = pick; console.log('pick', JSON.stringify(pick).slice(0, 400));
  for (const o of OFFS) {
    const ts = pick.ts + o, name = 'man' + (o < 0 ? 'm' : 'p') + Math.abs(o).toFixed(2).replace('.', '_');
    await page.evaluate(t => { const th = window.btApp.theatre; th.setTime(t, { chapter: 'battle' }); th.setPlaying(false); }, ts / 60); await frames(3);
    const cam = await page.evaluate(([ui, g, rel, d]) => {
      const th = window.btApp.theatre, st = th.stage, q = [0, 0, 0], w = st.w.units[ui]; st.individualPlace(w.first + g, q); const mx = q[0], mz = q[1], yaw0 = q[2] + Math.PI + rel, x = mx - Math.sin(yaw0) * d, z = mz - Math.cos(yaw0) * d, y = th.T.h(x, z) + 1.5, ay = th.T.h(mx, mz) + 1.25;
      const yaw = Math.atan2(mx - x, mz - z), pitch = Math.atan2(ay - y, d); th.controls.flyTo({ x, y, z, yaw, pitch, fov: 34 }, 0); th.focusOverrideM = d;       // the lens is focused on the man (the scripted camera names its focus) return { man: [Math.round(mx * 100) / 100, Math.round(mz * 100) / 100], eye: [Math.round(x * 10) / 10, Math.round(y * 10) / 10, Math.round(z * 10) / 10] };
    }, [pick.ui, pick.i, REL, D]); await frames(2); await wait(page, 400); await frames(1);
    await page.screenshot({ path: path.join(OUT, name + '.png') });
    res.frames[name] = { off: o, tSec: ts, ...cam, act: await page.evaluate(ui => window.btApp.theatre.stage.act[ui], pick.ui) }; console.log('frame', name, JSON.stringify(res.frames[name]));
  }
} catch (e) { res.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
res.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'man.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
