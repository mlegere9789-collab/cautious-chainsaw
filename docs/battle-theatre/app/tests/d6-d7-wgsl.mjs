// Software-GL review 2026-12-24, D6 and D7 (staged patch visual-d4-d7): the WGSL the patch touches, compiled by the browser's own WebGPU implementation (the software adapter), each with a negative control: the terrain program of the
// prototype (D7: footprint-weighted detail) and the crowd program of the figure pass (D6: the far dab), assembled exactly as webgpu.mjs and crowd/gpu.mjs assemble them (common(K) + the program).
// This says the text is valid WGSL for that implementation and nothing about how it looks (a headless capture of the WebGPU canvas is blank on a software adapter).
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/d6-d7-wgsl.mjs
import { startServer, launch } from './lib.mjs'; import * as P from '../../render/prototype/src/shaders.mjs'; import * as C from '../src/crowd/shaders-wgsl.mjs';
const K = { frames: 32, frow: '0.0,0.0,0.0,0.0,0.0,0.0,0.0', hrow: '0.0,0.0,0.0' }, SRC = { terrain: P.terrainWGSL(K), crowd: C.wgsl(P.common(K)) };      // assembled in node (the page has no import map for the crowd's modules)
const S = await startServer(10798), B = await launch(); const ctx = await B.newContext(), page = await ctx.newPage(); let ok = true;
try {
  await page.goto(S.base.replace('app/index.html', 'app/styles.css')).catch(() => { });
  const r = await page.evaluate(async SRC => {
    const a = await navigator.gpu.requestAdapter(); if (!a) return { noAdapter: true }; const d = await a.requestDevice();
    const msgs = async src => { const mod = d.createShaderModule({ code: src }); const info = await mod.getCompilationInfo(); return info.messages.map(x => `${x.type}:${x.lineNum}:${x.message}`); }; const out = {};
    for (const [name, from, to] of [['terrain', 'let n1 = vnoise(wp.xz * 0.9);', 'let n1 = vnoise(wp.xz * 0.9) + nonsense;'], ['crowd', 'var kFar = 0.0;', 'var kFar = nonsense;']]) {
      const src = SRC[name]; if (!src.includes(from)) { out[name] = { threw: 'the control anchor is not in the text' }; continue; }
      let good; try { good = await msgs(src); } catch (e) { out[name] = { threw: String(e).slice(0, 300) }; continue; } out[name] = { good, bad: await msgs(src.replace(from, to)) };
    }
    return out;
  }, SRC);
  console.log(JSON.stringify(r)); if (r.noAdapter) { console.log('NOT RUN: no WebGPU adapter'); } else for (const [n, v] of Object.entries(r)) { const good = !v.threw && v.good.every(x => !x.startsWith('error')) && v.bad.some(x => x.startsWith('error')); console.log(n, good ? 'ok' : 'FAIL'); ok = ok && good; }
} catch (e) { console.error(e); ok = false; }
await ctx.close(); await B.close(); await S.close(); console.log(ok ? 'RESULT ok' : 'RESULT FAIL'); process.exit(ok ? 0 : 1);
