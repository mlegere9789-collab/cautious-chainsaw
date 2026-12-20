// Round 6: the WGSL of the WebGPU post pass (render/prototype/src/shaders.mjs postWGSL, the depth-aware depth-of-field gather) compiled by the browser's own WebGPU implementation (software adapter), with a negative control.
// This says the text is valid WGSL for that implementation and nothing about how it looks (a headless capture of the WebGPU canvas is blank on a software adapter).
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/cinema-wgsl-post.mjs
import { startServer, launch } from './lib.mjs';
const S = await startServer(10799), B = await launch(); const ctx = await B.newContext(), page = await ctx.newPage(); let ok = true;
try {
  await page.goto(S.base.replace('app/index.html', 'app/styles.css')).catch(() => { });
  const r = await page.evaluate(async url => {
    const m = await import(url + 'render/prototype/src/shaders.mjs'); const a = await navigator.gpu.requestAdapter(); if (!a) return { noAdapter: true }; const d = await a.requestDevice();
    const msgs = async src => { const mod = d.createShaderModule({ code: src }); const info = await mod.getCompilationInfo(); return info.messages.map(x => `${x.type}:${x.lineNum}:${x.message}`); };
    const K = { frames: 32, frow: '0.0,0.0,0.0,0.0,0.0,0.0,0.0', hrow: '0.0,0.0,0.0' }; let good; try { good = await msgs(m.postWGSL(K)); } catch (e) { return { threw: String(e).slice(0, 300) }; }
    const bad = await msgs(m.postWGSL(K).replace('let cover = clamp(c - r + 1.0, 0.0, 1.0);', 'let cover = clamp(c - r + 1.0, 0.0, 1.0) + nonsense;'));
    return { good, bad };
  }, S.base.replace('app/index.html', ''));
  console.log(JSON.stringify(r)); if (r.noAdapter) { console.log('NOT RUN: no WebGPU adapter'); } else if (r.threw) ok = false; else { ok = r.good.every(x => !x.startsWith('error')) && r.bad.some(x => x.startsWith('error')); }
} catch (e) { console.error(e); ok = false; }
await ctx.close(); await B.close(); await S.close(); console.log(ok ? 'RESULT ok' : 'RESULT FAIL'); process.exit(ok ? 0 : 1);
