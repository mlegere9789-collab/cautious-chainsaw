// Round 10 (DEC-CIN10-5): the layout of the fire cue's words with 130 regiments firing in view. The product's own data has at most 6 regiments with the activity "fire" at any minute sampled (2 to 3 July, 14 minutes: 0 to 6), so a real frame with
// 100 or more cannot be made; this run adds 130 SYNTHETIC cues (a seeded scatter over the picture, distances 100 to 2,500 m, the three tiers) to the real frame's own and lets the real overlay plan and draw the words. The picture is a stress test of the
// layout (what is written and where), not of any regiment, and is marked so in the output name. A person LOOKS at it.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema10-cue-stress.mjs <outdir> [n=130]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/cinema10-cue-stress'), N = +process.argv[3] || 130; fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const S = await startServer(10797), B = await launch(), { ctx, page, log } = await open(B, S.base, { scale: 1 }); const res = { errors: [], n: N };
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(([t, id]) => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); const st = th.stage, k = th.layer.units.findIndex(u => u.id === id); th.controls.flyTo(th.viewFor(st.cx[k], st.cz[k], { dist: 260, height: 80, yaw: st.ch[k] + Math.PI * .8 }), 0); }, [minOf(7, 2, 16, 50), 'us-3c-1d-trobriand-5mi']); await frames(6); await wait(page, 1200);
  res.before = await page.evaluate(() => { const o = window.btApp.theatre.overlay; return { plan: o.cuePlan, skipped: o.labelsSkipped }; });
  await page.evaluate(n => { const o = window.btApp.theatre.overlay, orig = o.flushCues.bind(o); let seed = 20261221; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296, tiers = ['documented', 'inferred', 'plausible-procedural'];
    o.flushCues = function (c, tMin) { const q = o.cueQueue.slice(); for (let i = 0; i < n; i++) o.cueQueue.push({ i: 100000 + i, x: 60 + rnd() * (o.w - 120), y: o.insetTop + 120 + rnd() * (o.h - 2 * o.insetTop - 260), dist: 100 + rnd() * 2400, tier: tiers[Math.floor(rnd() * 3)], f: { text: '17 rounds in 10 s, 66 g of powder', arrivesInS: 0.4 } }); orig(c, tMin); o.cueQueue = q; }; }, N);
  await frames(4); await wait(page, 800); await frames(2);
  res.after = await page.evaluate(() => { const o = window.btApp.theatre.overlay; return { plan: o.cuePlan, skipped: o.labelsSkipped, placed: o.labelsPlaced, clusters: o.cueClusters }; });
  await page.screenshot({ path: path.join(OUT, `cue-stress-${N}-SYNTHETIC.png`) }); console.log(JSON.stringify(res));
} catch (e) { res.errors.push(String(e && e.stack || e).slice(0, 800)); console.error(e); }
res.console = (log.errors || []).slice(0, 20); fs.writeFileSync(path.join(OUT, 'stress.json'), JSON.stringify(res, null, 1)); await ctx.close(); await B.close(); await S.close();
