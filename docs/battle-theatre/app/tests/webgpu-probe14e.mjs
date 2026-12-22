// Round 14: does the product's WebGPU path DRAW its scene on the software adapter when the canvas presentation (which loses the device there, probe14d) is taken out of the way? GPUCanvasContext.configure and
// getCurrentTexture are replaced in the page, before the theatre starts, by an ordinary off-screen texture of the canvas's size; after some frames that texture is read back (copyTextureToBuffer) and saved as a picture.
// The product's code is not changed: only what the browser gives it as "the canvas texture".
//   BT_API=webgpu tools/horde/bench.sh node docs/battle-theatre/app/tests/webgpu-probe14e.mjs <outdir>
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter, wait } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/webgpu-probe14e'); fs.mkdirSync(OUT, { recursive: true });
const minOf = (m, d, h = 0, mm = 0) => ({ 6: 0, 7: 30, 8: 61 }[m] + d - 1) * 1440 + h * 60 + mm;
const S = await startServer(+(process.env.PORT || 10921)), B = await launch(), { ctx, page } = await open(B, S.base, { scale: 1 }); const msgs = []; page.on('console', m => msgs.push(m.type() + ': ' + m.text().slice(0, 300)));
let res = {};
try {
  await page.evaluate(() => {
    const P = GPUCanvasContext.prototype; window.__ctxs = new Map(); window.__lostAt = null;
    P.configure = function (c) { window.__ctxs.set(this, { c, tex: null }); c.device.lost.then(i => { window.__lostAt = i.reason + ': ' + i.message; }); };
    P.unconfigure = function () { window.__ctxs.delete(this); };
    P.getCurrentTexture = function () { const s = window.__ctxs.get(this); if (!s) throw new Error('not configured'); const cv = this.canvas, w = cv.width, h = cv.height; if (!s.tex || s.tex.width !== w || s.tex.height !== h) { s.tex = s.c.device.createTexture({ size: [w, h], format: s.c.format, usage: GPUTextureUsage.RENDER_ATTACHMENT | GPUTextureUsage.COPY_SRC | GPUTextureUsage.TEXTURE_BINDING }); } window.__last = s; return s.tex; };
  });
  await enter(page); const frames = n => page.evaluate(n => window.btApp.frames(n), n);
  await page.evaluate(([t]) => { const th = window.btApp.theatre; th.setCinema(true); th.setTime(t, { chapter: 'battle' }); }, [minOf(7, 3, 12, 50)]); await frames(3);
  await page.evaluate(() => { const th = window.btApp.theatre, st = th.stage, k = th.layer.units.findIndex(u => u.id === 'us-2c-2d-hall-19ma'); const v = th.viewFor(st.cx[k], st.cz[k], { dist: 650, height: 220, yaw: st.ch[k] + Math.PI * .5 }); v.fov = 34; th.controls.flyTo(v, 0); });
  await frames(8); await wait(page, 1500);
  const shot = await page.evaluate(async () => {
    const s = window.__last, o = { api: window.btApp.api, lost: window.__lostAt, haveTexture: !!s }; if (!s) return o; const d = s.c.device, tex = s.tex, w = tex.width, h = tex.height, bpr = 256 * Math.ceil(w * 4 / 256);
    const buf = d.createBuffer({ size: bpr * h, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST }), enc = d.createCommandEncoder(); enc.copyTextureToBuffer({ texture: tex }, { buffer: buf, bytesPerRow: bpr }, [w, h]); d.queue.submit([enc.finish()]);
    await buf.mapAsync(GPUMapMode.READ); const u = new Uint8Array(buf.getMappedRange().slice(0)); buf.unmap(); const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const g = cv.getContext('2d'), im = g.createImageData(w, h), bgra = s.c.format.startsWith('bgra');
    let sum = 0, nz = 0; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * bpr + x * 4, j = (y * w + x) * 4, r = bgra ? u[i + 2] : u[i], b = bgra ? u[i] : u[i + 2]; im.data[j] = r; im.data[j + 1] = u[i + 1]; im.data[j + 2] = b; im.data[j + 3] = 255; sum += r + u[i + 1] + b; if (r + u[i + 1] + b > 12) nz++; }
    g.putImageData(im, 0, 0); o.format = s.c.format; o.size = [w, h]; o.meanRgb = +(sum / (w * h * 3)).toFixed(2); o.nonBlackShare = +(nz / (w * h)).toFixed(4); o.png = cv.toDataURL('image/jpeg', 0.85); o.lostAfter = window.__lostAt; return o;
  });
  if (shot.png) { fs.writeFileSync(path.join(OUT, 'webgpu-readback.jpg'), Buffer.from(shot.png.split(',')[1], 'base64')); delete shot.png; } res = shot;
  res.stats = await page.evaluate(() => { try { const s = window.btApp.stats; return { terrainChunks: s.terrainChunks, nearFoot: s.nearFoot, farFoot: s.farFoot, unitsNear: s.unitsNear }; } catch { return null; } });
} catch (e) { res = { err: String(e && e.stack || e).slice(0, 800) }; }
fs.writeFileSync(path.join(OUT, 'probe14e.json'), JSON.stringify({ res, console: msgs.slice(0, 20) }, null, 1)); console.log(JSON.stringify(res, null, 1)); console.log(msgs.slice(0, 10).join('\n'));
await ctx.close(); await B.close(); await S.close();
