// Round 15 (DEC-CIN15-2): the WGSL of the smoke renderer and its compute pass (src/fx3d/shaders.mjs WGSL_RENDER, WGSL_COMPUTE) compiled by the browser's own WebGPU implementation (software adapter), with a negative control.
// Says the text is valid WGSL for that implementation and nothing about how it looks.
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema15-wgsl-fx.mjs
import { startServer, launch } from './lib.mjs';
const S = await startServer(+(process.env.PORT || 10798)), B = await launch(); const ctx = await B.newContext(), page = await ctx.newPage(); let ok = true;
try {
  await page.goto(S.base.replace('app/index.html', 'app/styles.css')).catch(() => { });
  const r = await page.evaluate(async url => {
    const m = await import(url + 'app/src/fx3d/shaders.mjs'); const a = await navigator.gpu.requestAdapter(); if (!a) return { noAdapter: true }; const d = await a.requestDevice();
    const msgs = async src => { const mod = d.createShaderModule({ code: src }); const info = await mod.getCompilationInfo(); return info.messages.map(x => `${x.type}:${x.lineNum}:${x.message}`); };
    const out = { render: await msgs(m.WGSL_RENDER), compute: await msgs(m.WGSL_COMPUTE), bad: await msgs(m.WGSL_RENDER.replace('let tf = 1.0 / (1.0 +', 'let tf = nonsense / (1.0 +')) };
    return out;
  }, S.base.replace('app/index.html', ''));
  console.log(JSON.stringify(r)); if (r.noAdapter) { console.log('NOT RUN: no WebGPU adapter'); ok = false; } else ok = r.render.every(x => !x.startsWith('error')) && r.compute.every(x => !x.startsWith('error')) && r.bad.some(x => x.startsWith('error'));
} catch (e) { console.error(e); ok = false; }
await ctx.close(); await B.close(); await S.close(); console.log(ok ? 'RESULT ok' : 'RESULT FAIL'); process.exit(ok ? 0 : 1);
