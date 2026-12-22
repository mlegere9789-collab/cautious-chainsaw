// Round 14: is the product's WebGPU frame DRAWN on the software adapter and lost afterwards (presentation, compositing, the screenshot), or not drawn at all?
// The scene is read back from the renderer's own HDR target (copyTextureToBuffer of R.hdr), the validation / out-of-memory / internal error scopes are popped around real frames, and the page's WebGPU canvas
// is copied into a 2D canvas inside the frame callback. Reports only; nothing in the product is changed.
//   BT_API=webgpu tools/horde/bench.sh node docs/battle-theatre/app/tests/webgpu-probe14.mjs [outdir]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open, enter } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/webgpu-probe14'); fs.mkdirSync(OUT, { recursive: true });
const S = await startServer(+(process.env.PORT || 10841)), B = await launch(), { ctx, page } = await open(B, S.base, { scale: 1 }); const msgs = [];
page.on('console', m => msgs.push(m.type() + ': ' + m.text().slice(0, 400))); page.on('pageerror', e => msgs.push('pageerror: ' + String(e.message || e).slice(0, 400)));
let res = null;
try {
  await enter(page); await page.evaluate(n => window.btApp.frames(n), 6);
  res = await page.evaluate(async () => {
    const a = window.btApp, host = a.host, R = host && host.R, o = { api: a.api };
    if (!R || !R.dev) return { ...o, err: 'no renderer device' };
    const dev = R.dev; dev.lost.then(i => { window.__lost = i.reason + ': ' + i.message; });
    const f16 = h => { const s = (h & 0x8000) ? -1 : 1, e = (h >> 10) & 0x1f, m = h & 0x3ff; return e === 0 ? s * Math.pow(2, -14) * (m / 1024) : e === 31 ? (m ? NaN : s * Infinity) : s * Math.pow(2, e - 15) * (1 + m / 1024); };
    dev.pushErrorScope('validation'); dev.pushErrorScope('out-of-memory'); dev.pushErrorScope('internal');
    await a.frames(3);
    const pops = []; for (let i = 0; i < 3; i++) { const e = await dev.popErrorScope(); pops.push(e ? (e.constructor.name + ': ' + String(e.message).slice(0, 300)) : null); } o.errorScopes = { internal: pops[0], outOfMemory: pops[1], validation: pops[2] };
    const hdr = R.hdr; o.hdr = hdr ? { w: hdr.width, h: hdr.height, format: hdr.format } : null;
    if (hdr && hdr.format === 'rgba16float') {
      const patches = [[0.5, 0.2], [0.5, 0.5], [0.5, 0.8], [0.2, 0.5], [0.8, 0.5]], PW = 32, PH = 8, bpr = 256 * Math.ceil(PW * 8 / 256), out = [];
      for (const [fx, fy] of patches) {
        const x = Math.max(0, Math.floor(hdr.width * fx) - PW / 2), y = Math.max(0, Math.floor(hdr.height * fy) - PH / 2), buf = dev.createBuffer({ size: bpr * PH, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST });
        const enc = dev.createCommandEncoder(); enc.copyTextureToBuffer({ texture: hdr, origin: [x, y, 0] }, { buffer: buf, bytesPerRow: bpr, rowsPerImage: PH }, [PW, PH, 1]); dev.queue.submit([enc.finish()]);
        await buf.mapAsync(GPUMapMode.READ); const u = new Uint16Array(buf.getMappedRange().slice(0)); buf.unmap(); buf.destroy();
        let s = [0, 0, 0], n = 0; for (let r = 0; r < PH; r++) for (let c = 0; c < PW; c++) { const k = r * (bpr / 2) + c * 4; for (let q = 0; q < 3; q++) s[q] += f16(u[k + q]); n++; }
        out.push({ at: [fx, fy], mean: s.map(v => +(v / n).toFixed(4)) });
      }
      o.hdrPatches = out;
    }
    const cv = host.canvas; try { const c2 = document.createElement('canvas'); c2.width = 64; c2.height = 36; const g = c2.getContext('2d'); g.drawImage(cv, 0, 0, 64, 36); const d = g.getImageData(0, 0, 64, 36).data; let s = 0, nz = 0; for (let i = 0; i < d.length; i += 4) { s += d[i] + d[i + 1] + d[i + 2]; if (d[i] + d[i + 1] + d[i + 2] > 0) nz++; } o.canvasCopy = { meanRgb: +(s / (64 * 36 * 3)).toFixed(2), nonBlack: nz, of: 64 * 36 }; } catch (e) { o.canvasCopy = { err: String(e.message || e).slice(0, 200) }; }
    o.lost = window.__lost || null; return o;
  });
  await page.screenshot({ path: path.join(OUT, 'webgpu-frame.jpg'), type: 'jpeg', quality: 85 });
} catch (e) { res = { err: String(e && e.stack || e).slice(0, 800) }; }
fs.writeFileSync(path.join(OUT, 'probe14.json'), JSON.stringify({ result: res, console: msgs.slice(0, 40) }, null, 1)); console.log(JSON.stringify(res, null, 1)); console.log(msgs.slice(0, 25).join('\n'));
await ctx.close(); await B.close(); await S.close();
