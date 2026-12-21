// Every-minute night scan (DD-G10 style, open camera above the crowns): the frames of gate Q10 (sky.spec.mjs: placeholder units in view, 1280 x 720, history stub) at EVERY minute of a range, with the same luminance statistics,
// written one JSON line per minute so a run can stop and resume (existing minutes in the output file are skipped). Reports only; asserts nothing; no threshold is touched (the gate's mean 24, p5 6, <2 percent under 8, Michelson 0.2, night < 0.75 day).
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/night-scan.mjs <out.jsonl> <from> <to> [step=1] [frames=3]       <from>/<to>: d:h:m of July 1863 (e.g. 3:21:0), or absolute minutes
//   env: SCALE=<0.25..1> (round 12: the device scale factor of the page, 0.5 draws the frames at a quarter of the pixels: the fast scan, calibrated against full-resolution minutes; default 1), PART=<part:off,...> (a vegetation part off for this run: ground, trees, feather, apron), FLOOR=<0.15..0.6> (the night floor dial for this run), LIST=d:h:m,d:h:m,... (scan exactly these minutes; <from>/<to> are then ignored but still required), ADAPT=off (earlier exposure), REVEAL=off (the canopy reveal off), SHOTS=<dir> (also save every Nth frame as jpg: SHOT_EVERY, default 10), PORT, FIXED_FRAMES
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib';
import { startServer, launch, open, enter } from './lib.mjs';
const [OUT, A, B_, STEP = '1', NF = '3'] = process.argv.slice(2); if (!OUT || !A || !B_) { console.error('usage: night-scan.mjs <out.jsonl> <from> <to> [step] [frames]'); process.exit(2); }
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm, region = { x: 440, y: 70, width: 820, height: 560 };
const parse = s => /:/.test(s) ? (([d, h, m]) => minOf(7, d, h, m || 0))(s.split(':').map(Number)) : Number(s), from = parse(A), to = parse(B_), step = +STEP, NFR = +NF;
const done = new Set(); if (fs.existsSync(OUT)) for (const l of fs.readFileSync(OUT, 'utf8').split('\n')) if (l.trim()) try { done.add(JSON.parse(l).t); } catch { /* partial last line */ }
fs.mkdirSync(path.dirname(path.resolve(OUT)), { recursive: true }); const SH = process.env.SHOTS ? path.resolve(process.env.SHOTS) : null, EVERY = +(process.env.SHOT_EVERY || 10); if (SH) fs.mkdirSync(SH, { recursive: true });

