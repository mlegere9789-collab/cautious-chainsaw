// Round 13: what the product's WebGPU backend does on the software adapter: every console message, the api the page chose, the canvas state after a few frames. Reports only.
//   BT_API=webgpu node docs/battle-theatre/app/tests/webgpu-probe13.mjs
import { startServer, launch, open, enter } from './lib.mjs';
const S = await startServer(+(process.env.PORT || 10831)), B = await launch(), { ctx, page } = await open(B, S.base, { scale: 1 }); const msgs = [];
page.on('console', m => msgs.push(m.type() + ': ' + m.text().slice(0, 300))); page.on('pageerror', e => msgs.push('pageerror: ' + String(e.message || e).slice(0, 300)));
await page.addInitScript(() => { const d = window.GPUDevice && GPUDevice.prototype.destroy; if (d) GPUDevice.prototype.destroy = function () { console.log('GPUDEVICE.destroy ' + new Error().stack.split('\n').slice(1, 6).join(' | ')); return d.call(this); }; const rq = window.GPUAdapter && GPUAdapter.prototype.requestDevice; if (rq) GPUAdapter.prototype.requestDevice = function (...a) { console.log('requestDevice ' + JSON.stringify(a[0] || {}).slice(0, 200)); return rq.apply(this, a); }; });
try { await enter(page); await page.evaluate(n => window.btApp.frames(n), 8);
  const info = await page.evaluate(() => { const a = window.btApp, th = a.theatre; const cv = [...document.querySelectorAll('canvas')].map(c => ({ id: c.id, w: c.width, h: c.height, ctx: (() => { try { return c.getContext('webgpu') ? 'webgpu' : c.getContext('webgl2') ? 'webgl2' : '?'; } catch { return 'err'; } })() })); return { api: a.api || a.renderer || (a.host && a.host.api) || null, keys: Object.keys(a).slice(0, 30), canvases: cv }; });
  console.log(JSON.stringify(info)); } finally { console.log(msgs.slice(0, 40).join('\n')); await ctx.close(); await B.close(); await S.close(); }
