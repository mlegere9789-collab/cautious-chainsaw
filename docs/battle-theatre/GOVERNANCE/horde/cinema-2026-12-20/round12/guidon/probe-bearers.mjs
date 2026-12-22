import { startServer, launch, open, enter } from '../../../../../../app/tests/lib.mjs';
const S = await startServer(10823), B = await launch(), { ctx, page } = await open(B, S.base, { scale: 1 });
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(t => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); }, ((30 + 3 - 1) * 1440) + 14 * 60); await frames(3);
  const r = await page.evaluate(() => { const th = window.btApp.theatre, st = th.stage, c = th.host.crowd, o = { arms: {}, sample: null };
    th.layer.units.forEach((u, k) => { if (st.present[k] !== 1) return; const w = st.w.units[k]; let n = 0, m = 0; for (let j = 0; j < w.count; j++) { if ((c.S.inst[(w.first + j) * 4 + 3] & 1) === 1) n++; const v = c.S.inst[(w.first + j) * 4] & 65535; if (((c.S.varInfo[v * 4 + 3] >> 8) & 255) > 0) m++; } const a = o.arms[u.arm + '/' + u.side] = o.arms[u.arm + '/' + u.side] || { units: 0, flag1: 0, varinfo: 0 }; a.units++; a.flag1 += n; a.varinfo += m; });
    return o; });
  console.log(JSON.stringify(r));
} finally { await ctx.close(); await B.close(); await S.close(); }