// PNG (8-bit, non-interlaced) to luma statistics, in node: the same numbers as sky.spec.mjs's lumaStats (Rec. 709 weights on the 8-bit channels, rounded; p5, p50, p95 of the histogram; share under 8; Michelson (p95 - p5) / (p95 + p5)).
function pngStats(buf) {
  let o = 8, W = 0, H = 0, ct = 0; const idat = []; while (o < buf.length) { const len = buf.readUInt32BE(o), type = buf.toString('latin1', o + 4, o + 8); if (type === 'IHDR') { W = buf.readUInt32BE(o + 8); H = buf.readUInt32BE(o + 12); ct = buf[o + 17]; if (buf[o + 16] !== 8 || buf[o + 20] !== 0) throw new Error('png: need 8-bit, non-interlaced'); } else if (type === 'IDAT') idat.push(buf.subarray(o + 8, o + 8 + len)); o += 12 + len; }
  const bpp = ct === 6 ? 4 : ct === 2 ? 3 : 0; if (!bpp) throw new Error('png colour type ' + ct); const raw = zlib.inflateSync(Buffer.concat(idat)), stride = W * bpp, px = Buffer.alloc(stride * H); let prev = Buffer.alloc(stride);
  for (let y = 0; y < H; y++) { const f = raw[y * (stride + 1)], line = raw.subarray(y * (stride + 1) + 1, (y + 1) * (stride + 1)), cur = px.subarray(y * stride, (y + 1) * stride);
    for (let i = 0; i < stride; i++) { const a = i >= bpp ? cur[i - bpp] : 0, b = prev[i], c = i >= bpp ? prev[i - bpp] : 0; let v = line[i]; if (f === 1) v += a; else if (f === 2) v += b; else if (f === 3) v += (a + b) >> 1; else if (f === 4) { const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; } cur[i] = v & 255; } prev = cur; }
  const h = new Uint32Array(256), n = W * H; let sum = 0, dark = 0; for (let i = 0; i < px.length; i += bpp) { const y = Math.round(.2126 * px[i] + .7152 * px[i + 1] + .0722 * px[i + 2]); h[y]++; sum += y; if (y < 8) dark++; }
  const pc = p => { let a = 0; for (let k = 0; k < 256; k++) { a += h[k]; if (a >= p * n) return k; } return 255; }, p5 = pc(.05), p95 = pc(.95);
  return { mean: +(sum / n).toFixed(2), p5, p50: pc(.5), p95, dark: +(dark / n).toFixed(4), michelson: +((p95 - p5) / (p95 + p5 + 1e-6)).toFixed(3) };
}
const S = await startServer(+(process.env.PORT || 10799)), Br = await launch(), { ctx, page } = await open(Br, S.base, { history: 'stub', w: 1280, h: 720, scale: +(process.env.SCALE || 1) });
try {
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(() => window.btApp.setTime(46890)); await frames(3);
  await page.evaluate(async () => { const a = window.btApp, th = a.theatre, st = a.stage, m = await import('./src/director.mjs'), tr = th.vegetation.trees(), can = m.canopyIndex(tr, th.T.h.bind(th.T)), i = st.w.units.findIndex((u, k) => st.present[k] && u.kind === 'line' && u.team === 0 && k > 8), v = th.viewFor(st.cx[i], st.cz[i], { dist: 55, height: 7 }), top = can(v.x, v.z); if (top > -Infinity) { v.y = Math.max(v.y, top + 4); v.pitch = Math.atan2(th.T.h(st.cx[i], st.cz[i]) + 3 - v.y, Math.hypot(st.cx[i] - v.x, st.cz[i] - v.z)); } th.controls.flyTo(v, 0); }); await frames(3);
  if (process.env.REVEAL === 'off') await page.evaluate(() => { window.btApp.theatre.vegetation.setReveal(false); });      // round 9: the canopy reveal is on in every view; this measures a night without it
  if (process.env.PART) await page.evaluate(spec => { for (const kv of spec.split(',')) { const [k, v] = kv.split(':'); window.btApp.theatre.vegetation.setPart(k, v !== 'off'); } }, process.env.PART);      // round 11: a vegetation part switched off for a measurement (e.g. PART=apron:off,trees:off)
  if (process.env.FLOOR) await page.evaluate(f => { window.btApp.theatre.state.settings.nightFloor = f; }, +process.env.FLOOR);      // round 10: measure another default of the night floor dial
  if (process.env.ADAPT === 'off') await page.evaluate(() => { window.btApp.theatre.state.settings.nightAdapt = false; });
  const hold = async on => page.evaluate(async on => { if (on) { window.__hold = true; for (let k = 0; k < 2; k++) await new Promise(r => window.__raf(() => r())); } else { window.__hold = false; const L = window.__held.splice(0); for (const cb of L) window.__raf(cb); } }, on);
  await page.evaluate(() => { const o = window.requestAnimationFrame.bind(window); window.__raf = o; window.__held = []; window.__hold = false; window.requestAnimationFrame = cb => { if (window.__hold) { window.__held.push(cb); return 0; } return o(cb); }; });
  await hold(true);      // held between minutes: the frame loop runs only for the minute being measured (no frames of the earlier minute are drawn while the numbers are written)
  const fd = fs.openSync(OUT, 'a'); let k = 0, n = 0; const t0 = Date.now();
  const TS = process.env.LIST ? process.env.LIST.split(',').map(parse) : Array.from({ length: Math.max(0, Math.floor((to - from) / step) + 1) }, (_, i) => from + i * step);
  for (const t of TS) {
    if (done.has(t)) continue;
    const c0 = Date.now(); await page.evaluate(t => window.btApp.setTime(t), t); const c1 = Date.now(); await hold(false); await frames(NFR); await page.evaluate(() => window.btApp.theatre.host.done()); const c2 = Date.now();      // the GPU has finished the frame before the page is held and photographed (a software GL frame is still in flight when frames() resolves)
    await hold(true); const buf = await page.screenshot({ clip: region }), c3 = Date.now(), st = pngStats(buf), c4 = Date.now();
    const env = await page.evaluate(() => { const th = window.btApp.theatre, s = th.sample, l = th.light; return { sunAlt: +s.sunAlt.toFixed(2), moonAlt: +s.moonAlt.toFixed(2), moonUp: s.moonUp, ex: +l.exposure.toFixed(4), adapt: +(l.adapt ?? 1).toFixed(4), keyMoon: l.keyMoon == null ? null : +l.keyMoon.toFixed(4), sh: l.tint.shadow ?? 0, cloud: th.wx && th.wx.cloud != null ? +th.wx.cloud.toFixed(3) : null, tt: +window.btApp.theatre.state.t.toFixed(3) }; });
    fs.writeSync(fd, JSON.stringify({ t, ...st, ...env, ms: [c1 - c0, c2 - c1, c3 - c2, c4 - c3] }) + '\n'); n++;
    if (SH && (k++ % EVERY === 0)) fs.writeFileSync(path.join(SH, `m${t}.png`), buf);
    if (n % 25 === 0) console.log(`# ${n} minutes, ${((Date.now() - t0) / n / 1000).toFixed(2)} s each, at ${t}`);
  }
  fs.closeSync(fd);
} catch (e) { console.error(e); process.exitCode = 1; }
await ctx.close(); await Br.close(); await S.close();
