// Round 14: is it the canvas presentation? A page with NO product code asks for a device, draws a clear pass into (a) an off-screen texture (read back) and (b) the canvas texture of a configured WebGPUCanvasContext, then waits.
// If (b) loses the device with "A valid external Instance reference no longer exists" while (a) does not, the loss is in the software adapter's canvas presentation, not in the product.
//   BT_API=webgpu tools/horde/bench.sh node docs/battle-theatre/app/tests/webgpu-probe14d.mjs <outdir>
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/webgpu-probe14d'); fs.mkdirSync(OUT, { recursive: true });
const S = await startServer(+(process.env.PORT || 10901)), out = {}, msgs = [];
for (const mode of ['offscreen', 'canvas', 'canvas-rgba16']) {
  const B = await launch(), { ctx, page } = await open(B, S.base, { scale: 1 }); page.on('console', m => msgs.push(mode + ' ' + m.type() + ': ' + m.text().slice(0, 200)));
  try {
    out[mode] = await page.evaluate(async (mode) => {
      const t0 = performance.now(), r = { mode }, ev = m => (r.events ||= []).push(Math.round(performance.now() - t0) + ' ms ' + m);
      const a = await navigator.gpu.requestAdapter(), d = await a.requestDevice(); d.lost.then(i => ev('LOST ' + i.reason + ' / ' + i.message));
      const draw = (view, fmt) => { const mod = d.createShaderModule({ code: '@vertex fn vs(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f { var p = array<vec2f,3>(vec2f(-1,-1), vec2f(3,-1), vec2f(-1,3)); return vec4f(p[i], 0, 1); } @fragment fn fs() -> @location(0) vec4f { return vec4f(0.2, 0.6, 0.3, 1.0); }' });
        const pipe = d.createRenderPipeline({ layout: 'auto', vertex: { module: mod, entryPoint: 'vs' }, fragment: { module: mod, entryPoint: 'fs', targets: [{ format: fmt }] } });
        const enc = d.createCommandEncoder(), p = enc.beginRenderPass({ colorAttachments: [{ view, loadOp: 'clear', clearValue: { r: 0, g: 0, b: 0, a: 1 }, storeOp: 'store' }] }); p.setPipeline(pipe); p.draw(3); p.end(); return enc; };
      if (mode === 'offscreen') { const tex = d.createTexture({ size: [64, 64], format: 'rgba8unorm', usage: GPUTextureUsage.RENDER_ATTACHMENT | GPUTextureUsage.COPY_SRC }), rb = d.createBuffer({ size: 256 * 64, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST });
        const enc = draw(tex.createView(), 'rgba8unorm'); enc.copyTextureToBuffer({ texture: tex }, { buffer: rb, bytesPerRow: 256 }, [64, 64]); d.queue.submit([enc.finish()]); await rb.mapAsync(GPUMapMode.READ); const u = new Uint8Array(rb.getMappedRange().slice(0)); r.pixel = [u[0], u[1], u[2], u[3]]; ev('offscreen drawn'); }
      else { const cv = document.createElement('canvas'); cv.width = 640; cv.height = 360; cv.style.cssText = 'position:fixed;left:0;top:0;width:320px;height:180px;z-index:99999'; document.body.appendChild(cv); const c = cv.getContext('webgpu'), fmt = mode === 'canvas' ? navigator.gpu.getPreferredCanvasFormat() : 'rgba16float'; r.format = fmt; c.configure({ device: d, format: fmt, alphaMode: 'opaque' }); ev('configured');
        for (let i = 0; i < 3; i++) { d.queue.submit([draw(c.getCurrentTexture().createView(), fmt).finish()]); ev('submitted frame ' + i); await new Promise(res => requestAnimationFrame(res)); } }
      await new Promise(res => setTimeout(res, 3000)); ev('end'); return r;
    }, mode);
  } catch (e) { out[mode] = { err: String(e && e.message || e).slice(0, 300) }; }
  await ctx.close(); await B.close();
}
fs.writeFileSync(path.join(OUT, 'probe14d.json'), JSON.stringify({ out, console: msgs.slice(0, 30) }, null, 1)); console.log(JSON.stringify(out, null, 1)); console.log(msgs.slice(0, 12).join('\n')); await S.close();
