// Round 14: does the Dawn instance of the software adapter survive a long block of the page's main thread between requestDevice and the first submit? The product's GPURenderer.create asks for the device first and then spends about 20 s in
// synchronous CPU work (meshes, bakes) before its first submit; the device is reported lost, "A valid external Instance reference no longer exists", at that first submit (round 14 probe: requestDevice at 7.8 s, lost at 29.1 s, one submit).
// This page asks for a device and then (A) blocks the main thread for N seconds in a busy loop, (B) waits N seconds without blocking, (C) blocks in slices of 1 s with a yield between, and submits a trivial compute pass after each; reports only.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/webgpu-probe14c.mjs <outdir> [seconds=22]
import fs from 'node:fs'; import path from 'node:path';
import { startServer, launch, open } from './lib.mjs';
const OUT = path.resolve(process.argv[2] || 'tmp/webgpu-probe14c'), SECS = +(process.argv[3] || 22); fs.mkdirSync(OUT, { recursive: true });
const S = await startServer(+(process.env.PORT || 10881)); const msgs = [], out = {};
for (const mode of ['wait', 'block', 'slices']) {      // one browser for each mode: a dropped instance of one cannot spoil the next
  const B = await launch(), { ctx, page } = await open(B, S.base, { scale: 1 }); page.on('console', m => msgs.push(mode + ' ' + m.type() + ': ' + m.text().slice(0, 200)));
  try {
    out[mode] = await page.evaluate(async ([mode, secs]) => {
      const t0 = performance.now(), r = { mode, secs }; const a = await navigator.gpu.requestAdapter(), d = await a.requestDevice(); let lost = null; d.lost.then(i => { lost = Math.round(performance.now() - t0) + ' ms: ' + i.reason + ' / ' + i.message; });
      const ctxc = document.createElement('canvas').getContext('webgpu'); void ctxc;
      const busy = ms => { const e = performance.now() + ms; while (performance.now() < e) { Math.sqrt(Math.random()); } };
      if (mode === 'block') busy(secs * 1000); else if (mode === 'wait') await new Promise(r => setTimeout(r, secs * 1000)); else for (let i = 0; i < secs; i++) { busy(1000); await new Promise(r => setTimeout(r, 0)); }
      try { const buf = d.createBuffer({ size: 256, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC }), mod = d.createShaderModule({ code: '@group(0) @binding(0) var<storage, read_write> a: array<u32>; @compute @workgroup_size(64) fn main(@builtin(global_invocation_id) g: vec3<u32>) { a[g.x] = g.x * 2u; }' });
        const pipe = d.createComputePipeline({ layout: 'auto', compute: { module: mod, entryPoint: 'main' } }), bg = d.createBindGroup({ layout: pipe.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: buf } }] }), rb = d.createBuffer({ size: 256, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST });
        const enc = d.createCommandEncoder(), p = enc.beginComputePass(); p.setPipeline(pipe); p.setBindGroup(0, bg); p.dispatchWorkgroups(1); p.end(); enc.copyBufferToBuffer(buf, 0, rb, 0, 256); d.queue.submit([enc.finish()]); await rb.mapAsync(GPUMapMode.READ); const v = new Uint32Array(rb.getMappedRange().slice(0)); r.result = v[3] === 6 ? 'compute ok' : 'wrong ' + v[3]; } catch (e) { r.err = String(e && e.message || e).slice(0, 200); }
      await new Promise(r => setTimeout(r, 500)); r.lost = lost; r.totalMs = Math.round(performance.now() - t0); return r;
    }, [mode, SECS]);
  } catch (e) { out[mode] = { err: String(e && e.message || e).slice(0, 300) }; }
  await ctx.close(); await B.close();
}
fs.writeFileSync(path.join(OUT, 'probe14c.json'), JSON.stringify({ out, console: msgs.slice(0, 20) }, null, 1)); console.log(JSON.stringify(out, null, 1)); console.log(msgs.slice(0, 10).join('\n'));
await S.close();
