// Capture script of the panels of docs/accept/shots-cannonade (software GL; DEC-CIN16-VISUAL-14), adapted from docs/accept/shots-battle-smoke/capture.mjs: same page, camera flight and clock; the scenes are the Great Cannonade's.  (software GL): node capture.mjs <outdir> <label> [scene,...]  (WT=<worktree>); extra scenes peach-orchard, scenario-slocum, culps-hill; every shot is taken twice, after the harness wait (std) and once every animator exists (full). Run one at a time through tools/horde/bench.sh.
// before/after capture of the effects at the same camera and clock: node capture.mjs <outdir> <label> [scene,scene,...]
import fs from 'node:fs'; import path from 'node:path';
const WT = (process.env.WT || '/home/user/wt-smoke') + '/';      // a worktree of the tree to measure (before = origin tip + step 7.8, after = + step 7.9)
const { startServer, launch, open, enter, wait, RENDER } = await import(WT + 'docs/battle-theatre/app/tests/lib.mjs');
const { SHOTS, lumaStats, minOf } = await import(WT + 'tools/accept/lib/gpu_shots.mjs');
const OUT = path.resolve(process.argv[2]); const label = process.argv[3] || 'run'; fs.mkdirSync(OUT, { recursive: true }); const PI = Math.PI;
const CS1 = { 'CF-GUN-WASH-3JUL': 'one_pm', 'CF-GUN-UNION-CANNON-END': 'own' };
const EXTRA = [
  { name: 'cannon-washington-1312', t: minOf(7, 3, 13, 12), unit: 'cs-1c-res-art-washington', dist: 220, height: 30, rel: PI * .6, film: true, fov: 0, choices: CS1 },
  { name: 'cannon-poague-1330', t: minOf(7, 3, 13, 30), unit: 'cs-3c-pender-poague', dist: 260, height: 35, rel: PI * .6, film: true, fov: 0, choices: CS1 },
  { name: 'cannon-mcgilvery-1412', t: minOf(7, 3, 14, 12), unit: 'us-art-reserve-mcgilvery-5ma', dist: 220, height: 30, rel: PI * .6, film: true, fov: 0 },
  { name: 'cannon-washington-1412-rule', t: minOf(7, 3, 14, 12), unit: 'cs-1c-res-art-washington', dist: 220, height: 30, rel: PI * .6, film: true, fov: 0 },
];
const ORDER = (process.argv[4] || 'smoke-cannonade,cannon-washington-1312,cannon-poague-1330,cannon-mcgilvery-1412,cannon-washington-1412-rule').split(',');
const SC = Object.fromEntries([...SHOTS, ...EXTRA].map(s => [s.name, s]));
const S = await startServer(10951), B = await launch(); const { ctx, page, log } = await open(B, S.base, { scale: 1 }); const decode = await ctx.newPage(); await decode.goto('about:blank');
const frames = n => page.evaluate(n => window.btApp.frames(n), n);
const res = { label, renderer: RENDER.renderer, shots: {} };
const state = () => page.evaluate(() => {
  const th = window.btApp.theatre, fh = th.fxOn, fx = fh && fh.fx, drv = th.host.crowd && th.host.crowd.driver, T = { 1: 'musket', 2: 'gun', 3: 'ring', 4: 'fog', 5: 'case', 6: 'shell', 7: 'canister', 8: 'earth', 9: 'ricochet', 10: 'dust', 11: 'flash', 12: 'fuse', 13: 'plume', 14: 'ember' };
  const by = {}; let mass = 0; if (fx) { const a = fx.store.a; for (let i = 0; i < fx.store.n; i++) { const ty = T[a[i * 24 + 4]]; by[ty] = (by[ty] || 0) + 1; mass += a[i * 24 + 6] * Math.exp(-Math.max(0, th.state.t * 60 - a[i * 24 + 3]) / (a[i * 24 + 14] || 1e9)); } }
  const present = Array.from(th.stage.present).filter(x => x === 1).length, built = drv ? drv.ua.filter(Boolean).length : 0, fi = th.fxInfo;
  return { store: fx ? fx.store.n : null, by, massAirKg: +mass.toFixed(3), present, built, shots: fx ? fx.stats().shots : null, fxOut: fh && { ...fh.statsOut }, nSprites: fi && fi.effects.nSprites, nEvents: fi && fi.effects.nEvents, liveEvents: fi && fi.effects.liveEvents, driveState: fi && fi.driveState, text: fi && fi.effects.text, soldiers: window.btApp.stats && window.btApp.stats.soldiers, tris: th.rs && th.rs.tris };
});
try {
  await enter(page, 300000);
  for (const name of ORDER) {
    const s = SC[name]; if (!s) continue; const rec = res.shots[name] = {};
    try {
      await page.evaluate(([t, film, ch]) => { const th = window.btApp.theatre; th.setCinema(!!film); if (ch) { Object.assign(th.state.scenario.choices, ch); th.applyScenario(false); } th.setTime(t, { chapter: 'battle' }); }, [s.t, !!s.film, s.choices || null]); await frames(3);
      const info = await page.evaluate(([id, dist, height, rel, fov]) => { const th = window.btApp.theatre, st = th.stage, U = th.layer.units, k = U.findIndex(u => u.id === id); if (k < 0) return { err: 'no unit' }; let x = st.cx[k], z = st.cz[k], hd = st.ch[k]; const v = th.viewFor(x, z, { dist, height, yaw: hd + rel }); if (fov) v.fov = fov; th.controls.flyTo(v, 0); return { x: Math.round(x), z: Math.round(z) }; }, [s.unit, s.dist, s.height, s.rel, s.fov || 0]);
      Object.assign(rec, info); await frames(6); await wait(page, 1200); await frames(3);
      const shoot = async tag => {
        const buf = await page.screenshot({ type: 'png' }); const inset = Math.max(0, Math.round(await page.evaluate(() => (window.btApp.theatre.overlay && window.btApp.theatre.overlay.insetTop) || 0))), crop = inset > 0 ? { x: 0, y: inset, w: 1440, h: 900 - 2 * inset } : null;
        await page.evaluate(() => { const c = window.btApp.host && window.btApp.host.canvas; if (c) c.setAttribute('data-kit-scene', '1'); }); const sty = await page.addStyleTag({ content: '*{visibility:hidden !important}[data-kit-scene]{visibility:visible !important}' }); await frames(2);
        const sbuf = await page.screenshot({ type: 'png', path: path.join(OUT, `${label}-${name}-${tag}.scene.png`) }); await sty.evaluate(n => n.remove());
        await page.evaluate(() => window.btApp.resetPerf()); await frames(6); const perf = await page.evaluate(() => { const q = window.btApp.perf(); return { frames: q.frames, p50: q.p50, p95: q.p95, cpuP50: q.cpuP50, phaseFxMs: q.phases && q.phases.fx, frameCount: q.frames }; });
        rec[tag] = { ...(await state()), luma: await lumaStats(decode, sbuf, 'image/png', crop), perf };
      };
      await shoot('std');                                                  // after the harness's own wait (12 frames): what the review saw
      let n = 0; while (n < 120) { const st = await state(); if (st.built >= st.present) break; await frames(4); n += 4; }   // every present unit has its animator (software GL builds them a few a frame)
      await frames(3); rec.framesWaited = n; await shoot('full');
    } catch (e) { rec.error = String(e && e.stack || e).slice(0, 400); }
    console.log(name, JSON.stringify({ std: rec.std && { store: rec.std.store, by: rec.std.by, built: rec.std.built, present: rec.std.present, nSprites: rec.std.nSprites }, full: rec.full && { store: rec.full.store, by: rec.full.by, built: rec.full.built, nSprites: rec.full.nSprites }, err: rec.error }));
  }
} catch (e) { res.error = String(e && e.stack || e).slice(0, 600); }
res.console = { errors: (log.errors || []).slice(0, 20), pageerrors: (log.pageerrors || []).slice(0, 10), failed: (log.failed || []).slice(0, 10) };
fs.writeFileSync(path.join(OUT, label + '.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close(); console.log('done');
