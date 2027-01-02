// Smoke-bank frames (DEC-SMOKE-BANK-1): the 3 July 13:20 cannonade at 120 m and 650 m, software GL. Derived from cinema15-shots.mjs. Round 15 critique frames (cinema14-shots.mjs with the round 15 list: the dusk shot in four framings, the cover close to steep ground (cracks), the plates, the smoke, the night). A shot may be aimed at a POINT (at: [x, z, heading]) instead of a unit. Original header: Round 14 critique frames: cinema13-shots.mjs with the unit of a shot RESOLVED BY ITS DRAWN DESCENDANTS (a shot aimed at a brigade or division id that has no placement of its own is framed on the centroid of its drawn regiments, heading the mean of theirs; a shot that finds nothing drawn says so in stats.json and is not rendered, instead of framing empty ground: the dusk shot of round 13), and the Round 14 additions. Round 13 list (cinema12-shots.mjs with the Round 13 list): Pickett's division (the charge from Seminary Ridge, from the Union line at the Angle, a wide shot), the men's colours at 90, 260 and 600 m (overlay hidden and shown), the mass shots of the film view,
// night frames, and the round-11 list. Software GL, one page for all of them. A person LOOKS at every picture. Nothing is added to the product: the camera is moved and the clock is set.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema14-shots.mjs <outdir> [name,name,...]        env: SHOT_FMT=png|jpeg (default jpeg), ANALYSE=1 writes the share of violet pixels of each frame
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema12-shots'), ONLY = process.argv[3] ? process.argv[3].split(',') : null; fs.mkdirSync(OUT, { recursive: true });
const FMT = process.env.SHOT_FMT || 'jpeg', EXT = FMT === 'png' ? 'png' : 'jpg';
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const PI = Math.PI;
// rel: the camera's bearing from the unit's heading (0 = behind the men looking the way they face, pi = in front of them looking back at them); dist, height in metres from the unit's own position
export const SHOTS = [
  // the Washington Artillery's first company, Longstreet's signal guns (documented start about 13:00, Cabell p. 376, Lee; CF-GUN-WASH-3JUL one_pm), from behind the guns at 120 m and from the front at 650 m
  { name: 'cannonade-1320-120m', t: minOf(7, 3, 13, 20), unit: 'cs-1c-res-art-washington-1co', dist: 120, height: 10, rel: PI * .2, film: true },
  { name: 'cannonade-1320-650m', t: minOf(7, 3, 13, 20), unit: 'cs-1c-res-art-washington-1co', dist: 650, height: 70, rel: PI * .85, film: true, fov: 40 },
  { name: 'cannonade-1320-650m-behind', t: minOf(7, 3, 13, 20), unit: 'cs-1c-res-art-washington-1co', dist: 650, height: 70, rel: PI * .15, film: true, fov: 40 },
];
const S = await startServer(+(process.env.PORT || 10797)), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1 }); const stats = { shots: {}, errors: [] };
try {
  await enter(page); if (process.env.CHOICES) { const r = await page.evaluate(cs => { const th = window.btApp.theatre, sc = th.state.scenario; sc.choices = sc.choices || {}; for (const kv of cs.split(',')) { const [k, v] = kv.split('='); sc.choices[k] = v; } th.applyScenario(false); return JSON.stringify(sc.choices); }, process.env.CHOICES); console.log('choices', r); } const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  if (process.env.SET_PARTS) { const r = await page.evaluate(sp => { const v = window.btApp.theatre.vegetation; return sp.split(',').map(kv => { const [k, x] = kv.split(':'); return k + '=' + v.setPart(k, x === '1'); }); }, process.env.SET_PARTS); console.log('parts', r.join(' ')); await frames(3); }      // e.g. SET_PARTS=feather:0,trees:0 (the probes of round 15)
  for (const s of SHOTS) {
    if (ONLY && !ONLY.includes(s.name)) continue;
    try {
      await page.evaluate(([t, film]) => { const th = window.btApp.theatre; th.setCinema(!!film); th.setTime(t, { chapter: 'battle' }); }, [s.t, !!s.film]); await frames(3);
      const info = await page.evaluate(([id, dist, height, rel, fov, at]) => {
        const th = window.btApp.theatre, st = th.stage, U = th.layer.units, k = U.findIndex(u => u.id === id);
        if (at) { const v = th.viewFor(at[0], at[1], { dist, height, yaw: at[2] + rel }); if (fov) v.fov = fov; th.controls.flyTo(v, 0); return { present: 1, how: 'point', act: 'none', x: at[0], z: at[1], heading: at[2] };      // aimed at a point
        }
        if (k < 0) return { err: 'no unit' };
        let x = st.cx[k], z = st.cz[k], hd = st.ch[k], n = st.present[k] ? 1 : 0, how = 'own';
        if (!n) { let sx = 0, sz = 0, sc = 0, ss = 0; n = 0; for (let j = 0; j < U.length; j++) if (st.present[j] && U[j].id.startsWith(id + '-')) { sx += st.cx[j]; sz += st.cz[j]; sc += Math.cos(st.ch[j]); ss += Math.sin(st.ch[j]); n++; } if (n) { x = sx / n; z = sz / n; hd = Math.atan2(ss, sc); how = 'centroid of ' + n + ' drawn descendants'; } }
        if (!n) return { err: 'nothing of this unit is drawn at this minute', present: 0 };
        const v = th.viewFor(x, z, { dist, height, yaw: hd + rel }); if (fov) v.fov = fov; th.controls.flyTo(v, 0); return { present: n, how, act: st.act[k], x: Math.round(x), z: Math.round(z), heading: +hd.toFixed(2) };
      }, [s.unit, s.dist, s.height, s.rel, s.fov || 0, s.at || null]);
      if (info.err) { stats.shots[s.name] = info; stats.errors.push(s.name + ': ' + info.err); continue; }
      await frames(6); await wait(page, 1200); await frames(3);
      // the crowd builds its animators a few at a time, the batteries' crews last (DEC-CIN16-VISUAL-11): wait until the guns' shots have reached the effect store (software GL is slow), at most 150 polls of 4 frames
      const gunSeen = async () => page.evaluate(async () => { const fx = window.btApp.theatre.fxOn && window.btApp.theatre.fxOn.fx; if (!fx) return { g: -1, n: 0 }; const { F, STRIDE, T } = await import('/app/src/fx3d/store.mjs'); let g = 0; for (let i = 0; i < fx.store.n; i++) { const ty = fx.store.a[i * STRIDE + F.TYPE]; if (ty === T.GUN || ty === T.RING) g++; } return { g, n: fx.stats().shots }; });
      const built = await page.evaluate(() => { const c = window.btApp.theatre.host.crowd; if (!c || !c._ensureAnimators) return -1; const t0 = performance.now(); c._ensureAnimators(120000); return Math.round(performance.now() - t0); }); stats.shots[s.name + '-animators-built-ms'] = built;   // all animators at once (the product builds 6 ms a frame: 2.9 s a frame here would take an hour)
      let prev = -1, stable = 0, polls = 0; for (; polls < 40; polls++) { await frames(4); const r = await gunSeen(); if (r.g > 0 && r.n === prev) { if (++stable >= 3) break; } else stable = 0; prev = r.n; }
      stats.shots[s.name + '-polls'] = polls; await frames(2);
      const f = path.join(OUT, s.name + '.' + EXT); await page.screenshot({ path: f, type: FMT, ...(FMT === 'jpeg' ? { quality: 88 } : {}) }); const fxp = await page.evaluate(async () => { const th = window.btApp.theatre, me = th.fxOn, fx = me && me.fx; if (!fx) return { fx: null };
        const { F, STRIDE, T } = await import('/app/src/fx3d/store.mjs'); const names = Object.fromEntries(Object.entries(T).map(([k, v]) => [v, k])), hist = {}, st = fx.store; let mass = 0;
        for (let i = 0; i < st.n; i++) { const ty = st.a[i * STRIDE + F.TYPE], k = names[ty] || ty; hist[k] = (hist[k] || 0) + 1; }
        const cam = th.cam, p = cam && cam.position ? cam.position : null; const fr = fx.stats();
        let vis = null, od = null; try { if (cam && cam.fwd) { const a = [cam.x, cam.y, cam.z], h = Math.hypot(cam.fwd[0], cam.fwd[2]) || 1; vis = fx.visibility(a, [cam.fwd[0] / h, 0, cam.fwd[2] / h], 1500); } } catch (e) { vis = 'err ' + e.message; }
        return { hist, shots: fr.shots, live: fr.live, evicted: fr.evicted, aggEvents: fr.aggEvents, aggMass: fr.aggMass, bankEvents: fr.bankEvents, bankMass: fr.bankMass, visHorizM: vis, cam: cam ? { pos: [cam.x, cam.y, cam.z], fwd: cam.fwd } : null, info: th.fxInfo ? { n: th.fxInfo.effects.nEvents, sprites: th.fxInfo.effects.nSprites, live: th.fxInfo.effects.liveEvents, windText: th.fxInfo.wind && th.fxInfo.wind.text } : null }; }); const extra = await page.evaluate(() => { const th = window.btApp.theatre, v = th.vegetation, g = v && (typeof v.status === 'function' ? v.status() : v.status), c = th.host && th.host.crowd, cs = c && (c.be || c.gl) && (c.be || c.gl).stats; return { veg: g ? { treesDrawn: g.treesDrawn, treesNear: g.treesNear, treesFar: g.treesFar, treeTris: g.treeTris, chunksNear: g.chunksNear, chunksFar: g.chunksFar } : null, crowd: cs ? { farCloth: cs.farCloth, farInstances: cs.farInstances } : null, frameMs: th.perf ? th.perf.frameMs : null }; });
      stats.shots[s.name] = { ...info, ...extra, fx: fxp };
      if (s.noOverlay) { await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = 'hidden'; }); await frames(2); await page.screenshot({ path: path.join(OUT, s.name + '-nooverlay.' + EXT), type: FMT, ...(FMT === 'jpeg' ? { quality: 88 } : {}) }); await page.evaluate(() => { document.querySelector('#bt-overlay').style.visibility = ''; }); }
    } catch (e) { stats.errors.push(s.name + ': ' + String(e && e.message || e).slice(0, 300)); console.error(s.name, e); }
  }
} catch (e) { stats.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
stats.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(stats, null, 1)); await ctx.close(); await B.close(); await S.close();
