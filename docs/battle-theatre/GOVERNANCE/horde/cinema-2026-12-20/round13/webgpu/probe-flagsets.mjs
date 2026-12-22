import { chromium } from '/home/user/cautious-chainsaw/node_modules/playwright/index.mjs';
const SETS = {
  A_current: ['--enable-unsafe-webgpu', '--enable-features=Vulkan,WebGPU', '--use-angle=swiftshader', '--use-webgpu-adapter=swiftshader'],
  B_in_process: ['--enable-unsafe-webgpu', '--enable-features=Vulkan', '--use-angle=swiftshader', '--use-webgpu-adapter=swiftshader', '--in-process-gpu', '--disable-gpu-sandbox'],
  C_no_sandbox: ['--enable-unsafe-webgpu', '--enable-features=Vulkan', '--use-vulkan=swiftshader', '--use-webgpu-adapter=swiftshader', '--disable-gpu-sandbox', '--no-sandbox'],
  D_old_pipeline: ['--enable-unsafe-webgpu', '--disable-features=UseSkiaRenderer,Vulkan', '--use-gl=angle', '--use-angle=swiftshader-webgl', '--use-webgpu-adapter=swiftshader'],
  E_single_proc: ['--enable-unsafe-webgpu', '--use-webgpu-adapter=swiftshader', '--single-process', '--disable-gpu-sandbox'],
};
const only = process.argv[2];
for (const [name, args] of Object.entries(SETS)) {
  if (only && only !== name) continue;
  let b; const out = { name, args: args.join(' ') };
  try {
    b = await chromium.launch({ channel: 'chrome', headless: true, args });
    const ctx = await b.newContext(), p = await ctx.newPage(); await p.route('http://localhost/**', r => r.fulfill({ status: 200, contentType: 'text/html', body: '<html><body>x</body></html>' })); await p.goto('http://localhost/probe');
    out.r = await p.evaluate(async () => {
      const o = {}; if (!('gpu' in navigator)) return { err: 'no navigator.gpu' };
      const a = await navigator.gpu.requestAdapter(); if (!a) return { err: 'no adapter' }; o.adapter = [a.info?.vendor, a.info?.architecture, a.info?.description].filter(Boolean).join(' ');
      const d = await a.requestDevice(); o.device = true; let lost = null; d.lost.then(i => { lost = i.reason + ': ' + i.message; });
      const buf = d.createBuffer({ size: 1024, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC }); const mod = d.createShaderModule({ code: '@group(0) @binding(0) var<storage, read_write> a: array<u32>; @compute @workgroup_size(64) fn main(@builtin(global_invocation_id) i: vec3<u32>) { a[i.x] = i.x * 2u; }' });
      const pipe = d.createComputePipeline({ layout: 'auto', compute: { module: mod, entryPoint: 'main' } }); const bg = d.createBindGroup({ layout: pipe.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: buf } }] });
      const rb = d.createBuffer({ size: 1024, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST });
      const enc = d.createCommandEncoder(); const pass = enc.beginComputePass(); pass.setPipeline(pipe); pass.setBindGroup(0, bg); pass.dispatchWorkgroups(4); pass.end(); enc.copyBufferToBuffer(buf, 0, rb, 0, 1024); d.queue.submit([enc.finish()]);
      await rb.mapAsync(GPUMapMode.READ); const v = new Uint32Array(rb.getMappedRange().slice(0)); o.compute = v[3] === 6 && v[255] === 510; rb.unmap();
      const t0 = performance.now(); while (performance.now() - t0 < 6000) { await new Promise(r => setTimeout(r, 200)); if (lost) break; } o.lostAfterMs = lost ? Math.round(performance.now() - t0) : null; o.lost = lost; return o;
    });
  } catch (e) { out.err = String(e.message || e).slice(0, 300); }
  finally { try { await b.close(); } catch {} }
  console.log(JSON.stringify(out));
}
