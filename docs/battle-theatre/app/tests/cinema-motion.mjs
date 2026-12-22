// Round 7, item 4: the motion sheet that round 6 could not film: a REAL regiment of the layer on open ground that marches, halts and (under a TEST OVERRIDE) fires, in the film view. The real layer has no infantry fire event
// (the activities of its 413 larger units are march, double_quick, stand, halt, rest, build_works, camp, serve_guns: no 'fire'), so the firing phase is a controlled addition of this harness only: after the real halt, the
// unit's own activity list is given a 'fire' segment of 150 s through stage.unitSegments in THIS PAGE (the product's data and code are not touched; the sheet says so). The unit is found by scanning the activity timelines
// of every placed unit: a march, then a halt or stand of 8 minutes or more, 100 men or more, with the ground under it not a wood or an orchard (the vegetation layer's own pick). Nothing else is staged:
// the clock is moved, the animation is the layer's own (a pure function of the clock). Frames are taken at fixed offsets of the march, the halt and the fire, a fraction of a second apart, so that animation variety
// (phase offsets, stride, idle, recoil) and formation can be judged; the numbers say what was sampled. A person LOOKS at the pictures. Software GL: the real-GPU confirmation stays owed.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema-motion.mjs <outdir> [scan|sheet] [unitId]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema-motion'), MODE = process.argv[3] || 'sheet', PICK = process.argv[4] || null; fs.mkdirSync(OUT, { recursive: true });
const S = await startServer(10795), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1, w: 1280, h: 720 }); const res = { errors: [] };
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(() => { const S = window.btApp.theatre.state.settings; S.lensDof = false; S.lensBlur = false; });       // the sheet judges the men's motion: no depth of field, no motion blur (the camera is moved between frames)
  const scan = await page.evaluate(async () => {
    const th = window.btApp.theatre, st = th.stage, L = th.layer.units, out = [], acts = {}; let withSegs = 0;
    for (let k = 0; k < L.length; k++) {
      const w = st.w && st.w.units && st.w.units[k]; if (!w || w.count < 100 || L[k].drawn === false) continue; let segs; try { segs = st.unitSegments(k); } catch { continue; } if (!segs || !segs.length) continue; withSegs++;
      for (const g of segs) acts[g.activity] = (acts[g.activity] || 0) + 1;
      // a march (any moving activity) followed by a halt or stand of at least 8 minutes (the fire is added by the harness there)
      for (let i = 0; i + 1 < segs.length; i++) {
        const a = segs[i], b = segs[i + 1]; if (!(a.speed > 0.15 && /march|double_quick/.test(a.activity))) continue; if (!/stand|halt/.test(b.activity)) continue; const next = segs[i + 2] ? segs[i + 2].t0 : b.t0 + 1200; if (next - b.t0 < 480) continue;
        out.push({ k, id: L[k].id, men: w.count, tMarch: a.t0, speed: a.speed, tHalt: b.t0, haltAct: b.activity, haltEnd: next, tFire: b.t0 + 30, tFireEnd: b.t0 + 30 + 150, seq: segs.slice(i, i + 3).map(g => g.activity + '@' + Math.round(g.t0 - a.t0)), tier: L[k].tier }); break;
      }
    }
    return { withSegs, acts, cands: out.sort((x, y) => y.men - x.men).slice(0, 40) };
  });
  const cands = scan.cands; res.activities = scan.acts; res.unitsWithSegments = scan.withSegs; console.log('units with timelines', scan.withSegs, JSON.stringify(scan.acts));
  res.candidates = cands; console.log('candidates', cands.length, JSON.stringify(cands.slice(0, 12)));
  fs.writeFileSync(path.join(OUT, 'candidates.json'), JSON.stringify(res, null, 1));
  if (MODE === 'sheet' && cands.length) {
    // the unit's ground: skip a unit whose position at the fire is in a wood or an orchard
    let pick = null;
    let tried = 0;
    for (const c of PICK ? cands.filter(x => x.id === PICK) : cands) {
      if (++tried > 24) break; const mid0 = c.tMarch + Math.max(30, (c.tHalt - c.tMarch) * 0.5), where = {};
      for (const [tag, ts] of [['march', mid0], ['halt', c.tFire + 12]]) {
        await page.evaluate(t => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); }, ts / 60); await frames(2);
        where[tag] = await page.evaluate(k => { const th = window.btApp.theatre, st = th.stage, p = th.vegetation && th.vegetation.pick(st.cx[k], st.cz[k]); return { x: Math.round(st.cx[k]), z: Math.round(st.cz[k]), present: !!st.present[k], inside: th.geo.inside(st.cx[k], st.cz[k], 300), veg: p ? { id: p.id || (p.unit && p.unit.id), cls: p.cls || (p.unit && p.unit.cls) } : null }; }, c.k);
      }
      c.ground = where; console.log('check', c.id, c.men, JSON.stringify(where));
      if (where.march.present && where.halt.present && where.march.inside && where.halt.inside && !['march', 'halt'].some(t => where[t].veg && /wood|orchard|scatter|boulder/.test(String(where[t].veg.cls)))) { pick = c; break; }
    }
    if (!pick) throw new Error('no regiment of 100 men or more marches, halts and fires on open ground in the layer');
    res.pick = pick; console.log('pick', JSON.stringify(pick));
    // the controlled addition: a 'fire' segment from tFire to tFireEnd on the picked unit's own list, in this page only (the layer and the product are not changed)
    await page.evaluate(p => { const th = window.btApp.theatre, st = th.stage, orig = st.unitSegments.bind(st); st.unitSegments = k => { const base = orig(k); if (k !== p.k) return base; const out = []; for (const g of base) { if (g.t0 >= p.tFire) continue; out.push(g); } out.push({ t0: p.tFire, activity: 'fire', speed: 0, night: false }); out.push({ t0: p.tFireEnd, activity: 'stand', speed: 0, night: false }); return out; }; st.segsVersion = (st.segsVersion || 0) + 1; }, pick);
    // every time below is in seconds on the layer's clock (segment times); the page's clock takes minutes
    const mid = pick.tMarch + Math.max(30, (pick.tHalt - pick.tMarch) * 0.5);
    const plan = [['march-a', mid, 0], ['march-b', mid, 0.4], ['march-c', mid, 0.8], ['halt-a', pick.tHalt, 6], ['halt-b', pick.tHalt, 14], ['halt-c', pick.tHalt, 22],
      ['fire-a', pick.tFire, 5], ['fire-b', pick.tFire, 8], ['fire-c', pick.tFire, 11], ['fire-d', pick.tFire, 14.5], ['fire-e', pick.tFire, 18], ['fire-f', pick.tFire, 60]];
    res.frames = {};
    for (const [name, t0, off] of plan) {
      const t = (t0 + off) / 60; if (t0 + off > pick.tFireEnd) { res.frames[name] = { skipped: 'after the fire segment' }; continue; }
      await page.evaluate(t => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); }, t); await frames(3);
      // the camera: 30 m from the middle of the unit, broadside to its long axis (found from where its men stand: the first and the last of them and a sample between), 3.5 m up, on the side where no crown stands over the eye
      res.cam = await page.evaluate(async k => { const th = window.btApp.theatre, st = th.stage, D = await import('./src/director.mjs'), can = new D.Director(th).canopyFn(), w = st.w.units[k], q = [0, 0, 0], P = [];
        for (let i = 0; i < 24; i++) { st.individualPlace(w.first + Math.min(w.count - 1, Math.floor(i * (w.count - 1) / 23)), q); P.push([q[0], q[1]]); }
        let mx = 0, mz = 0; for (const p of P) { mx += p[0] / P.length; mz += p[1] / P.length; } let sxx = 0, szz = 0, sxz = 0; for (const p of P) { sxx += (p[0] - mx) ** 2; szz += (p[1] - mz) ** 2; sxz += (p[0] - mx) * (p[1] - mz); }
        const ang = 0.5 * Math.atan2(2 * sxz, sxx - szz), ax = Math.cos(ang), az = Math.sin(ang), span = Math.hypot(P[0][0] - P[23][0], P[0][1] - P[23][1]); let first = null;
        for (const sg of [1, -1]) for (const d of [30, 42, 58]) { const px = -az * sg, pz = ax * sg, v = { x: mx + px * d, z: mz + pz * d }, yaw = Math.atan2(-px, -pz), view = th.viewFor(mx, mz, { dist: d, height: 3.5, yaw }); first = first || view; const top = can ? can(view.x, view.z) : -Infinity; if (top > -Infinity || !th.geo.inside(view.x, view.z, 100)) continue; th.controls.flyTo(view, 0); return { side: sg, dist: d, lifted: false, span: Math.round(span), axis: +ang.toFixed(2), mid: [Math.round(mx), Math.round(mz)] }; }
        const v = first; const top = can ? can(v.x, v.z) : -Infinity; if (top > -Infinity) v.y = Math.max(v.y, top + 5); th.controls.flyTo(v, 0); return { side: 1, dist: 30, lifted: true, span: Math.round(span), axis: +ang.toFixed(2), mid: [Math.round(mx), Math.round(mz)] }; }, pick.k); await frames(3); await wait(page, 500); await frames(1);
      await page.screenshot({ path: path.join(OUT, name + '.png') });
      res.frames[name] = await page.evaluate(k => { const th = window.btApp.theatre, st = th.stage; return { t: th.state.t, x: Math.round(st.cx[k]), z: Math.round(st.cz[k]), heading: +st.ch[k].toFixed(2), men: st.w.units[k].count, individuals: th.overlay.individualsDrawn }; }, pick.k);
      console.log('frame', name, JSON.stringify(res.frames[name]));
    }
  }
} catch (e) { res.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
res.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'motion.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
