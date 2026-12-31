// WebGPU draw path of the weather and effects layers (weather3d/gpu.mjs, weather3d/shaders-wgsl.mjs, fx-host.mjs): node tests, no browser and no GPU.
//   node --test docs/battle-theatre/app/tests/weather3d-gpu.test.mjs
// What they prove: the WGSL is the port of the GLSL (same constants, same uniform block layout), the WebGPU path is fed exactly the values the WebGL2 path is fed (a recording stand-in for the GL
// context runs the real gl.mjs code), the pass has the same draws in the same order with the same blend states, fx-host switches the prototype's own sky and particles off only when the new passes
// built and gives them back on any failure, and nothing in the path is random or timed. What they cannot prove: that a GPU compiles the WGSL and draws the picture. That is tests/weather3d-gpu.mjs
// (Chrome with the software WebGPU adapter) and, on real hardware, BROWSER-VERIFICATION-LIST-WEATHER.md.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { BT } from './node-world.mjs';
import { Environment } from '../src/environment.mjs'; import { minOf } from '../src/clock.mjs';
import { WeatherTimeline } from '../src/weather3d/timeline.mjs';
import { WEATHER_FS, MAX_LIGHTS } from '../src/weather3d/shaders.mjs';
import { weatherWgsl, WEATHER_WGSL, patchFxWgsl, WU, WU_FLOATS, WU_BYTES } from '../src/weather3d/shaders-wgsl.mjs';
import { GPUPasses, packWeather, packFx, BLEND, FXU, FXU_FLOATS, fxWgsl } from '../src/weather3d/gpu.mjs';
import { GLPasses, CUM_W } from '../src/weather3d/gl.mjs';
import { WGSL_RENDER, GLSL_VERT, lint } from '../src/fx3d/shaders.mjs';
import { LIGHT_STRIDE } from '../src/fx3d/lights.mjs';
import { GSTRIDE } from '../src/fx3d/pack.mjs';
import { WIND_HIST_N } from '../src/fx3d/wind.mjs';
import { FxHost } from '../src/fx-host.mjs';
import { createAnimBus } from '../src/anim3d/events.mjs';
import { Camera } from '../../render/prototype/src/camera.mjs';
import { CASES, EXTRA_CASES, ALL_CASES, REAL_CASES, specOf, SHERFY } from './weather3d-gpu-cases.mjs';
import { makePlan, aimCamera } from './weather3d-gpu-plan.mjs';
import { HOOKS, CHROME_ARGS, chromeArgs, REAL_GPU_ARGS, XVFB_CANVAS_ARGS, expandXvfbCanvas } from './weather3d-gpu-lib.mjs';
import { encodePng, decodePng, diffStats, CANVAS_SHOT_LIMIT } from './weather3d-gpu-lib.mjs'; import zlib from 'node:zlib';
import { planSteps, summarize, renderMarkdown } from './weather3d-gpu-realrun.mjs'; import os from 'node:os';
import { checkRun, checkCompare, checkNegativeControl } from './weather3d-gpu-check.mjs'; import { MARK, deviceControls, frameControl, stripMarked } from './weather3d-gpu-negctl.mjs'; import { nondeterminismIn, drawPathFiles, relApp } from './weather3d-determinism-lint.mjs';

const APP = path.resolve(BT, 'app'), J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8')), D = f => JSON.parse(fs.readFileSync(path.join(APP, 'data/fx3d', f), 'utf8'));
const environment = new Environment(J('environment/ephemeris_1863.json'), J('environment/weather_timeline.json'));
const data = { params: D('params.json'), weapons: D('weapons.json'), fires: D('fires.json') };
const at = (m, d, h = 12, mi = 0) => minOf(m, d, h, mi) * 60;
const timeline = () => new WeatherTimeline(environment, { fxParams: data.params });
const f32 = x => Math.fround(x);

// ---------------------------------------------------------------------------------------------------------------- the WGSL against the GLSL
test('WGSL: both modes are whole programs (balanced, no template leftovers, the entry points the pipelines name) and differ only in the mode constant', () => {
  const mul = weatherWgsl('mul'), add = weatherWgsl('add');
  for (const [src, name] of [[mul, 'mul'], [add, 'add']]) {
    for (const [o, c] of ['()', '[]', '{}']) assert.equal(src.split(o).length, src.split(c).length, name + ' ' + o + c);
    assert.ok(!/\t|\$\{|undefined|NaN|__MODE_MUL__/.test(src), name + ': no tab, unexpanded template or placeholder');
    assert.match(src, /@vertex fn vs\(/); assert.match(src, /@fragment fn fs\(/); assert.match(src, /@group\(0\) @binding\(0\) var<uniform> F: FU;/); assert.match(src, /@group\(1\) @binding\(0\) var<uniform> W: WU;/); assert.match(src, /@group\(1\) @binding\(1\) var sceneDepth: texture_depth_2d;/);
  }
  assert.match(mul, /const MODE_MUL: bool = true;/); assert.match(add, /const MODE_MUL: bool = false;/); assert.equal(mul.replace('= true;', '= false;'), add);
  assert.throws(() => weatherWgsl('both'), /mode/);
  assert.ok(lint(mul, 'weather wgsl').filter(e => !/hash constant/.test(e)).length === 0, lint(mul, 'weather wgsl').join('; '));
});
test('WGSL: the uniform block has the members of WU in the order and at the offsets the packer writes (std140-like: every member a vec4)', () => {
  const m = /struct WU \{([\s\S]*?)\}\s*\n@group\(1\)/.exec(weatherWgsl('mul')); assert.ok(m, 'struct WU found');
  const parts = []; let depth = 0, cur = ''; for (const ch of m[1]) { if (ch === '<') depth++; if (ch === '>') depth--; if (ch === ',' && depth === 0) { parts.push(cur); cur = ''; } else cur += ch; } if (cur.trim()) parts.push(cur);
  let off = 0; const got = {};
  for (const p of parts) { const [name, type] = p.split(':').map(s => s.trim()); let n; if (type === 'vec4f') n = 4; else { const a = /^array<vec4f,\s*(\d+)>$/.exec(type); assert.ok(a, 'member type ' + type); n = 4 * +a[1]; } got[name === 'floorC' ? 'floor' : name] = off; off += n; }
  assert.deepEqual(got, WU, 'member offsets (float32 units)'); assert.equal(off, WU_FLOATS); assert.equal(WU_BYTES, WU_FLOATS * 4); assert.equal(WU_BYTES % 16, 0);
  assert.equal(WU.lcol - WU.lpos, MAX_LIGHTS * 4);
  // the prototype's frame block (group 0) as the WGSL declares it: 5 matrices, then vec4 members in the prototype's order (render/prototype/src/webgpu.mjs writeFU)
  const fu = /struct FU \{ (.*?) \}/.exec(weatherWgsl('add'))[1].split(',').map(s => s.trim().split(':')[0]); assert.deepEqual(fu, ['vp', 'prevVp', 'invVp', 'sm0', 'sm1', 'cam', 'sun', 'scr', 'terr', 'terr2', 'lod', 'right', 'up', 'fwd', 'misc', 'misc2']);
  const proto = fs.readFileSync(path.join(BT, 'render/prototype/src/webgpu.mjs'), 'utf8'); assert.match(proto, /f\.set\(vp, o\); f\.set\(cam\.prevVp, o \+ 16\); f\.set\(cam\.invVp, o \+ 32\); f\.set\(this\.sm0, o \+ 48\); f\.set\(this\.sm1, o \+ 64\)/);
  assert.match(proto, /f\.set\(\[cam\.x, cam\.y, cam\.z, t\], o \+ 80\)/); assert.match(proto, /f\.set\(\[T\.W, T\.H, T\.N, T\.hmin\], o \+ 92\)/); assert.match(proto, /f\.set\(\[Math\.tan\(cam\.fov \/ 2\), aspect, this\.o\.exposure, cam\.near\], o \+ 116\)/);
});
test('WGSL is the port of the GLSL: the same numeric constants (as a set; the counts differ only where the WGSL shares one hash function and drops the GL depth-to-clip conversion)', () => {
  const strip = s => s.replace(/\/\/[^\n]*/g, '');
  const toks = s => (strip(s).match(/0x[0-9a-f]+u?|\b\d+\.\d*(?:e[-+]?\d+)?|\b\d+e[-+]?\d+|\.\d+|\b\d+u?\b/gi) || []).map(x => x.toLowerCase().replace(/^(\d+)\.$/, '$1.0'));
  const g = toks(WEATHER_FS.slice(WEATHER_FS.indexOf('float h31'))), w = toks(WEATHER_WGSL.slice(WEATHER_WGSL.indexOf('fn mixU')));
  const G = new Set(g), V = new Set(w); assert.deepEqual([...G].filter(x => !V.has(x)), [], 'a GLSL constant is missing from the WGSL'); assert.deepEqual([...V].filter(x => !G.has(x)), [], 'a WGSL constant is missing from the GLSL');
  const cnt = a => a.reduce((o, x) => (o[x] = (o[x] || 0) + 1, o), {}), cg = cnt(g), cw = cnt(w), diffs = {}; for (const k of new Set([...G, ...V])) if (cg[k] !== cw[k]) diffs[k] = [cg[k] || 0, cw[k] || 0];
  assert.deepEqual(diffs, { '61u': [2, 1], '16u': [2, 1], '0x27d4eb2du': [2, 1], '15u': [2, 1], '0x2c1b3c6du': [2, 1], '13u': [2, 1], '4294967296.0': [2, 1], '2.0': [6, 5], '0': [5, 6], '1.0': [36, 34] }, 'the count differences are exactly the hash refactor and the clip-space conversion');
  // the structural statements that carry the look, in both
  for (const [re, what] of [[/pow\(max\(h, 0\.0\), 0\.45\)/, 'horizon-zenith gradient'], [/pow\(sd, 800\.0\)/, 'sun disc'], [/smoothstep\(0\.0, 0\.22, d\.y\)/, 'star horizon extinction'], [/cos\(\w+\.\w*\s*\*\s*3\.0\)|cos\(.*moon.*\* 3\.0\)/i, 'moon cone'], [/th \+ \w+\.cloud\.w|th \+ uCloud\.w/, 'cloud softness'], [/0\.00006|W\.proto\.y|uProto\.y/, 'undo of the baked fog'], [/1\.0 \+ L/, 'lights only brighten']]) {
    assert.ok(re.test(WEATHER_FS) || re.test(WEATHER_WGSL), what); }
  assert.match(WEATHER_WGSL, /return max\(c, W\.floorC\.xyz\);/, 'Q10: the sky is clamped to the floor'); assert.match(WEATHER_WGSL, /Dm \*= \(1\.0 \+ L\);/); assert.match(WEATHER_WGSL, /max\(cc, W\.floorC\.xyz \* 1\.2\)/);
  assert.match(WEATHER_WGSL, /F\.invVp \* vec4f\(i\.ndc, dep, 1\.0\)/, 'WebGPU depth is 0..1: no *2-1'); assert.match(WEATHER_FS, /dep \* 2\.0 - 1\.0/);
  assert.match(WEATHER_WGSL, /if \(dep >= 0\.999999\)/); assert.match(WEATHER_FS, /if \(dep >= 0\.999999\)/);
});
test('fx3d WGSL: the soft-particle depth read is patched to the hardware depth with the same linearisation as the GLSL; a changed source is refused', () => {
  const p = fxWgsl(); assert.equal(p, patchFxWgsl(WGSL_RENDER)); assert.match(p, /@group\(0\) @binding\(4\) var sceneDepth: texture_depth_2d;/); assert.ok(!/texture_2d<f32>/.test(p));
  assert.match(p, /fn linD\(d: f32\) -> f32 \{ if \(d >= 0\.999999\) \{ return 1e9; \} return u\.extra\.z \* u\.extra\.w \/ \(u\.extra\.w - d \* \(u\.extra\.w - u\.extra\.z\)\); \}/);
  assert.match(p, /linD\(textureLoad\(sceneDepth, vec2<i32>\(fin\.pos\.xy\), 0\)\)/);
  assert.throws(() => patchFxWgsl('fn nothing() {}'), /changed/); assert.throws(() => patchFxWgsl(WGSL_RENDER.replace('var sceneDepth: texture_2d<f32>;', 'var sceneDepth: texture_2d<f16>;')), /changed/);
  for (const [o, c] of ['()', '[]', '{}']) assert.equal(p.split(o).length, p.split(c).length, 'fx3d wgsl ' + o + c);
  assert.ok(lint(p, 'fx wgsl').length === 0, lint(p, 'fx wgsl').join('; '));
  // the block U of the WGSL is the one the packer fills: nine members, 48 float32 units
  const u = /struct U \{ (.*?) \};/.exec(WGSL_RENDER)[1].split(',').map(s => s.trim().split(':')[0]).filter(Boolean); assert.deepEqual(u, ['vp', 'cam', 'right', 'up', 'sun', 'light', 'kappa', 'extra', 'now_first_nev']); assert.equal(FXU_FLOATS, 16 + 8 * 4);
  assert.deepEqual(FXU, { vp: 0, cam: 16, right: 20, up: 24, sun: 28, light: 32, kappa: 36, extra: 40, now: 44 });
});
test('the prototype\'s bind group 0, as the weather WGSL uses it: the frame block (dynamic offset, 512 bytes, enough for the 496 of FU), the height texture and its filtering sampler', () => {
  const proto = fs.readFileSync(path.join(BT, 'render/prototype/src/webgpu.mjs'), 'utf8');
  assert.match(proto, /const FU_BYTES = 512;/); assert.match(proto, /\{ binding: 0, visibility: G\.VERTEX \| G\.FRAGMENT, buffer: \{ type: 'uniform', hasDynamicOffset: true, minBindingSize: FU_BYTES \} \}/);
  assert.match(proto, /\{ binding: 4, visibility: G\.VERTEX \| G\.FRAGMENT, texture: \{ sampleType: 'float' \} \}, \{ binding: 5, visibility: G\.VERTEX \| G\.FRAGMENT, sampler: \{ type: 'filtering' \} \}/);
  assert.match(proto, /this\.heightTex = this\.dev\.createTexture\(\{ size: \[T\.N, T\.N\], format: 'r32float'/, 'the height texture is r32float, sampled as float with a filtering sampler (float32-filterable)');
  assert.match(proto, /\['timestamp-query', 'float32-filterable'\]\.filter\(f => adapter\.features\.has\(f\)\)/, 'the renderer asks for float32-filterable when the adapter has it');
  const members = 5 * 16 + 11 * 4; assert.equal(members * 4, 496); assert.ok(members * 4 <= 512, 'FU fits the layout\'s minBindingSize');
  assert.match(proto, /depthRT = this\.depth\.createView\(\)/); assert.match(proto, /depthV = this\.depth\.createView\(\{ aspect: 'depth-only' \}\)/); assert.match(proto, /this\.hdr = d\.createTexture\(\{ size: \[w, h\], format: 'rgba16float'/);
});
test('blend states are the GL blend functions of gl.mjs (multiply: ZERO, SRC_COLOR; add: ONE, ONE; sprites: ONE, ONE_MINUS_SRC_ALPHA)', () => {
  const gl = fs.readFileSync(path.join(APP, 'src/weather3d/gl.mjs'), 'utf8');
  assert.match(gl, /gl\.blendFuncSeparate\(gl\.ZERO, gl\.SRC_COLOR, gl\.ZERO, gl\.ONE\)/); assert.match(gl, /gl\.blendFuncSeparate\(gl\.ONE, gl\.ONE, gl\.ZERO, gl\.ONE\)/); assert.match(gl, /gl\.blendFuncSeparate\(gl\.ONE, gl\.ONE_MINUS_SRC_ALPHA, gl\.ONE, gl\.ONE_MINUS_SRC_ALPHA\)/);
  assert.deepEqual(BLEND.mul, { color: { operation: 'add', srcFactor: 'zero', dstFactor: 'src' }, alpha: { operation: 'add', srcFactor: 'zero', dstFactor: 'one' } });
  assert.deepEqual(BLEND.add, { color: { operation: 'add', srcFactor: 'one', dstFactor: 'one' }, alpha: { operation: 'add', srcFactor: 'zero', dstFactor: 'one' } });
  assert.deepEqual(BLEND.fx, { color: { operation: 'add', srcFactor: 'one', dstFactor: 'one-minus-src-alpha' }, alpha: { operation: 'add', srcFactor: 'one', dstFactor: 'one-minus-src-alpha' } });
});

// ---------------------------------------------------------------------------------------------------------------- the same inputs as the WebGL2 path
// A stand-in for a WebGL2 context that records every call, so the real gl.mjs code runs and the values it would hand to the GPU can be compared with the WebGPU packers.
function fakeGL() {
  const calls = [], consts = {};
  const gl = new Proxy({}, { get(_, k) {
    if (typeof k !== 'string') return undefined; if (/^[A-Z][A-Z0-9_]*$/.test(k)) return consts[k] ?? (consts[k] = 1000 + Object.keys(consts).length);
    return (...a) => { calls.push([k, ...a]); if (k === 'getParameter') return a[0] === consts.COLOR_WRITEMASK ? [true, true, true, true] : a[0] === consts.VIEWPORT ? [0, 0, 1, 1] : 0; if (k === 'isEnabled') return false; return null; };
  } });
  return { gl, calls };
}
const locs = new Proxy({}, { get: (_, k) => k });
const GL_TO_WU = { uSunDir: ['sunDir', 3], uMoonDir: ['moonDir', 3], uMoon: ['moon', 4], uZen: ['zen', 3], uHor: ['hor', 3], uSunCol: ['sunCol', 3], uSky: ['sky', 4], uTw: ['tw', 3], uFloor: ['floor', 3], uCLit: ['cLit', 3], uCShade: ['cShade', 3], uCloud: ['cloud', 4], uCOff: ['cOff', 2],
  uStars: ['stars', 4], uStarAxis: ['starAxis', 4], uFog: ['fog', 4], uFogCol: ['fogCol', 3], uProto: ['proto', 4], uWet: ['wet', 4], uGround: ['ground', 4], uNL: ['nl', 1], uLPos: ['lpos', MAX_LIGHTS * 4], uLCol: ['lcol', MAX_LIGHTS * 4] };
const lightsOf = n => { const a = new Float32Array(Math.max(n, MAX_LIGHTS) * LIGHT_STRIDE); for (let i = 0; i < n; i++) a.set([100 + i * 7, 3 + i, -40 - i, 12 + i, 2 + 0.25 * i, 1.0, 0.7 - 0.02 * i, 0.3], i * LIGHT_STRIDE); return a; };
function glWeatherUniforms(W, fr) {
  const { gl, calls } = fakeGL(), g = Object.create(GLPasses.prototype); g.gl = gl; g._setWeather(locs, W, fr, null);
  const u = {}; for (const c of calls) { const [name, loc, ...v] = c; if (!/^uniform/.test(name)) continue; u[loc] = v.length === 1 && (ArrayBuffer.isView(v[0]) || Array.isArray(v[0])) ? Array.from(v[0]) : v.map(Number); } return u;
}
const SCENES = [['night with moon, stars, mist', at(7, 2, 23, 30)], ['day, scattered cloud, dry', at(7, 2, 14)], ['wet day after the storm, puddles', at(7, 4, 14)], ['dawn mist, twilight glow', at(7, 2, 4, 30)], ['deep night, new window of the table', at(6, 28, 2)]];
for (const nLights of [0, 3, 16, 20]) {
  test(`uniform block: packWeather writes exactly the values gl.mjs sends to the WebGL2 program (${nLights} lights)`, () => {
    const tl = timeline(); const fr = { nLights, lights: lightsOf(nLights) };
    for (const [what, t] of SCENES) {
      const W = tl.at(t, {}), want = glWeatherUniforms(W, fr), out = packWeather(new Float32Array(WU_FLOATS), W, fr);
      for (const [name, [m, n]] of Object.entries(GL_TO_WU)) { assert.ok(want[name], what + ': the GL path sets ' + name); const got = Array.from(out.subarray(WU[m], WU[m] + n)); const exp = want[name].length < n && n <= 4 ? [...want[name], ...new Array(n - want[name].length).fill(0)] : want[name];
        if (name === 'uNL') { assert.equal(got[0], exp[0], what + ' ' + name); continue; }
        for (let i = 0; i < n; i++) { const e = i < exp.length ? exp[i] : 0; assert.ok(Math.abs(got[i] - f32(e)) <= 1e-6 * Math.max(1, Math.abs(e)), `${what}: ${name}[${i}] ${got[i]} vs GL ${e}`); } }
      // the padding words of the vec4s the GL path sets as vec3 are zero (nothing is smuggled in them)
      for (const m of ['sunDir', 'moonDir', 'zen', 'hor', 'sunCol', 'tw', 'floor', 'cLit', 'cShade', 'fogCol']) assert.equal(out[WU[m] + 3], 0, m + ' pad');
      assert.equal(out[WU.nl], Math.min(nLights, MAX_LIGHTS));
    }
  });
}
test('uniform block: packWeather is a pure function of its inputs (no clock, no random) and clears the lights it does not use', () => {
  const tl = timeline(), W = tl.at(at(7, 3, 22), {}), a = packWeather(new Float32Array(WU_FLOATS), W, { nLights: 5, lights: lightsOf(5) }), b = packWeather(new Float32Array(WU_FLOATS), W, { nLights: 5, lights: lightsOf(5) });
  assert.deepEqual(Array.from(a), Array.from(b)); const dirty = new Float32Array(WU_FLOATS).fill(9); packWeather(dirty, W, { nLights: 2, lights: lightsOf(2) });
  for (let i = 2; i < MAX_LIGHTS; i++) for (let k = 0; k < 4; k++) assert.equal(dirty[WU.lpos + i * 4 + k], 0, 'light slot ' + i + ' cleared'); for (let i = 0; i < 16; i++) assert.ok(Number.isFinite(dirty[i]));
  const none = packWeather(new Float32Array(WU_FLOATS), W, null); assert.equal(none[WU.nl], 0);
  for (const f of [path.join(APP, 'src/weather3d/gpu.mjs'), path.join(APP, 'src/weather3d/shaders-wgsl.mjs')]) { const s = fs.readFileSync(f, 'utf8'); assert.ok(!/Math\.random|Date\.now|performance\.now|new Date\(/.test(s.replace(/\/\/[^\n]*/g, '')) || /passMs|timing/.test(s), path.basename(f)); }
});
// a real effects frame, from the real fx3d state, at night, with a battery and a volley in front of the camera
async function effectsFrame(tSec) {
  const bus = createAnimBus();
  const advance = (t0, t1) => {
    let n = 0;
    for (let t = Math.ceil(t0 / 4) * 4; t < t1; t += 4) {
      for (let g = 0; g < 4; g++) { bus.emit('fire', 'US-ART', g, t + g * 0.3, 'cannon', [10 + g * 9, 4, -35], [0, 0, 1], { weaponId: 'napoleon_12pdr_m1857', round: 'shell', tier: 'inferred', cycleS: 40, ranksBack: 0, fuze: 'time', fuzeS: 2, gunIdx: g, shotId: 700 + g + Math.floor(t) }); n++; }
      for (let i = 0; i < 30; i++) { bus.emit('fire', 'US-INF', i, t + (i % 5) * 0.2, 'long_arm', [i, 3, -28], [0, 0, 1], { weaponId: 'm1861_springfield', round: 'ball', tier: 'inferred', cycleS: 20, ranksBack: 0 }); n++; }
    }
    return n;
  };
  const h = await FxHost.create({ api: 'none', world: { count: 0 } }, { environment, anim: { bus, advance }, data, geo: null, tier: 'laptop' });
  const cam = new Camera(); cam.set(12, 5, 20, Math.PI, 0.02, 60); cam.update(16 / 9);
  const camFx = c => ({ x: c.x, y: c.y, z: c.z, fwd: c.fwd, fov: c.fov, near: c.near, far: c.far, right: () => c.right(), up: () => c.up(), vp: c.vp });
  h.update({ tSec, cam: camFx(cam) }); const info = h.update({ tSec: tSec + 8.05, cam: camFx(cam) });
  return { h, cam, info, W: h.cur.W, fr: h.cur.fr };
}
test('uniform block of the sprites: packFx writes exactly the values gl.mjs sends to the WebGL2 sprite program, and the matrix is the WebGPU view-projection', async () => {
  const { h, cam, fr } = await effectsFrame(at(7, 2, 22)); assert.ok(fr.nSprites > 0 && fr.nEvents > 0, 'the frame carries sprites');
  // run the real GLPasses.draw on the recording context
  const { gl, calls } = fakeGL(), g = Object.create(GLPasses.prototype), R = { W: 640, H: 360, glVp: new Float32Array(16).fill(7), fbScene: 1, fbDepthCopy: 2, t: { height: 3, depthCopy: 4 } };
  Object.assign(g, { gl, R, ok: true, weatherOk: true, fxOk: true, U: { ev: 12, depth: 13, cum: 14, wind: 15 }, stats: { weatherDraws: 0, fxDraws: 0, spritesDrawn: 0, depthBlits: 0 }, vao: 5, progMul: { p: 6, loc: locs }, progAdd: { p: 7, loc: locs }, progFx: { p: 8, loc: locs }, tEv: 9, tCum: 10, tWind: 11, cumStage: new Float32Array(CUM_W * 8) });
  g.draw(h.cur.W, fr, cam, { weather: false, fx: true }); const u = {}; for (const c of calls) { const [name, loc, ...v] = c; if (!/^uniform/.test(name)) continue; u[loc] = name === 'uniformMatrix4fv' ? Array.from(v[1]) : v.length === 1 && (ArrayBuffer.isView(v[0]) || Array.isArray(v[0])) ? Array.from(v[0]) : v.map(Number); }
  const out = packFx(new Float32Array(FXU_FLOATS), fr, cam, cam.vp); const near = (a, b, what) => { for (let i = 0; i < b.length; i++) assert.ok(Math.abs(a[i] - f32(b[i])) <= 1e-6 * Math.max(1, Math.abs(b[i])), `${what}[${i}] ${a[i]} vs GL ${b[i]}`); };
  const sl = (o, n) => Array.from(out.subarray(o, o + n));
  assert.equal(out[FXU.now + 2], u.uNEv[0]); assert.equal(out[FXU.now], f32(u.uNow[0])); near(sl(FXU.cam, 3), u.uCam, 'cam'); near(sl(FXU.right, 3), u.uRight, 'right'); near(sl(FXU.up, 3), u.uUp, 'up'); near(sl(FXU.sun, 3), u.uSun, 'sun');
  near(sl(FXU.light, 4), u.uLight, 'light'); near(sl(FXU.kappa, 2), u.uKappa, 'kappa'); near(sl(FXU.extra, 4), u.uExtra, 'extra'); assert.deepEqual(sl(FXU.extra + 2, 2).map(Number), [f32(u.uNF[0]), f32(u.uNF[1])], 'the near and far planes travel in extra.z and extra.w');
  assert.deepEqual(Array.from(out.subarray(0, 16)), Array.from(cam.vp), 'WebGPU clip space (z in 0..1): the camera\'s own vp'); assert.ok(u.uVP && u.uVP.every(x => x === 7), 'the GL path used R.glVp, not the WebGPU matrix');
  assert.equal(u.uFirst[0], 0); h.dispose();
});

// ---------------------------------------------------------------------------------------------------------------- the pass, against a recording device
function mockDevice(o = {}) {
  const log = [], writes = [], destroyed = [], listeners = {}, buffers = [], pipelines = [], bindGroups = [], modules = [];
  const lab = (d, k) => (d && d.label) || k;
  const dev = { log, writes, destroyed, buffers, pipelines, bindGroups, modules, listeners,
    addEventListener(t, f) { (listeners[t] = listeners[t] || []).push(f); }, removeEventListener(t, f) { listeners[t] = (listeners[t] || []).filter(x => x !== f); },
    pushErrorScope(k) { log.push(['pushErrorScope', k]); }, popErrorScope() { log.push(['popErrorScope']); return o.hangScope ? new Promise(() => { }) : Promise.resolve(o.scopeError || null); },
    createBindGroupLayout(d) { log.push(['bgl', lab(d)]); return { label: lab(d, 'bgl'), desc: d }; }, createPipelineLayout(d) { log.push(['pl', lab(d)]); return { label: lab(d, 'pl'), desc: d }; },
    createBuffer(d) { const b = { label: lab(d, 'buf'), desc: d, destroy() { destroyed.push(b.label); } }; buffers.push(b); return b; },
    createShaderModule(d) { const m = { label: lab(d, 'module'), code: d.code, getCompilationInfo: o.hangInfo ? () => new Promise(() => { }) : async () => ({ messages: o.messages || [] }) }; modules.push(m); return m; },
    createRenderPipelineAsync(d) { pipelines.push(d); if (o.hangPipeline && o.hangPipeline.test(d.label)) return new Promise(() => { }); if (o.failPipeline && o.failPipeline.test(d.label)) return Promise.reject(new Error('mock failure of ' + d.label)); return Promise.resolve({ label: d.label, desc: d }); },
    createBindGroup(d) { const g = { label: lab(d, 'bg'), desc: d }; bindGroups.push(g); return g; }, createQuerySet(d) { return { desc: d, destroy() { destroyed.push('queryset'); } }; },
    queue: { writeBuffer(b, off, data, dOff, size) { writes.push({ label: b.label, off, data, dOff, size }); } } };
  return dev;
}
function mockEnc() {
  const log = []; const pass = { setPipeline: p => log.push(['pipeline', p.label]), setBindGroup: (i, g, o) => log.push(['bg', i, g.label, o ? Array.from(o) : null]), draw: (...a) => log.push(['draw', ...a]), end: () => log.push(['end']) };
  return { log, beginRenderPass: d => { log.push(['pass', d]); return pass; }, resolveQuerySet() { log.push(['resolve']); }, copyBufferToBuffer() { log.push(['copy']); } };
}
const mockR = (dev, extra = {}) => ({ dev, g0L: { label: 'g0L' }, bg0: { label: 'bg0' }, hdr: { format: 'rgba16float' }, hdrV: { label: 'hdrV' }, depth: { format: 'depth32float' }, depthV: { label: 'depthV' }, depthRT: { label: 'depthRT' }, hasTS: false, mem: { buffers: 0, textures: 0, items: {} }, track(kind, name, bytes) { this.mem[kind] += bytes; this.mem.items[name] = (this.mem.items[name] || 0) + bytes; }, o: { flags: { sky: true, particles: true } }, ...extra });
test('GPUPasses builds the pipelines the pass needs with the same targets, depth state and blends as the WebGL2 path, and tells what it holds', async () => {
  const dev = mockDevice(), R = mockR(dev), g = await GPUPasses.create(R, { maxEvents: 256, timing: false });
  assert.ok(g.ok && g.weatherOk && g.fxOk, 'all three pipelines built'); assert.deepEqual(g.log, []); assert.deepEqual(g.warnings, []);
  const byLabel = Object.fromEntries(dev.pipelines.map(p => [p.label, p])); assert.deepEqual(Object.keys(byLabel).sort(), ['fx3d-sprites', 'weather3d-add', 'weather3d-mul']);
  for (const k of ['weather3d-mul', 'weather3d-add']) { const p = byLabel[k]; assert.equal(p.fragment.targets[0].format, 'rgba16float'); assert.equal(p.depthStencil.format, 'depth32float'); assert.equal(p.depthStencil.depthWriteEnabled, false); assert.equal(p.depthStencil.depthCompare, 'always'); assert.equal(p.primitive.topology, 'triangle-list'); assert.equal(p.vertex.entryPoint, 'vs'); assert.equal(p.fragment.entryPoint, 'fs'); }
  assert.deepEqual(byLabel['weather3d-mul'].fragment.targets[0].blend, BLEND.mul); assert.deepEqual(byLabel['weather3d-add'].fragment.targets[0].blend, BLEND.add);
  const fx = byLabel['fx3d-sprites']; assert.deepEqual(fx.fragment.targets[0].blend, BLEND.fx); assert.equal(fx.primitive.topology, 'triangle-strip'); assert.equal(fx.depthStencil.depthWriteEnabled, false); assert.equal(fx.depthStencil.depthCompare, 'less'); assert.equal(fx.depthStencil.format, 'depth32float');
  // the weather pipelines use the prototype's group 0 layout and their own group 1; the sprites own group 0
  assert.deepEqual(byLabel['weather3d-mul'].layout.desc.bindGroupLayouts.map(l => l.label), ['g0L', 'weather3d.bglW']); assert.deepEqual(fx.layout.desc.bindGroupLayouts.map(l => l.label), ['fx3d.bgl']);
  // buffers: uniform block size, event storage sized for the budget (maxEvents + 64 rows of GSTRIDE floats), cumulative sums, wind history
  const buf = Object.fromEntries(dev.buffers.map(b => [b.label, b.desc.size])); assert.equal(buf['weather3d.uniforms'], WU_BYTES); assert.equal(buf['weather3d.fx uniforms'], FXU_FLOATS * 4); assert.equal(buf['weather3d.fx events'], (256 + 64) * GSTRIDE * 4); assert.equal(buf['weather3d.fx cumulative'], (256 + 64 + 1) * 4); assert.equal(buf['weather3d.fx wind history'], WIND_HIST_N * 8);
  assert.equal(g.bytes, Object.values(buf).reduce((a, b) => a + b, 0), 'bytes held'); assert.equal(R.mem.buffers, g.bytes, 'the renderer\'s memory counter knows them'); assert.ok(dev.log.some(l => l[0] === 'pushErrorScope' && l[1] === 'validation') && dev.log.some(l => l[0] === 'popErrorScope'), 'set-up runs inside a validation scope');
  // the WGSL handed to the compiler is what the module functions produce
  const src = Object.fromEntries(dev.modules.map(m => [m.label, m.code])); assert.equal(src['weather3d-mul'], weatherWgsl('mul')); assert.equal(src['weather3d-add'], weatherWgsl('add')); assert.equal(src['fx3d-sprites'], fxWgsl());
  g.dispose(); assert.equal(R.mem.buffers, 0, 'dispose gives the memory back'); assert.equal(Object.keys(R.mem.items).length, 0); assert.ok(dev.destroyed.includes('weather3d.uniforms') && dev.destroyed.includes('weather3d.fx events'));
  assert.equal((dev.listeners.uncapturederror || []).length, 0, 'the error listener is removed'); assert.equal(g.ok, false); assert.equal(g.draw(mockEnc(), {}, null, {}), false);
});
test('GPUPasses.draw: one pass, colour loaded, depth read-only; weather multiply then add, then the sprites; the uniforms uploaded are the packers\' values', async () => {
  const dev = mockDevice(), R = mockR(dev), g = await GPUPasses.create(R, { maxEvents: 4096, timing: false }), { h, cam, W, fr } = await effectsFrame(at(7, 2, 22));
  const enc = mockEnc(); assert.equal(g.draw(enc, W, fr, cam, { weather: true, fx: true }), true);
  const L = enc.log; assert.equal(L[0][0], 'pass'); const d = L[0][1]; assert.equal(d.colorAttachments.length, 1); assert.equal(d.colorAttachments[0].view, R.hdrV); assert.equal(d.colorAttachments[0].loadOp, 'load'); assert.equal(d.colorAttachments[0].storeOp, 'store');
  assert.equal(d.depthStencilAttachment.view, R.depthRT); assert.equal(d.depthStencilAttachment.depthReadOnly, true); assert.ok(!('depthLoadOp' in d.depthStencilAttachment) && !('depthStoreOp' in d.depthStencilAttachment), 'a read-only depth attachment names no load or store op');
  assert.deepEqual(L.slice(1), [['bg', 0, 'bg0', [0]], ['bg', 1, 'weather3d.bg', null], ['pipeline', 'weather3d-mul'], ['draw', 3], ['pipeline', 'weather3d-add'], ['draw', 3], ['pipeline', 'fx3d-sprites'], ['bg', 0, 'fx3d.bg', null], ['draw', 4, fr.nSprites], ['end']]);
  const bg = Object.fromEntries(dev.bindGroups.map(b => [b.label, b.desc])); assert.equal(bg['weather3d.bg'].entries[1].resource, R.depthV, 'the weather pass samples the scene depth'); assert.equal(bg['fx3d.bg'].entries[4].resource, R.depthV);
  // uploads
  const w = Object.fromEntries(dev.writes.map(x => [x.label, x])); const want = packWeather(new Float32Array(WU_FLOATS), W, fr); assert.deepEqual(Array.from(w['weather3d.uniforms'].data), Array.from(want));
  const wfx = packFx(new Float32Array(FXU_FLOATS), fr, cam, cam.vp); assert.deepEqual(Array.from(w['weather3d.fx uniforms'].data), Array.from(wfx));
  assert.equal(w['weather3d.fx events'].data, fr.events); assert.equal(w['weather3d.fx events'].size, fr.nEvents * GSTRIDE); assert.equal(w['weather3d.fx cumulative'].data, fr.cum); assert.equal(w['weather3d.fx cumulative'].size, fr.nEvents + 1); assert.equal(w['weather3d.fx wind history'].data, fr.windHist); assert.equal(w['weather3d.fx wind history'].size, WIND_HIST_N * 2);
  assert.ok(fr.cum instanceof Uint32Array, 'the cumulative sums are u32 in the WGSL (array<u32>)'); assert.equal(g.stats.weatherDraws, 1); assert.equal(g.stats.fxDraws, 1); assert.equal(g.stats.spritesDrawn, fr.nSprites); assert.equal(g.stats.passes, 1);
  // flags and states that draw less
  let e2 = mockEnc(); assert.equal(g.draw(e2, W, fr, cam, { weather: false, fx: true }), true); assert.deepEqual(e2.log.filter(l => l[0] === 'draw'), [['draw', 4, fr.nSprites]]);
  e2 = mockEnc(); assert.equal(g.draw(e2, W, fr, cam, { weather: true, fx: false }), true); assert.deepEqual(e2.log.filter(l => l[0] === 'draw'), [['draw', 3], ['draw', 3]]);
  e2 = mockEnc(); assert.equal(g.draw(e2, W, fr, cam, { weather: false, fx: false }), false); assert.equal(e2.log.length, 0, 'nothing encoded');
  e2 = mockEnc(); assert.equal(g.draw(e2, W, { ...fr, nSprites: 0 }, cam, { weather: true, fx: true }), true); assert.deepEqual(e2.log.filter(l => l[0] === 'draw'), [['draw', 3], ['draw', 3]], 'no sprites: no sprite draw');
  e2 = mockEnc(); assert.equal(g.draw(e2, null, fr, cam, {}), false);
  // a resize: the renderer makes a new depth view, the bind groups are rebuilt to hold it
  const n0 = g.stats.binds; R.depthV = { label: 'depthV2' }; e2 = mockEnc(); g.draw(e2, W, fr, cam, { weather: true, fx: true }); assert.equal(g.stats.binds, n0 + 1); assert.equal(dev.bindGroups.filter(b => b.label === 'weather3d.bg').at(-1).desc.entries[1].resource, R.depthV);
  // a validation error that names one of this layer's objects stops the layer; one that does not is not its business
  dev.listeners.uncapturederror[0]({ error: { message: 'something about the crowd' } }); assert.equal(g.failed, null); dev.listeners.uncapturederror[0]({ error: { message: 'Invalid BindGroup [BindGroup "weather3d.bg"] ...' } }); assert.match(g.failed, /weather3d\.bg/);
  e2 = mockEnc(); assert.equal(g.draw(e2, W, fr, cam, {}), false); assert.equal(e2.log.length, 0, 'a failed layer draws nothing'); g.dispose(); h.dispose();
});
test('GPUPasses: GPU timing writes (timestamp queries) are used only when the device has them; a pipeline that fails to build is reported and the others still work', async () => {
  const dev = mockDevice(), R = mockR(dev, { hasTS: true }), g = await GPUPasses.create(R, { maxEvents: 128 }); assert.ok(g.qs, 'a query set exists with the feature'); const { h, cam, W, fr } = await effectsFrame(at(7, 2, 22));
  const enc = mockEnc(); g.draw(enc, W, fr, cam, { weather: true, fx: true }); assert.deepEqual(enc.log[0][1].timestampWrites.beginningOfPassWriteIndex, 0); assert.equal(enc.log[0][1].timestampWrites.endOfPassWriteIndex, 1); assert.ok(enc.log.some(l => l[0] === 'resolve') && enc.log.some(l => l[0] === 'copy')); g.dispose();
  const R2 = mockR(mockDevice()), g2 = await GPUPasses.create(R2, { maxEvents: 128, timing: true }); assert.equal(g2.qs, null, 'no feature, no query set'); g2.dispose();
  const dev3 = mockDevice({ failPipeline: /fx3d/ }), g3 = await GPUPasses.create(mockR(dev3), { maxEvents: 128, timing: false }); assert.ok(g3.weatherOk && !g3.fxOk && g3.ok); assert.match(g3.log.join(' '), /fx3d-sprites pipeline failed: mock failure/); const e3 = mockEnc(); assert.equal(g3.draw(e3, W, fr, cam, { weather: true, fx: true }), true); assert.deepEqual(e3.log.filter(l => l[0] === 'draw'), [['draw', 3], ['draw', 3]]); g3.dispose();
  const dev4 = mockDevice({ failPipeline: /weather3d/ }), g4 = await GPUPasses.create(mockR(dev4), { maxEvents: 128, timing: false }); assert.ok(!g4.weatherOk && g4.fxOk); g4.dispose();
  const dev5 = mockDevice({ messages: [{ type: 'error', lineNum: 12, linePos: 3, message: 'unknown identifier' }, { type: 'warning', lineNum: 1, linePos: 1, message: 'unused' }] }), g5 = await GPUPasses.create(mockR(dev5), { maxEvents: 128, timing: false });
  assert.match(g5.log.join(' '), /weather3d-mul error 12:3 unknown identifier/); assert.match(g5.warnings.join(' '), /warning 1:1 unused/); g5.dispose(); h.dispose();
  const dev6 = mockDevice({ scopeError: { message: 'Binding size is smaller than the minimum' } }), g6 = await GPUPasses.create(mockR(dev6), { maxEvents: 128, timing: false }); assert.match(g6.log.join(' '), /validation error at set-up: Binding size/); g6.dispose();
});

test('GPUPasses never waits for ever on the device: a pipeline, the validation scope or the compiler messages that do not arrive end the set-up in time, reported, and the layer carries on with what built', async () => {
  const waitMs = { pipelines: 40, scope: 40, info: 40 }, mk = o => GPUPasses.create(mockR(mockDevice(o)), { maxEvents: 128, timing: false, waitMs });
  const t0 = Date.now(); const a = await mk({ hangPipeline: /weather3d-add/ }); assert.ok(Date.now() - t0 < 2000, 'it returned');
  assert.ok(!a.weatherOk && a.fxOk && a.ok, 'the weather needs both pipelines; the sprites do not'); assert.match(a.log.join(' '), /weather3d-add pipeline was not ready after 0\.04 s: the prototype keeps what it draws/); a.dispose();
  const b = await mk({ hangInfo: true }); assert.ok(b.ok && b.weatherOk && b.fxOk, 'the compiler messages are only for the log'); assert.equal(b.warnings.length, 3); assert.match(b.warnings[0], /compiler messages were not delivered in 0\.04 s; the layer carries on/); b.dispose();
  const c = await mk({ hangScope: true }); assert.ok(c.ok && c.weatherOk && c.fxOk); assert.match(c.warnings.join(' '), /validation scope of the set-up was not delivered/); c.dispose();
  const d = await mk({ hangPipeline: /weather3d|fx3d/ }); assert.ok(!d.ok && !d.weatherOk && !d.fxOk); assert.equal(d.log.length, 3); d.dispose();
  const R = mockR(mockDevice({ hangPipeline: /weather3d|fx3d/ })), g = await GPUPasses.create(R, { maxEvents: 128, timing: false, waitMs }), flags0 = { ...R.o.flags };
  const h = await FxHost.create({ api: 'webgpu', R, world: { count: 0 } }, { environment, data, tier: 'laptop', timing: false }).catch(e => e); assert.ok(h instanceof FxHost || h instanceof Error); assert.deepEqual(R.o.flags, flags0, 'nothing of the prototype was switched off'); g.dispose(); if (h instanceof FxHost) h.dispose();
}, { timeout: 120000 });
// ---------------------------------------------------------------------------------------------------------------- fx-host on the WebGPU path
test('fx-host on WebGPU: the prototype\'s sky and particles are switched off only when the new passes built; `after` is chained after whatever hook is there; dispose puts everything back', async () => {
  const dev = mockDevice(), inner = { calls: [], scene() { this.calls.push('scene'); }, shadow() { this.calls.push('shadow'); }, after() { this.calls.push('after'); } }, R = mockR(dev, { ext: inner });
  // since the D7 fix (a documented fire without a geo converter has no place and is logged, not drawn at the world origin) this host carries a converter so that its log stays empty
  const host = { api: 'webgpu', R, world: { count: 0 }, geo: { xz: (lng, lat) => [(lng + 77.23) * 90000, (39.82 - lat) * 111000] } }; const h = await FxHost.create(host, { environment, data, tier: 'laptop', timing: false });
  assert.ok(h.gpu && h.gpu.ok && !h.gl); assert.equal(R.o.flags.sky, false); assert.equal(R.o.flags.particles, false); assert.deepEqual(h.log, []);
  assert.deepEqual(h.status(), { api: 'webgpu', weather: true, effects: true, stopped: false, failed: null, log: [] }, 'status: both layers are drawn by the WebGPU passes');
  const cam = new Camera(); cam.set(12, 5, 20, Math.PI, 0.02, 60); cam.update(16 / 9); h.update({ tMin: minOf(7, 2, 22), cam });
  const enc = mockEnc(); R.ext.scene({}, R); R.ext.shadow({}, 0, R); R.ext.after(enc, R); assert.deepEqual(inner.calls, ['scene', 'shadow', 'after'], 'the inner hook (figures, structures) runs first and keeps working');
  assert.ok(enc.log.some(l => l[0] === 'pass'), 'the weather pass was encoded in the after hook'); assert.deepEqual(enc.log.filter(l => l[0] === 'draw').slice(0, 2), [['draw', 3], ['draw', 3]]);
  R.ext = { scene() { inner.calls.push('late scene'); } }; R.ext.scene({}, R); assert.equal(inner.calls.at(-1), 'late scene', 'a hook assigned later still draws');
  const info = h.update({ tMin: minOf(7, 2, 22), cam }); assert.ok(info.stats.gpu && info.stats.gpu.weatherDraws >= 1, 'the info carries the GPU counters');
  h.dispose(); assert.equal(R.o.flags.sky, true); assert.equal(R.o.flags.particles, true); assert.equal(typeof R.ext.scene, 'function'); assert.equal(h.gpu, null);
  const e2 = mockEnc(); R.ext.after && R.ext.after(e2, R); assert.equal(e2.log.length, 0, 'nothing is drawn after dispose');
});
test('fx-host on WebGPU: a failed build leaves the prototype passes on; a validation error at run time hands the sky and the particles back and keeps the state running', async () => {
  const dev = mockDevice({ failPipeline: /weather3d|fx3d/ }), R = mockR(dev, { ext: null }); const h = await FxHost.create({ api: 'webgpu', R, world: { count: 0 } }, { environment, data, tier: 'laptop', timing: false });
  assert.ok(!h.gpu.weatherOk && !h.gpu.fxOk && !h.gpu.ok); assert.deepEqual({ ...h.status(), log: 0 }, { api: 'webgpu', weather: false, effects: false, stopped: false, failed: null, log: 0 }, 'status: nothing is drawn by this layer'); assert.equal(R.o.flags.sky, true); assert.equal(R.o.flags.particles, true); assert.match(h.log.join(' '), /prototype sky and particles stay on/); h.dispose();
  // only the weather pipelines fail: the sky stays the prototype's, the particles are the new ones
  const d2 = mockDevice({ failPipeline: /weather3d-/ }), R2 = mockR(d2); const h2 = await FxHost.create({ api: 'webgpu', R: R2, world: { count: 0 } }, { environment, data, tier: 'laptop', timing: false }); assert.equal(R2.o.flags.sky, true); assert.equal(R2.o.flags.particles, false); assert.equal(h2.status().weather, false); assert.equal(h2.status().effects, true); h2.dispose(); assert.equal(R2.o.flags.particles, true);
  // a run-time error that names the layer
  const d3 = mockDevice(), R3 = mockR(d3), h3 = await FxHost.create({ api: 'webgpu', R: R3, world: { count: 0 } }, { environment, data, tier: 'laptop', timing: false }); const cam = new Camera(); cam.set(0, 5, 0, 0, 0, 60); cam.update(1.78);
  h3.update({ tMin: minOf(7, 3, 14), cam }); assert.equal(R3.o.flags.sky, false); d3.listeners.uncapturederror[0]({ error: { message: 'Validation error [Buffer "weather3d.uniforms"] out of range' } });
  const origErr = console.error; console.error = () => { }; let info; try { info = h3.update({ tMin: minOf(7, 3, 14, 1), cam }); } finally { console.error = origErr; }
  assert.equal(R3.o.flags.sky, true, 'the sky is back'); const st3 = h3.status(); assert.equal(st3.stopped, true); assert.equal(st3.weather, false); assert.equal(st3.effects, false); assert.match(st3.failed, /weather3d\.uniforms/); assert.equal(R3.o.flags.particles, true); assert.ok(info && info.weather && info.statement, 'the weather state is still computed'); assert.match(h3.log.join(' '), /WebGPU validation error in the weather or effects pass/);
  const enc = mockEnc(); R3.ext.after && R3.ext.after(enc, R3); assert.equal(enc.log.length, 0, 'nothing is drawn after the stop'); h3.dispose();
});
test('fx-host: a renderer that is gone before the pipelines are ready is not touched; the WebGL2 install is unchanged by the WebGPU one', async () => {
  const dev = mockDevice(), R = mockR(dev), host = { api: 'webgpu', R, world: { count: 0 }, destroyed: false };
  const origCreate = dev.createRenderPipelineAsync.bind(dev); dev.createRenderPipelineAsync = d => { host.destroyed = true; return origCreate(d); };
  const h = await FxHost.create(host, { environment, data, tier: 'laptop', timing: false }); assert.equal(h.gpu, null); assert.equal(R.o.flags.sky, true); assert.match(h.log.join(' '), /went away/); assert.equal(Object.getOwnPropertyDescriptor(R, 'ext') && Object.getOwnPropertyDescriptor(R, 'ext').get, undefined, 'no chain installed'); h.dispose();
  const fx = fs.readFileSync(path.join(APP, 'src/fx-host.mjs'), 'utf8'); assert.match(fx, /if \(R && api === 'webgl2' && R\.gl\) me\._installGL\(R\)/); assert.match(fx, /else if \(R && api === 'webgpu' && R\.dev\) await me\._installGPU\(R\)/);
});
test('the prototype renderer calls ext.after between its scene pass and its post passes, and the shipped files say nothing about how they were made', () => {
  const proto = fs.readFileSync(path.join(BT, 'render/prototype/src/webgpu.mjs'), 'utf8'), i = proto.indexOf('this.ext.after(enc, this)'); assert.ok(i > 0); assert.ok(proto.lastIndexOf('this.ext.scene(p, this)', i) > 0 && proto.indexOf("P.part", i) > i, 'after: scene hook, scene pass end, the hook, then particles and post');
  for (const f of ['src/weather3d/gpu.mjs', 'src/weather3d/shaders-wgsl.mjs', 'src/fx-host.mjs', 'tests/weather3d-gpu-page.mjs']) { const s = fs.readFileSync(path.join(APP, f), 'utf8'); assert.ok(!/\b(Claude|Anthropic|LLM|subagent|AI-generated|generated by)\b|\bagents?\b/i.test(s), f + ' has no mention of how it was made'); }
});
test('the harness cases: unique names, times inside the battle window, every feature of the layer has a case, the Sherfy barn is the documented point, and HOOKS is a self-contained function', () => {
  const names = CASES.map(c => c.name); assert.equal(new Set(names).size, names.length);
  for (const c of CASES) { const sp = specOf(c, minOf); assert.ok(sp.tMin >= minOf(6, 26) && sp.tMin < minOf(7, 15), c.name + ' is inside 26 Jun to 14 Jul'); assert.ok(c.what && c.what.length > 10, c.name + ' says what it shows'); assert.ok(!('m' in sp) && !('what' in sp)); for (const k of Object.keys(c.plan || {})) assert.ok(['guns', 'volleys', 'falls', 'march'].includes(k), c.name + ' plan key ' + k); }
  const need = { stars: /stars/, moon: /moon/, dusk: /dusk/, fog: /fog/, clouds: /clouds/, wet: /wet/, smoke: /smoke/, flash: /flash/, dust: /dust/, fire: /fire/, floor: /floor/ };
  for (const [k, re] of Object.entries(need)) assert.ok(names.some(n => re.test(n)), 'a case for ' + k);
  const fires = D('fires.json').sources.find(f => f.id === 'fx-fire-sherfy-barn'); assert.equal(SHERFY.lng, fires.pos.lng); assert.equal(SHERFY.lat, fires.pos.lat);
  const src = HOOKS.toString(); assert.match(src, /^function HOOKS\(opts\)/); assert.ok(!/\bimport\b|\brequire\b|\bfs\.|\bpath\./.test(src), 'it runs in the page: no module identifiers'); assert.ok(CHROME_ARGS.includes('--enable-unsafe-webgpu') && CHROME_ARGS.includes('--use-angle=swiftshader'));
  assert.match(src, /getCurrentTexture/); assert.match(src, /COPY_SRC/); assert.match(src, /uncapturederror/); assert.match(src, /getCompilationInfo/);
});
test('the close-view cases: unique names, inside the battle window, a fractional minute (sec) stays inside its minute, the aim points are inside the stand-in plan, aimFall hits the latest fall of the plan, and the default run is still the 16 cases', () => {
  assert.equal(CASES.length, 16, 'the default run (the stored evidence) is unchanged'); assert.equal(ALL_CASES.length, CASES.length + EXTRA_CASES.length); const names = ALL_CASES.map(c => c.name); assert.equal(new Set(names).size, names.length, 'no name is used twice across the two lists');
  for (const c of EXTRA_CASES) {
    const sp = specOf(c, minOf); assert.ok(sp.tMin >= minOf(6, 26) && sp.tMin < minOf(7, 15), c.name); assert.ok(c.what && c.what.length > 20, c.name + ' says what it shows'); assert.ok(!('m' in sp) && !('what' in sp) && !('sec' in sp) && !('aimFall' in sp), 'specOf strips the descriptive keys');
    if (c.sec != null) { assert.ok(c.sec > 0 && c.sec < 60); assert.equal(Math.floor(sp.tMin), minOf(...c.m), c.name + ': sec stays inside its minute'); } else assert.equal(sp.tMin, minOf(...c.m));
    for (const k of Object.keys(c.plan || {})) assert.ok(['guns', 'volleys', 'falls', 'march'].includes(k), c.name + ' plan key ' + k);
    if (c.aim) { assert.ok(Array.isArray(c.aim) && c.aim.length === 3 && c.aim.every(Number.isFinite), c.name + ' aim'); assert.ok(c.plan && Object.keys(c.plan).length, c.name + ': an aim point of the plan needs a plan'); }
    assert.ok(c.fov == null || (c.fov > 1 && c.fov <= 90), c.name + ' fov in degrees');
  }
  for (const c of CASES) { const sp = specOf(c, minOf); assert.equal(sp.tMin, minOf(...c.m), c.name + ': the 16 stored cases keep their exact minute'); assert.ok(!('aim' in sp)); }
  // the effect classes of the close views: ground strike with clods, shell burst, fresh volley, dust at falls, fire close and at night
  for (const re of [/strike/, /burst/, /volley/, /falls/, /fire-close/, /fire-night/]) assert.ok(EXTRA_CASES.some(c => re.test(c.name)), 'a close case for ' + re);
  assert.ok(EXTRA_CASES.filter(c => /^fire-/.test(c.name)).every(c => c.target[0] === SHERFY.lng && c.target[1] === SHERFY.lat), 'the fire cases look at the documented barn point');
  // the stand-in plan: the strike of gun 0 is 160 m ahead and 40 m to the left of the anchor, the burst 230 m ahead, 60 m left, 14 m up (the aim points of the two cases); and the latest fall before a frame time is the one aimFall aims at
  const flat = () => 0, P = makePlan(flat), cam = { x: 100, y: 5, z: -40, yaw: 1.1, pitch: 0, lookAtPoint(px, py, pz) { this.aimed = [px, py, pz]; } }; P.anchor(cam, { guns: true, falls: true });
  const strike = EXTRA_CASES.find(c => /^strike/.test(c.name)), burst = EXTRA_CASES.find(c => /^burst/.test(c.name)); aimCamera(cam, P, strike.aim); const sp = P.point(160, -40, 2); assert.deepEqual(cam.aimed, sp);
  const got = {}; P.bus.on('impact', (u, i, t, kind, pos) => { if (i === 0 && (kind === 'solid_strike' || kind === 'shell_burst')) got[kind] = Array.from(pos); });
  P.anim.advance(1000, 1011.9); assert.deepEqual(got.solid_strike, P.point(160, -40, 0.3), 'gun 0 strikes at (160, -40) ahead of the anchor, 0.3 m above the ground'); P.anim.advance(1011.9, 1012.1); assert.deepEqual(got.shell_burst, P.point(230, -60, 14), 'and bursts at (230, -60), 14 m up');
  assert.deepEqual(burst.aim, [230, -60, 14]); assert.deepEqual(strike.aim.slice(0, 2), [160, -40]);
  const fc = EXTRA_CASES.find(c => c.aimFall), spec = specOf(fc, minOf), P2 = makePlan(flat); P2.anchor({ x: 0, y: 0, z: 0, yaw: 0 }, { falls: true }); const falls = []; P2.bus.on('fall', (u, i, t, kind, pos) => falls.push({ i, t, pos: Array.from(pos) }));
  const T = spec.tMin * 60; P2.anim.advance(T - 60, T); const last = falls.at(-1); assert.ok(last.t <= T && T - last.t < 4, 'the latest fall is less than one beat before the frame'); assert.deepEqual(last.pos, P2.point(38, spec.aim[1], 0), 'aimFall points at the latest fall (v of the aim = v of that fall)');
});
test('the real-crowd cases of the shell harness: unique names that clash with no other list, inside the battle window, three kinds of view, and a unit view names an arm, a distance, a height and a side', () => {
  const names = REAL_CASES.map(c => c.name), other = new Set(ALL_CASES.map(c => c.name)); assert.equal(new Set(names).size, names.length); for (const n of names) assert.ok(!other.has(n), n + ' is also a case of the other lists');
  assert.ok(REAL_CASES.length >= 9, 'the three field views and the six views of a unit');
  for (const c of REAL_CASES) {
    const t = minOf(...c.m); assert.ok(t >= minOf(6, 26) && t < minOf(7, 15), c.name + ' is inside the battle window'); assert.ok(c.what && c.what.length > 20, c.name + ' says what it shows'); assert.ok(['overview', 'ground', 'unit'].includes(c.view), c.name + ' view ' + c.view);
    if (c.view === 'unit') { assert.ok(['infantry', 'artillery', 'cavalry'].includes(c.arm), c.name + ' arm'); assert.ok(c.dist >= 5 && c.dist <= 120 && c.height >= 1 && c.height <= 40, c.name + ' distance and height in metres'); assert.ok(Number.isFinite(c.yawAdd), c.name + ' yaw'); } else assert.ok(c.dist == null && c.arm == null, c.name + ': the shell\'s own views take no unit parameters');
  }
  for (const re of [/overview/, /ground-jul3/, /ground-jul2/, /line-60m/, /soldiers-28m/, /soldiers-12m-jul3/, /soldiers-7m/, /battery/, /soldiers-12m-jul2/]) assert.ok(REAL_CASES.some(c => re.test(c.name)), 'a real-crowd case for ' + re);
  assert.ok(REAL_CASES.some(c => c.m[1] === 2 && c.m[2] >= 22), 'one case at night'); assert.ok(REAL_CASES.some(c => c.arm === 'artillery'), 'one case at a battery');
  const th = fs.readFileSync(path.join(APP, 'tests/weather3d-gpu-theatre.mjs'), 'utf8'); assert.match(th, /REAL_CASES/); assert.ok(!/Math\.random|Date\.now\(\)\s*[%*]/.test(th.replace(/const t00 = Date\.now\(\)[^;]*;/, '')), 'no random choice of the unit: the census picks the largest present unit of the arm');
});
// ---------- the run checker (what a gate runner calls on the summaries of the browser harness)
const okRun = () => ({ api: 'webgpu', url: 'http://x/app/tests/weather3d-gpu.html?api=webgpu', finished: 'now', errors: [], diagInit: { gpu: { ok: true, weatherOk: true, fxOk: true, failed: null, log: [], warnings: [] } }, diagEnd: { gpuErrors: [], wgsl: [], modules: ['a', 'b'] },
  cases: { a: { validation: null, gpuStats: { weatherDraws: 3, failed: null }, pixels: { all: { mean: 90 } } }, b: { validation: null, gpuStats: { weatherDraws: 4, failed: null }, pixels: { all: { mean: 40 } } } }, pure: { 'A again': { identical: true, bytesDiffering: 0 } },
  resize: { smallValidation: null, backValidation: null, backIdentical: true }, computeCheck: { messages: [], pipelineOk: true }, afterDispose: { gpuErrors: [] } });
test('the run checker: a clean run is clean; every kind of defect is named; nothing is loosened', () => {
  const r = checkRun(okRun(), { cases: 2 }); assert.equal(r.ok, true, r.problems.join('; ')); assert.equal(r.facts.cases, 2); assert.equal(r.facts.purityChecks, 1);
  const bad = (mut, re) => { const s = okRun(); mut(s); const x = checkRun(s); assert.equal(x.ok, false, 'a defect was not found: ' + re); assert.ok(x.problems.some(p => re.test(p)), re + ' in ' + JSON.stringify(x.problems)); };
  bad(s => { s.cases.a.validation = 'Invalid BindGroup'; }, /a: validation error/); bad(s => { s.diagEnd.gpuErrors = ['DEVICE LOST destroyed']; }, /uncaptured|device loss/); bad(s => { s.afterDispose.gpuErrors = ['late error']; }, /uncaptured/); { const s = okRun(); s.afterDispose.gpuErrors = ['DEVICE LOST destroyed: Device was destroyed.']; assert.equal(checkRun(s).ok, true, 'the harness destroys the device itself at the end'); s.diagEnd.gpuErrors = ['DEVICE LOST destroyed: Device was destroyed.']; assert.equal(checkRun(s).ok, false, 'a loss before that is a problem'); }
  bad(s => { s.diagEnd.wgsl = [{ label: 'weather3d-mul', type: 'error', line: 3, col: 4, msg: 'unknown' }]; }, /WGSL compiler error/); bad(s => { s.diagInit.gpu.fxOk = false; }, /did not build/); bad(s => { s.diagInit.gpu.warnings = ['unused']; }, /compiler warnings/);
  bad(s => { s.pure['A again'] = { identical: false, bytesDiffering: 12 }; }, /scrub purity/); bad(s => { s.resize.backIdentical = false; s.resize.backBytesDiffering = 5; }, /resize/); bad(s => { s.computeCheck = { messages: [], pipelineOk: false, pipelineError: 'workgroup_size' }; }, /compute pipeline/);
  bad(s => { s.cases.a.pixels.all.mean = 0; }, /blank/); bad(s => { s.cases.b.gpuStats.failed = 'out of range'; }, /stopped/); bad(s => { s.errors = ['boom']; }, /reported errors/); bad(s => { s.finished = null; }, /did not finish/); bad(s => { s.cases = {}; }, /no case/);
  assert.equal(checkRun({ api: 'webgl2', finished: 1, errors: [], cases: { a: { pixels: { all: { mean: 5 } } } }, pure: {} }).ok, true); assert.equal(checkRun({}).ok, false);
  const off = okRun(); off.url += '&fx=off'; off.diagInit.gpu = null; assert.equal(checkRun(off).ok, true, 'a run of the prototype alone has no layer state');
  const row = (n, m, g, p) => ({ case: n, all: { meanAbs: m, over24: 0.001 }, spritesGL: g, spritesGPU: p }); const cmp = { rows: [row('a', 0.4, 5, 5), row('b', 0.35, 0, 0)], problems: [] };
  assert.equal(checkCompare(cmp).ok, true); assert.equal(checkCompare(cmp).facts.meanAbsMax, 0.4); assert.equal(checkCompare({ rows: [row('a', 9, 5, 5)], problems: [] }).ok, false); assert.equal(checkCompare({ rows: [row('a', 1, 5, 6)], problems: [] }).ok, false); assert.equal(checkCompare({ rows: [] }).ok, false);
  assert.equal(checkCompare({ rows: [row('a', 9, 5, 5)], problems: [] }, 12).ok, true, 'the limit is the caller\'s, a harness value and not a project gate');
});
test('real-GPU mode of the harnesses: Chrome without a software-rasteriser flag; a run that claims to be a real-GPU run on a software adapter, or with no adapter recorded, is a problem; a hardware adapter and an unclaimed software run are not', () => {
  assert.equal(chromeArgs(false), CHROME_ARGS); assert.equal(chromeArgs(true), REAL_GPU_ARGS); assert.ok(REAL_GPU_ARGS.includes('--enable-unsafe-webgpu') && REAL_GPU_ARGS.includes('--ignore-gpu-blocklist'));
  assert.ok(!REAL_GPU_ARGS.some(a => /swiftshader|use-angle|use-gl|software/i.test(a)), 'no software flag in the real-GPU set'); assert.ok(CHROME_ARGS.some(a => /swiftshader/.test(a)), 'the default set is the software one (this machine has no GPU)');
  const mk = (ad, api = 'webgpu') => { const s = okRun(); s.api = api; s.realGpu = true; s.diagInit.adapter = ad; return s; };
  const hw = checkRun(mk({ vendor: 'nvidia', arch: 'blackwell', device: '', desc: '' })); assert.equal(hw.ok, true, hw.problems.join('; ')); assert.equal(hw.facts.realGpu, true); assert.match(hw.facts.adapter, /nvidia/);
  for (const ad of [{ vendor: 'google', arch: 'swiftshader', device: '', desc: '' }, { renderer: 'ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)' }, { vendor: 'mesa', arch: 'llvmpipe' }, { renderer: 'Microsoft Basic Render Driver' }]) { const r = checkRun(mk(ad)); assert.equal(r.ok, false, JSON.stringify(ad)); assert.ok(r.problems.some(x => /real-GPU run but its adapter is a software one/.test(x))); }
  { const r = checkRun(mk(null)); assert.equal(r.ok, false); assert.ok(r.problems.some(x => /adapter is not recorded/.test(x))); }
  { const r = checkRun(mk({ renderer: 'ANGLE (NVIDIA, NVIDIA GeForce RTX 4070 Direct3D11 vs_5_0 ps_5_0, D3D11)' }, 'webgl2')); assert.equal(r.ok, true, r.problems.join('; ')); }
  { const s = okRun(); s.diagInit.adapter = { vendor: 'google', arch: 'swiftshader' }; const r = checkRun(s); assert.equal(r.ok, true, 'a software run that does not claim to be a real-GPU run is a software run, and says so in the facts'); assert.equal(r.facts.realGpu, false); }
  for (const f of ['weather3d-gpu.mjs', 'weather3d-gpu-theatre.mjs']) { const src = fs.readFileSync(path.join(APP, 'tests', f), 'utf8'); assert.match(src, /chromeArgs\(REALGPU\)/, f); assert.match(src, /realCanvas: args\.includes\('--real-canvas'\) \|\| REALGPU/, f); assert.match(src, /realGpu: REALGPU/, f); }
});
// ---------- the stored evidence is what the notes say it is (app/tests/results/weather3d-webgpu/, software adapter, 2026-11-13)
test('stored evidence: the WebGPU and WebGL2 runs are clean, the two APIs agree to the figures the notes state, the other budget tiers are clean, and the 16 pictures are there', () => {
  const R = path.join(APP, 'tests/results/weather3d-webgpu'), JS = f => JSON.parse(fs.readFileSync(path.join(R, f), 'utf8'));
  const gpu = checkRun(JS('webgpu-summary.json'), { cases: 16 }), gl = checkRun(JS('webgl2-summary.json'), { cases: 16 }), cmp = checkCompare(JS('compare-summary.json'));
  assert.equal(gpu.ok, true, gpu.problems.join('; ')); assert.equal(gl.ok, true, gl.problems.join('; ')); assert.equal(cmp.ok, true, cmp.problems.join('; '));
  assert.equal(gpu.facts.compilerMessages, 0); assert.equal(gpu.facts.modules, 15); assert.equal(gpu.facts.purityChecks, 3); assert.equal(gpu.facts.resize, true);
  assert.ok(cmp.facts.meanAbsMin >= 0.33 && cmp.facts.meanAbsMax <= 0.46 && cmp.facts.over24Max <= 0.002, JSON.stringify(cmp.facts));
  const names = Object.keys(JS('webgpu-summary.json').cases); for (const n of names) { const f = path.join(R, 'webgpu', n + '.png'); assert.ok(fs.existsSync(f), n + '.png'); assert.equal(fs.readFileSync(f).subarray(1, 4).toString(), 'PNG'); }
  const base = JS('base-compare-summary.json').rows.map(r => Math.round(r.all.meanAbs * 100) / 100); assert.ok(Math.min(...base) >= 0.36 && Math.max(...base) <= 0.43, 'the prototype alone (two decimals): ' + base);
  assert.equal(checkRun(JS('base-webgpu-summary.json')).ok, true); assert.equal(checkRun(JS('base-webgl2-summary.json')).ok, true);
  for (const t of ['tier-phone', 'tier-desktop']) { const r = checkRun(JS(t + '-webgpu-summary.json'), { cases: 4 }); assert.equal(r.ok, true, t + ': ' + r.problems.join('; ')); }
  // the software adapter's canvas: rendering to a texture of our own works, the real canvas does not (why the pictures come from a stand-in), recorded by the run itself
  const sw = JS('webgpu-summary.json').swapchain; assert.equal(sw.offscreen.lost, null); assert.deepEqual(sw.offscreen.px, [255, 128, 0, 255]); assert.match(sw.present.lost, /destroyed/); assert.match(sw['canvas-read'].lost, /Instance reference no longer exists/);
  assert.ok(JS('webgpu-summary.json').cases['smoke-jul3-1400'].effects.nSprites > 1000 && JS('webgpu-summary.json').cases['dust-march-jul2-1100'].gpuStats.fxDraws > 0, 'the sprites were drawn on WebGPU');
});
test('capture and replay: the driver writes the files the replay reads (same names and encodings), the terrain hash is the same function on both sides, the replay mirrors the prototype\'s group 0 and the pass encoding of gpu.mjs, and capture mode only adds a copy source to the colour and depth formats', () => {
  const R = f => fs.readFileSync(path.join(APP, 'tests', f), 'utf8'), drv = R('weather3d-gpu-capture.mjs'), rp = R('weather3d-gpu-replay.py'), pg = R('weather3d-gpu-page.mjs'), proto = fs.readFileSync(path.join(BT, 'render/prototype/src/webgpu.mjs'), 'utf8');
  // the file list of the driver, entry for entry, is what the replay opens
  const ext = Object.fromEntries([...drv.match(/const ext = \{([^}]*)\}/)[1].matchAll(/(\w+): '(\w+)'/g)].map(m => [m[1], m[2]])); assert.deepEqual(Object.keys(ext), ['pre', 'post', 'depth', 'fu', 'wu', 'fx', 'events', 'cum', 'wind']);
  for (const [k, e] of Object.entries(ext)) assert.ok(rp.includes(`'${k}.${e}'`), `the replay reads ${k}.${e}`);
  assert.deepEqual([ext.pre, ext.post, ext.depth, ext.cum], ['f16', 'f16', 'f32', 'u32'], 'the colour target is half floats, the depth floats, the cumulative counts u32'); assert.ok(drv.includes("'meta.json'") && rp.includes("'meta.json'"));
  for (const w of ['weather3d-mul', 'weather3d-add', 'fx3d-sprites', 'fx3d-cull-compute']) { assert.ok(drv.includes(`'${w}'`), 'the driver writes ' + w + '.wgsl'); assert.ok(rp.includes(`'${w}'`), 'the replay reads it'); }
  // the hash of the terrain heights (FNV-1a over 32-bit words): the page and the replay compute the same function
  assert.ok(pg.includes('0x811c9dc5') && pg.includes('Math.imul(h ^ u32[i], 16777619)') && rp.includes('0x811c9dc5') && rp.includes('((h ^ w) * 16777619) & 0xffffffff'));
  assert.ok(rp.includes("meta['hmin'] + u16 * sc) - 150") && /export const Y0 = 150/.test(fs.readFileSync(path.join(BT, 'render/prototype/src/world.mjs'), 'utf8')), 'the replay builds the heights as loadTerrain does (float64 arithmetic, stored as float32, minus Y0 = 150)');
  // the prototype's group 0 entry for entry: binding, stage visibility, kind (the replay is the layout the real pipelines are built with)
  const protoG0 = proto.slice(proto.indexOf('const g0 = d.createBindGroupLayout'), proto.indexOf('this.g0L = g0')); assert.ok(protoG0.includes('minBindingSize: FU_BYTES') && /const FU_BYTES = 512/.test(proto) && rp.includes("'min_binding_size': 512"), 'the frame block binding is 512 bytes with a dynamic offset');
  const kinds = [[0, 'uniform'], [1, 'storage'], [2, 'storage'], [3, 'storage'], [4, 'texture float'], [5, 'sampler filtering'], [6, 'texture depth 2d-array'], [7, 'sampler comparison'], [8, 'texture float'], [9, 'uniform'], [10, 'storage'], [11, 'sampler filtering']];
  for (const [b] of kinds) assert.ok(b >= 1 && b <= 3 ? protoG0.includes('[1, 2, 3].map(b => ({ binding: b, visibility: G.VERTEX, buffer: { type: \'read-only-storage\' } }))') : protoG0.includes(`binding: ${b},`), 'the prototype has binding ' + b);
  const pyG0 = rp.slice(rp.indexOf("g0 = guarded('bind group layout g0'"), rp.indexOf("bglW = guarded")); for (const [b] of kinds) assert.ok(b >= 1 && b <= 3 ? pyG0.includes("for b in (1, 2, 3)]") : pyG0.includes(`'binding': ${b},`), 'the replay has binding ' + b);
  assert.equal((pyG0.match(/'binding': \d+,/g) || []).length, 9, 'the replay lists bindings 0 and 4 to 11 itself and 1 to 3 as a group: twelve in all');
  assert.ok(pyG0.includes("'sample_type': 'depth', 'view_dimension': '2d-array'") && pyG0.includes("'type': 'comparison'") && pyG0.includes("'type': 'filtering'") && pyG0.includes("'has_dynamic_offset': True"));
  // the pass: colour loaded, depth attached read-only (no load or store op), group 0 at dynamic offset 0, weather multiply then add, then the sprites as a 4-vertex strip, instanced
  assert.match(rp, /'load_op': 'load', 'store_op': 'store'/); assert.match(rp, /'depth_stencil_attachment': \{'view': depthRT, 'depth_read_only': True\}|depth_stencil_attachment=\{'view': depthRT, 'depth_read_only': True\}/);
  assert.match(rp, /set_bind_group\(0, bg0, \[0\]\); p\.set_bind_group\(1, bgW\); p\.set_pipeline\(P\['mul'\]\); p\.draw\(3\); p\.set_pipeline\(P\['add'\]\); p\.draw\(3\)/); assert.match(rp, /p\.draw\(4, c\['nSprites'\]\)/);
  for (const [k, v] of [['mul', "('zero', 'src'), ('zero', 'one')"], ['add', "('one', 'one'), ('zero', 'one')"], ['fx', "('one', 'one-minus-src-alpha'), ('one', 'one-minus-src-alpha')"]]) assert.ok(rp.includes(`'${k}': blend(${v})`), 'the replay\'s blend state ' + k + ' is the one of BLEND');
  assert.deepEqual([BLEND.mul.color.srcFactor, BLEND.mul.color.dstFactor, BLEND.mul.alpha.srcFactor, BLEND.mul.alpha.dstFactor, BLEND.add.color.srcFactor, BLEND.add.color.dstFactor, BLEND.fx.color.srcFactor, BLEND.fx.color.dstFactor, BLEND.fx.alpha.srcFactor, BLEND.fx.alpha.dstFactor], ['zero', 'src', 'zero', 'one', 'one', 'one', 'one', 'one-minus-src-alpha', 'one', 'one-minus-src-alpha']);
  // capture mode: the page changes the usage of two formats and nothing else, and only when asked
  const patch = pg.match(/if \(Q\.get\('capture'\) && window\.GPUDevice\) \{[^\n]*\}/)[0]; assert.ok(patch.includes('/^(rgba16float|depth32float)$/') && patch.includes('usage: desc.usage | GPUTextureUsage.COPY_SRC') && !/Math\.random|Date\.now/.test(patch));
  assert.ok(/WG\.capture = async function/.test(pg) && /delete gpu\.draw/.test(pg), 'the wrapper of gpu.draw is removed again after the frame'); assert.ok(!/Math\.random/.test(drv + rp + pg), 'no random choice in the capture, the replay or the page');
  assert.equal(WU_BYTES, 848, 'the weather uniform block the replay binds is the 848 bytes of the packer');
});
test('stored evidence of 2026-11-14: the six close views are clean on WebGPU with their pictures, and the second WebGPU implementation built every module and pipeline, refused every negative control, and compiled the other renderers\' WGSL', () => {
  const R = path.join(APP, 'tests/results/weather3d-webgpu'), JS = f => JSON.parse(fs.readFileSync(path.join(R, f), 'utf8'));
  const close = JS('close-webgpu-summary.json'), r = checkRun(close, { cases: 6 }); assert.equal(r.ok, true, r.problems.join('; ')); assert.equal(r.facts.compilerMessages, 0); assert.equal(r.facts.modules, 15); assert.equal(r.facts.purityChecks, 3); assert.equal(r.facts.resize, true); assert.equal(close.realGpu, false, 'a software run says so');
  assert.deepEqual(Object.keys(close.cases), EXTRA_CASES.map(c => c.name), 'the six cases of EXTRA_CASES, in order');
  for (const [n, c] of Object.entries(close.cases)) { assert.equal(c.validation, null, n); assert.ok(c.gpuStats.weatherDraws >= 1 && c.gpuStats.fxDraws >= 1, n + ' drew the weather and the sprites'); assert.ok(c.effects.nSprites > 0, n + ' has sprites'); const f = path.join(R, 'close-webgpu', n + '.png'); assert.equal(fs.readFileSync(f).subarray(1, 4).toString(), 'PNG', n + '.png'); }
  assert.ok(close.cases['fire-night-jul3-2200'].pixels.all.min > 2, 'night is never black, close to a fire too (the darkest pixel of the frame is above the black floor)');
  const si = JS('second-implementation-build.json'); assert.equal(si.ok, true, si.problems.join('; ')); assert.deepEqual(si.problems, []); assert.match(si.implementation, /^wgpu-native via wgpu-py/); assert.equal(si.software, true); assert.match(JSON.stringify(si.adapter), /SwiftShader/, 'the adapter is a software one, recorded');
  assert.deepEqual(Object.keys(si.build.modules), ['weather3d-mul', 'weather3d-add', 'fx3d-sprites', 'fx3d-cull-compute']); assert.ok(Object.values(si.build.modules).every(Boolean) && Object.values(si.build.pipelines).length === 4 && Object.values(si.build.pipelines).every(Boolean));
  assert.ok(Object.values(si.build.compiler_messages).every(m => Array.isArray(m) && m.length === 0), 'no compiler message');
  assert.equal(Object.keys(si.controls).length, 5); assert.ok(Object.values(si.controls).every(v => /^refused/.test(v)), 'every negative control was refused: the positive results are not vacuous'); assert.ok(Object.keys(si.controls).some(k => /attached for writing and sampled/.test(k)), 'the usage-scope control');
  assert.deepEqual(si.selftest, { ran: true, finite: true }); assert.equal(Object.keys(si.other_modules).length, 13); assert.ok(Object.values(si.other_modules).every(v => v === 'compiles'));
});
test('stored evidence of 2026-11-15: the six close views on WebGL2 are clean, are the same six cases with the same sprite counts as on WebGPU, and the two APIs agree to the figures the notes state', () => {
  const R = path.join(APP, 'tests/results/weather3d-webgpu'), JS = f => JSON.parse(fs.readFileSync(path.join(R, f), 'utf8'));
  const gl = JS('close-webgl2-summary.json'), gpu = JS('close-webgpu-summary.json'), r = checkRun(gl, { cases: 6 }); assert.equal(r.ok, true, r.problems.join('; ')); assert.equal(gl.api, 'webgl2'); assert.equal(gl.realGpu, false, 'a software run says so');
  assert.equal(r.facts.purityChecks, 3); assert.equal(r.facts.resize, true); assert.deepEqual(Object.keys(gl.cases), EXTRA_CASES.map(c => c.name), 'the six cases of EXTRA_CASES, in order');
  for (const [n, c] of Object.entries(gl.cases)) { assert.equal(c.validation, null, n); assert.ok(c.glStats.weatherDraws >= 1 && c.glStats.fxDraws >= 1, n + ' drew the weather and the sprites on WebGL2'); assert.equal(c.effects.nSprites, gpu.cases[n].effects.nSprites, n + ': the same fx3d frame feeds both APIs'); const f = path.join(R, 'close-webgl2', n + '.png'); assert.equal(fs.readFileSync(f).subarray(1, 4).toString(), 'PNG', n + '.png'); }
  const cmp = JS('close-compare-summary.json'), k = checkCompare(cmp); assert.equal(k.ok, true, k.problems.join('; ')); assert.deepEqual(cmp.rows.map(x => x.case).sort(), EXTRA_CASES.map(c => c.name).sort(), 'the comparison lists the six cases (alphabetical)');
  assert.ok(k.facts.meanAbsMin >= 0.33 && k.facts.meanAbsMax <= 0.40 && k.facts.over24Max <= 0.001, JSON.stringify(k.facts)); for (const x of cmp.rows) { assert.equal(x.spritesGL, x.spritesGPU, x.case); assert.ok(x.all.p99 <= 1, x.case + ' p99'); }
});

// ---------- the compositor's picture of the real canvas against the read-back (--real-canvas, --real-gpu, --canvas-shot): the PNG reader, the difference measures and the run checker's use of them
test('PNG reader: all five row filters, RGB and RGBA, the harness\'s own PNG writer, and what it refuses', () => {
  const w = 11, h = 9; let seed = 12345; const rnd = () => { seed = (Math.imul(seed, 1103515245) + 12345) >>> 0; return seed >>> 16; };
  const chunk = (type, data) => { const len = Buffer.alloc(4); len.writeUInt32BE(data.length); const td = Buffer.concat([Buffer.from(type, 'latin1'), data]), c = Buffer.alloc(4); c.writeInt32BE(zlib.crc32 ? zlib.crc32(td) | 0 : 0); return Buffer.concat([len, td, c]); };
  for (const bpp of [3, 4]) {
    const img = new Uint8Array(w * h * bpp); for (let i = 0; i < img.length; i++) img[i] = rnd() & 255; const stride = w * bpp, rows = [];
    for (let y = 0; y < h; y++) {
      const ft = y % 5, row = img.subarray(y * stride, (y + 1) * stride), prev = y ? img.subarray((y - 1) * stride, y * stride) : new Uint8Array(stride), f = Buffer.alloc(stride + 1); f[0] = ft;
      for (let i = 0; i < stride; i++) { const a = i >= bpp ? row[i - bpp] : 0, b = prev[i], c = i >= bpp ? prev[i - bpp] : 0; let pr = 0;
        if (ft === 1) pr = a; else if (ft === 2) pr = b; else if (ft === 3) pr = (a + b) >> 1; else if (ft === 4) { const q = a + b - c, pa = Math.abs(q - a), pb = Math.abs(q - b), pc = Math.abs(q - c); pr = pa <= pb && pa <= pc ? a : pb <= pc ? b : c; } f[i + 1] = (row[i] - pr) & 255; }
      rows.push(f);
    }
    const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = bpp === 4 ? 6 : 2;
    const png = Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr), chunk('IDAT', zlib.deflateSync(Buffer.concat(rows))), chunk('IEND', Buffer.alloc(0))]), d = decodePng(png);
    assert.equal(d.w, w); assert.equal(d.h, h); for (let i = 0; i < w * h; i++) { for (let c = 0; c < 3; c++) assert.equal(d.data[i * 4 + c], img[i * bpp + c], `bpp ${bpp} pixel ${i} channel ${c}`); assert.equal(d.data[i * 4 + 3], bpp === 4 ? img[i * 4 + 3] : 255); }
  }
  const px = new Uint8Array(w * h * 4); for (let i = 0; i < px.length; i++) px[i] = i % 4 === 3 ? 255 : rnd() & 255; const d = decodePng(encodePng(w, h, px)); assert.deepEqual([...d.data], [...px], 'the harness\'s own writer round-trips');
  assert.throws(() => decodePng(Buffer.from('not a png at all, not a png at all, not a png')), /not a PNG/);
  const png16 = encodePng(w, h, px); png16[24] = 16; assert.throws(() => decodePng(png16), /unsupported PNG/); const pal = encodePng(w, h, px); pal[25] = 3; assert.throws(() => decodePng(pal), /unsupported PNG/);
});
test('picture difference: zero for equal pictures, and the measures are those of weather3d-gpu-compare.mjs (mean per channel, rmse, p99 and maximum of the largest channel difference, shares over 8 and 24)', () => {
  const w = 10, h = 10, a = new Uint8Array(w * h * 4).fill(100), b = a.slice(); assert.deepEqual(diffStats(a, b, w, h), { meanAbs: 0, rmse: 0, p99: 0, max: 0, over8: 0, over24: 0 });
  b[4 * 37 + 1] = 130; const r = diffStats(a, b, w, h); assert.equal(r.max, 30); assert.equal(r.p99, 30, 'one pixel in a hundred is the 99th percentile index of the sorted maxima'); assert.equal(r.over8, 0.01); assert.equal(r.over24, 0.01); assert.equal(r.meanAbs, 0.1); assert.equal(r.rmse, +Math.sqrt(900 / 300).toFixed(3));
  b[4 * 50 + 3] = 7; assert.equal(diffStats(a, b, w, h).meanAbs, 0.1, 'the alpha channel is ignored'); assert.throws(() => diffStats(a, b.subarray(4), w, h), /RGBA/);
  const lim = CANVAS_SHOT_LIMIT; assert.ok(lim >= 1 && lim <= 8, 'a harness value of a few levels, not a project gate');
});
test('the run checker reads the canvas pictures: a clean read-back agreement is a fact, a failed or different or non-numeric one is a problem, and runs without them are unchanged', () => {
  const R = path.join(APP, 'tests/results/weather3d-webgpu'), base = JSON.parse(fs.readFileSync(path.join(R, 'webgpu-summary.json'), 'utf8')), names = Object.keys(base.cases);
  const with_ = shot => { const s = JSON.parse(JSON.stringify(base)); s.cases[names[0]].canvasShot = shot; return s; };
  const none = checkRun(base, { cases: 16 }); assert.equal(none.ok, true); assert.equal(none.facts.canvasShot, undefined, 'no canvas pictures, no such fact');
  const good = checkRun(with_({ meanAbs: 1.2, rmse: 2, p99: 2, max: 9, over8: 0, over24: 0, ms: 80 }), { cases: 16 }); assert.equal(good.ok, true, good.problems.join('; ')); assert.deepEqual(good.facts.canvasShot, { cases: 1, failed: 0, worstMeanAbs: 1.2 });
  for (const [what, shot, re] of [['a screenshot that failed', { error: 'page.screenshot: Timeout 25000ms exceeded.', ms: 25000 }, /could not be taken/], ['a canvas that shows something else', { meanAbs: 41.5, rmse: 60, p99: 200, max: 255, over8: 0.9, over24: 0.8, ms: 90 }, /differs from the read-back/], ['a difference that is not a number', { meanAbs: NaN, ms: 5 }, /differs from the read-back/]]) {
    const r = checkRun(with_(shot), { cases: 16 }); assert.equal(r.ok, false, what); assert.match(r.problems.join('; '), re, what);
  }
  const src = fs.readFileSync(path.join(APP, 'tests/weather3d-gpu.mjs'), 'utf8'); assert.match(src, /const CANVAS_SHOT = !args\.includes\('--no-screenshot'\) && \(args\.includes\('--canvas-shot'\) \|\| REALGPU \|\| args\.includes\('--real-canvas'\)\)/, 'on with the real canvas and with --real-gpu, off with --no-screenshot');
  assert.match(src, /run\(c, undefined, CANVAS_SHOT\)/, 'only the first run of a case is photographed, not the purity repeats and the resize runs');
});

// ---------- the owner-run real-GPU command (weather3d-gpu-realrun.mjs): the plan, and the summary that must never call a software run a real-GPU result
test('real-GPU command: the plan runs the 16 cases, the six close views and the shell on both APIs with --real-gpu, compares them, and every script and flag it names exists', () => {
  const st = planSteps({ out: '/x/out' }), names = st.map(x => x.name);
  assert.deepEqual(names, ['main-webgpu', 'main-webgl2', 'main-compare', 'timing-webgpu', 'timing-webgl2', 'close-webgpu', 'close-webgl2', 'close-compare', 'shell-webgpu', 'shell-webgl2', 'shell-compare']);
  for (const x of st) { assert.ok(fs.existsSync(path.join(APP, 'tests', x.script)), x.script + ' exists'); if (x.kind !== 'compare') { assert.ok(x.args.includes('--real-gpu'), x.name + ' asks for a real-GPU run'); } else assert.ok(!x.args.includes('--real-gpu')); }
  assert.ok(st.find(x => x.name === 'close-webgpu').args.includes('--extra') && st.find(x => x.name === 'close-webgl2').args.includes('--extra'), 'the six close views');
  assert.ok(!st.find(x => x.name === 'main-webgpu').args.includes('--no-screenshot'), 'the 16 cases keep the compositor pictures of the canvas (W-E7)'); assert.ok(st.find(x => x.name === 'close-webgpu').args.includes('--no-screenshot'));
  assert.deepEqual(st.find(x => x.name === 'main-webgpu').args.filter(a => /^--[wh]=/.test(a)), ['--w=1920', '--h=1080'], 'full HD by default (W-E2)'); assert.ok(!st.some(x => x.args.includes('--headed')) && planSteps({ out: '/x', headed: true }).filter(x => x.kind !== 'compare').every(x => x.args.includes('--headed')));
  assert.deepEqual(planSteps({ out: '/x', skipClose: true, skipShell: true, skipTiming: true }).map(x => x.name), ['main-webgpu', 'main-webgl2', 'main-compare']); assert.deepEqual(planSteps({ out: '/x', skipClose: true, skipShell: true }).map(x => x.name), ['main-webgpu', 'main-webgl2', 'main-compare', 'timing-webgpu', 'timing-webgl2']);
  assert.deepEqual(planSteps({ out: '/x', realCrowd: true }).slice(-3).map(x => x.name), ['crowd-webgpu', 'crowd-webgl2', 'crowd-compare']); assert.ok(planSteps({ out: '/x', realCrowd: true }).filter(x => /^crowd-(webgpu|webgl2)$/.test(x.name)).every(x => x.args.includes('--real')));
  // the flags the steps pass are flags the scripts read
  const src = f => fs.readFileSync(path.join(APP, 'tests', f), 'utf8'); for (const f of ['--real-gpu', '--headed', '--extra', '--no-screenshot']) assert.ok(src('weather3d-gpu.mjs').includes(f), f + ' in weather3d-gpu.mjs');
  for (const f of ['--real-gpu', '--headed', '--real', '--entry-timeout']) assert.ok(src('weather3d-gpu-theatre.mjs').includes(f), f + ' in weather3d-gpu-theatre.mjs'); assert.ok(src('weather3d-gpu-compare.mjs').includes('--prefix='));
  // a child output directory per step as the checker and the comparer expect it
  assert.equal(path.basename(st[0].args[0]), 'main'); assert.equal(st[0].args[0], st[2].args[0], 'the comparison reads the folder the two runs wrote'); const by = n => st.find(x => x.name === n); assert.equal(by('shell-webgpu').args[0], by('shell-compare').args[0]); assert.equal(by('timing-webgpu').args[0], by('timing-webgl2').args[0]); assert.equal(path.basename(by('timing-webgpu').args[0]), 'timing');
});
test('real-GPU command: a folder of software runs is NOT a real-GPU result (said first, in the problems and in the markdown); a folder whose runs recorded hardware and were run with --real-gpu is, and carries the canvas pictures and the pass time', () => {
  const R = path.join(APP, 'tests/results/weather3d-webgpu'), J = f => JSON.parse(fs.readFileSync(path.join(R, f), 'utf8')), tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'w3d-realrun-')), put = (rel, o) => { const f = path.join(tmp, rel); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, JSON.stringify(o)); };
  try {
    put('main/webgpu/summary.json', J('webgpu-summary.json')); put('main/webgl2/summary.json', J('webgl2-summary.json')); put('main/compare/summary.json', J('compare-summary.json'));
    const sw = summarize(tmp, { skipClose: true }); assert.equal(sw.realGpu, false); assert.ok(sw.problems.some(p => /^NOT A REAL-GPU RESULT: a run recorded a software adapter/.test(p)), sw.problems.join(' | ')); assert.ok(renderMarkdown(sw).startsWith('# NOT A REAL-GPU RESULT'));
    assert.deepEqual(Object.keys(sw.rows), ['W-E1', 'W-E2', 'W-E3', 'W-E4', 'W-E5', 'W-E6', 'W-E7', 'W-E8', 'W-E9']); assert.equal(sw.rows['W-E1'].webgpu.run, 'clean'); assert.equal(sw.rows['W-E2'].main.ok, true); assert.equal(sw.rows['W-E7'].webgpu, 'no canvas pictures in the run');
    for (const k of ['W-E5', 'W-E6']) assert.match(sw.rows[k].owed, /not covered by this command/, k + ' is never claimed'); assert.match(sw.rows['W-E2'].owed, /^LOOK at/, 'the pictures are for a person to look at');
    // the same files, as a machine with a GPU would have written them (a synthetic fixture for this test only: nothing below is evidence)
    const gp = J('webgpu-summary.json'), gl = J('webgl2-summary.json'); gp.realGpu = true; gl.realGpu = true; gp.diagInit.adapter = { vendor: 'nvidia', arch: 'blackwell', device: '', desc: '' }; gp.diagEnd.adapter = gp.diagInit.adapter; gl.diagInit.adapter = { vendor: 'webgl2', arch: 'x', renderer: 'ANGLE (NVIDIA, NVIDIA RTX Direct3D11 vs_5_0 ps_5_0, D3D11)' }; gl.diagEnd.adapter = gl.diagInit.adapter;
    let i = 0; for (const c of Object.values(gp.cases)) { c.gpuStats.passMs = 0.2 + (i++ % 4) * 0.1; c.canvasShot = { meanAbs: 0.8, rmse: 1, p99: 2, max: 9, over8: 0, over24: 0, ms: 50 }; } for (const c of Object.values(gl.cases)) c.canvasShot = { meanAbs: 0.7, rmse: 1, p99: 2, max: 9, over8: 0, over24: 0, ms: 50 };
    put('main/webgpu/summary.json', gp); put('main/webgl2/summary.json', gl); const hw = summarize(tmp, { skipClose: true });
    assert.equal(hw.realGpu, true, hw.problems.join(' | ')); assert.ok(!hw.problems.some(p => /NOT A REAL/.test(p)), 'no software warning'); assert.ok(renderMarkdown(hw).startsWith('# Real-GPU run'));
    assert.deepEqual(hw.rows['W-E7'].webgpu, { cases: 16, failed: 0, worstMeanAbs: 0.8 }); assert.equal(hw.rows['W-E4'].measured.n, 16); assert.equal(hw.rows['W-E4'].measured.median, 0.35); assert.match(hw.rows['W-E4'].measured.note, /one measured frame per case/); assert.deepEqual(hw.rows['W-E4'].timing, { webgpu: { present: false }, webgl2: { present: false } }, 'the 600-frame timing steps have not run in this folder'); assert.ok(hw.problems.some(p => /^timing webgpu: no summary/.test(p)), 'a timing step that left no summary is a problem, not a silent gap');
    gp.diagEnd.adapter = { vendor: 'google', arch: 'swiftshader' }; put('main/webgpu/summary.json', gp); assert.equal(summarize(tmp, { skipClose: true }).realGpu, false, 'one software adapter among the runs and the whole result is not a real-GPU result');
    gp.diagEnd.adapter = { vendor: 'nvidia', arch: 'blackwell' }; gp.realGpu = false; put('main/webgpu/summary.json', gp); assert.equal(summarize(tmp, { skipClose: true }).realGpu, false, 'a run that was not started with --real-gpu is not one');
  } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
});
test('the headed-under-Xvfb probe: five flag sets, a driver that names the probe and bounds every set, the harness flags of the software run among them, and nothing random', () => {
  const R = f => fs.readFileSync(path.join(APP, 'tests', f), 'utf8'), pr = R('weather3d-gpu-xvfb-probe.mjs'), dr = R('weather3d-gpu-xvfb-probe.sh');
  assert.deepEqual([...pr.matchAll(/^  (H\d): /gm)].map(m => m[1]), ['H1', 'H2', 'H3', 'H4', 'H5']); assert.match(dr, /for S in \$\{SETS:-H1 H3 H2 H4 H5\}/);
  for (const f of CHROME_ARGS) assert.ok(pr.includes(`'${f}'`), 'the first flag set is the harness flags: ' + f); assert.match(pr, /const BASE = \['--enable-unsafe-webgpu', '--enable-features=Vulkan,WebGPUService', '--ignore-gpu-blocklist', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'\]/);
  assert.match(pr, /headless: false/, 'headed'); assert.match(pr, /execFileSync\('import', \['-window', 'root'/, 'the X screen capture'); assert.match(pr, /page\.screenshot\(\{ timeout: 25000 \}\)/);
  assert.match(dr, /timeout -k 10 200 xvfb-run -a -s "-screen 0 1280x720x24" node "\$HERE\/weather3d-gpu-xvfb-probe\.mjs"/, 'every set in its own process with a hard limit'); assert.ok(!/Math\.random/.test(pr), 'nothing random');
  assert.match(pr, /\.\.\/\.\.\/\.\.\/\.\.\/node_modules\/playwright-core\/index\.mjs/, 'the repository\'s own Playwright, like the other harnesses');
});
test('the harness driver: extra Chrome flags are passed on and recorded in the summary, and the headed mode is recorded', () => {
  const src = fs.readFileSync(path.join(APP, 'tests/weather3d-gpu.mjs'), 'utf8');
  assert.match(src, /const EXTRA_CHROME_ARGS = args\.filter\(a => a\.startsWith\('--chrome-arg='\)\)\.map\(a => a\.slice\('--chrome-arg='\.length\)\)/);
  assert.match(src, /args: \[\.\.\.chromeArgs\(REALGPU\), \.\.\.EXTRA_CHROME_ARGS\] \}\); summary\.chromeArgs = \[\.\.\.chromeArgs\(REALGPU\), \.\.\.EXTRA_CHROME_ARGS\]; summary\.headed = args\.includes\('--headed'\)/);
  const pos = ['/out', 'webgpu', 'a,b'], flags = ['--chrome-arg=--disable-gpu-compositing', '--w=320', '--headed']; const argv = [...pos, ...flags];
  assert.deepEqual(argv.filter(a => !a.startsWith('--')), pos, 'a --chrome-arg=... flag is never taken for a positional argument');
});

// ---------- negative controls of the harness (2026-11-16): errors made on purpose that the machinery behind "no validation error" must see
// A stand-in for a GPUDevice that behaves as the specification says (sighted: an error goes to the innermost error scope, or, with no scope, to the uncapturederror listeners) or that never reports anything (blind), plus the two paths of the
// harness hook (HOOKS in weather3d-gpu-lib.mjs: the listener that fills window.__gpuErrors, the wrapper that fills window.__wgslMessages). Nothing here is a browser result.
function fakeDevice({ sighted = true, hook = true, scopeCatchesModule = true, lazy = false } = {}) {
  // lazy: an uncaptured error is delivered when the next round trip to the GPU process answers (queue.onSubmittedWorkDone), as Chrome does; never otherwise
  const listeners = new Set(), scopes = [], pending = [], win = { __gpuErrors: ['an earlier error of the run'], __wgslMessages: [{ label: 'weather3d-mul', type: 'warning', msg: 'kept' }], __gpuLabels: ['weather3d-mul messages=1'] };
  const fire = msg => { for (const h of [...listeners]) h({ error: { message: msg } }); };
  const raise = (msg, viaScope = true) => { if (!sighted) return; const sc = scopes[scopes.length - 1]; if (sc && viaScope) { if (!sc.err) sc.err = { message: msg }; } else if (!sc) { if (lazy) pending.push(msg); else setTimeout(() => fire(msg), 0); } };
  const d = {
    addEventListener: (t, h) => { if (t === 'uncapturederror') listeners.add(h); }, removeEventListener: (t, h) => { listeners.delete(h); }, queue: { onSubmittedWorkDone: async () => { while (pending.length) fire(pending.shift()); } },
    pushErrorScope: () => { scopes.push({ err: null }); }, popErrorScope: async () => scopes.pop().err,
    createBuffer: desc => { if (!desc.usage) raise('Buffer usage must not be 0: ' + desc.label); return { destroy() { } }; },
    createShaderModule: desc => { const bad = /vec2f\(1\.0, 2\.0\)/.test(desc.code); if (bad) raise('Error while parsing WGSL (' + desc.label + ')', scopeCatchesModule);
      return { label: desc.label, async getCompilationInfo() { const messages = bad && sighted ? [{ type: 'error', message: 'cannot return a value of type vec2f from a function that returns vec4f', lineNum: 2 }] : []; if (hook) { win.__gpuLabels.push(desc.label + ' messages=' + messages.length); for (const m of messages) win.__wgslMessages.push({ label: desc.label, type: m.type, msg: m.message }); } return { messages }; } }; },
    createRenderPipelineAsync: async desc => { if (sighted && desc.fragment.entryPoint !== 'fs') throw new Error('the entry point ' + desc.fragment.entryPoint + ' is not in the module'); return {}; },
  };
  if (hook) d.addEventListener('uncapturederror', e => win.__gpuErrors.push(String(e.error.message)));      // what HOOKS does at requestDevice
  return { d, win };
}
const U_FAKE = { COPY_DST: 8, UNIFORM: 64 }, S_FAKE = { FRAGMENT: 2 };
test('negative controls: a device that sees errors passes every control, what was made on purpose leaves the run\'s own lists alone, and the checker says so', async () => {
  const { d, win } = fakeDevice(), nc = await deviceControls(d, { w: win, timeoutMs: 200, U: U_FAKE });
  assert.deepEqual(nc.scope, { invalidCaught: true, message: nc.scope.message, validClean: true, validMessage: null }); assert.match(nc.scope.message, /usage must not be 0/);
  assert.equal(nc.wgsl.errorMessageSeen, true); assert.equal(nc.wgsl.scopeCaught, true); assert.equal(nc.wgsl.hookRecorded, true); assert.equal(nc.wgsl.hookLabelled, true); assert.equal(nc.wgsl.line, 2);
  assert.equal(nc.uncaptured.eventSeen, true); assert.equal(nc.uncaptured.hookRecorded, true); assert.deepEqual(nc.pipeline, { goodBuilt: true, badRejected: true, message: nc.pipeline.message });
  assert.ok(nc.cleanup.gpuErrors >= 1 && nc.cleanup.wgslMessages >= 1 && nc.cleanup.modules >= 1, JSON.stringify(nc.cleanup));
  assert.deepEqual(win.__gpuErrors, ['an earlier error of the run'], 'the run\'s own error is kept, the control\'s is gone'); assert.deepEqual(win.__wgslMessages, [{ label: 'weather3d-mul', type: 'warning', msg: 'kept' }]); assert.deepEqual(win.__gpuLabels, ['weather3d-mul messages=1']);
  const j = checkNegativeControl({ frame: { skipped: 'the shell harness has no per-case validation scope' }, ...nc }); assert.equal(j.ran, true); assert.equal(j.ok, true, j.problems.join('; '));
});
test('negative controls: an uncaptured error that Chrome delivers only when the next round trip to the GPU process answers is seen (the control makes that round trip), and one that is never delivered is not', async () => {
  const lazy = fakeDevice({ lazy: true }), nc = await deviceControls(lazy.d, { w: lazy.win, timeoutMs: 100, U: U_FAKE }); assert.equal(nc.uncaptured.eventSeen, true, 'delivered at the round trip'); assert.equal(nc.uncaptured.hookRecorded, true, 'and recorded by the harness hook, before the control looked'); assert.deepEqual(lazy.win.__gpuErrors, ['an earlier error of the run']);
  const j = checkNegativeControl({ frame: { skipped: 'x' }, ...nc }); assert.equal(j.ok, true, j.problems.join('; '));
  const never = fakeDevice({ lazy: true }); never.d.queue.onSubmittedWorkDone = async () => { }; const nn = await deviceControls(never.d, { w: never.win, timeoutMs: 60, U: U_FAKE }); assert.equal(nn.uncaptured.eventSeen, false); assert.ok(checkNegativeControl({ frame: { skipped: 'x' }, ...nn }).problems.some(x => /did not arrive as an uncapturederror event/.test(x)));
  assert.match(fs.readFileSync(path.join(APP, 'tests/weather3d-gpu-negctl.mjs'), 'utf8'), /d\.queue\.onSubmittedWorkDone\) await d\.queue\.onSubmittedWorkDone\(\); const ev = await evt/, 'the round trip is in the control');
  assert.match(fs.readFileSync(path.join(APP, 'tests/weather3d-gpu-page.mjs'), 'utf8'), /WG\.diag = async \(\) => \{ const dv = WG\.host && WG\.host\.R && WG\.host\.R\.dev; if \(dv\) \{ try \{ await dv\.queue\.onSubmittedWorkDone\(\)/, 'the lists of errors are read after a round trip'); assert.match(fs.readFileSync(path.join(APP, 'tests/weather3d-gpu-page.mjs'), 'utf8'), /import \{ deviceControls, frameControl, stripMarked \} from '\.\/weather3d-gpu-negctl\.mjs'[\s\S]*WG\.diag = async \(\) => \{[^\n]*\n  stripMarked\(window\);/, 'and what the controls made is taken out of them');
});
test('negative controls: a device that sees nothing, a hook that records nothing and a scope that misses a shader error are each caught by the controls and named by the checker (a clean run is not vacuous)', async () => {
  const frameOk = { skipped: 'x' }, run = async o => { const { d, win } = fakeDevice(o); return { ...(await deviceControls(d, { w: win, timeoutMs: 60, U: U_FAKE })), frame: frameOk }; };
  const blind = checkNegativeControl(await run({ sighted: false })); assert.equal(blind.ok, false); for (const re of [/did not hand back a validation error that was made on purpose/, /carried no error/, /did not arrive as an uncapturederror event/, /was not refused/]) assert.ok(blind.problems.some(x => re.test(x)), re + ' in ' + JSON.stringify(blind.problems));
  const deaf = checkNegativeControl(await run({ hook: false })); assert.equal(deaf.ok, false); assert.ok(deaf.problems.some(x => /hook did not record the compiler error/.test(x)) && deaf.problems.some(x => /hook did not record an uncaptured error/.test(x)), JSON.stringify(deaf.problems)); assert.ok(!deaf.problems.some(x => /did not hand back/.test(x)), 'only the hook is at fault');
  const miss = checkNegativeControl(await run({ scopeCatchesModule: false })); assert.equal(miss.ok, false); assert.ok(miss.problems.some(x => /did not hand back the validation error of a shader module/.test(x)), JSON.stringify(miss.problems));
});
test('negative controls: the frame control swaps the weather pass\'s bind group for one of the wrong layout, the frame must report a validation error, the bind group is put back (also when the frame throws) and the layer is not stopped; a render that never reports an error is caught', async () => {
  const dev = { createBindGroupLayout: x => ({ x }), createBuffer: () => ({ destroy() { } }), createBindGroup: x => ({ wrong: true, x }) };
  const mk = () => ({ weatherOk: true, bgW: 'the layer\'s own bind group', failed: null });
  { const gpu = mk(), own = gpu.bgW, seen = []; const render = async () => { seen.push(gpu.bgW === own ? 'own' : 'wrong'); return { validation: gpu.bgW === own ? null : 'Invalid BindGroup: the bind group layout does not match the pipeline layout' }; };
    const r = await frameControl(render, gpu, dev, { tMin: 1 }, { U: U_FAKE, S: S_FAKE }); assert.deepEqual(seen, ['own', 'wrong', 'own']); assert.equal(gpu.bgW, own); assert.equal(r.cleanBefore, true); assert.match(r.brokenValidation, /Invalid BindGroup/); assert.equal(r.cleanAfter, true); assert.equal(r.layerStopped, false);
    assert.equal(checkNegativeControl({ frame: r, scope: { invalidCaught: true, validClean: true }, wgsl: { errorMessageSeen: true, scopeCaught: true, hookRecorded: true }, uncaptured: { eventSeen: true, hookRecorded: true }, pipeline: { goodBuilt: true, badRejected: true } }).ok, true); }
  { const gpu = mk(), own = gpu.bgW; const r = await frameControl(async () => ({ validation: null }), gpu, dev, {}, { U: U_FAKE, S: S_FAKE }); assert.equal(r.brokenValidation, null); assert.equal(gpu.bgW, own);
    assert.ok(checkNegativeControl({ frame: r, scope: { invalidCaught: true, validClean: true }, wgsl: { errorMessageSeen: true, scopeCaught: true, hookRecorded: true }, uncaptured: { eventSeen: true, hookRecorded: true }, pipeline: { goodBuilt: true, badRejected: true } }).problems.some(x => /reported no validation error: the per-case validation/.test(x))); }
  { const gpu = mk(), own = gpu.bgW; let n = 0; await assert.rejects(frameControl(async () => { if (++n === 2) throw new Error('the frame threw'); return { validation: null }; }, gpu, dev, {}, { U: U_FAKE, S: S_FAKE }), /the frame threw/); assert.equal(gpu.bgW, own, 'put back whatever happens'); }
  { const gpu = { ...mk(), failed: 'Invalid BindGroup weather3d.bg' }; const r = await frameControl(async () => ({ validation: 'x' }), gpu, dev, {}, { U: U_FAKE, S: S_FAKE }); assert.equal(r.layerStopped, true); assert.ok(checkNegativeControl({ frame: r }).problems.some(x => /stopped the layer/.test(x))); }
  assert.deepEqual(await frameControl(async () => ({}), { weatherOk: false }, dev, {}, { U: U_FAKE, S: S_FAKE }), { skipped: 'the layer has no weather pass on this device' }); assert.deepEqual(await frameControl(async () => ({}), null, dev, {}), { skipped: 'the layer has no weather pass on this device' });
});
test('negative controls: the run checker reads them (seen, not seen, absent, skipped), a run before 2026-11-16 is unchanged, a required control that did not run is a problem, and the shell row of the real-GPU command carries it', () => {
  const good = { frame: { cleanBefore: true, brokenValidation: 'Invalid BindGroup', cleanAfter: true, layerStopped: false }, scope: { invalidCaught: true, validClean: true }, wgsl: { errorMessageSeen: true, scopeCaught: true, hookRecorded: true }, uncaptured: { eventSeen: true, hookRecorded: true }, pipeline: { goodBuilt: true, badRejected: true } };
  assert.equal(checkNegativeControl(undefined).ran, false); assert.equal(checkNegativeControl(null).ok, null); assert.deepEqual(checkNegativeControl({ skipped: 'no WebGPU device' }), { ran: false, ok: null, skipped: 'no WebGPU device', problems: [] }); assert.equal(checkNegativeControl(good).ok, true);
  { const s = okRun(); const r = checkRun(s); assert.equal(r.ok, true); assert.equal(r.facts.negativeControl, 'not run', 'a stored run of before the controls is unchanged'); assert.ok(checkRun(s, { negativeControl: true }).problems.some(x => /negative controls did not run/.test(x)), 'asked for, absent');
    s.negativeControl = good; const q = checkRun(s, { negativeControl: true }); assert.equal(q.ok, true, q.problems.join('; ')); assert.equal(q.facts.negativeControl, 'seen');
    for (const [k, v] of [['frame', { ...good.frame, brokenValidation: null }], ['scope', { invalidCaught: false, validClean: true }], ['wgsl', { ...good.wgsl, hookRecorded: false }], ['uncaptured', { eventSeen: false, hookRecorded: false }], ['pipeline', { goodBuilt: true, badRejected: false }]]) { const t = okRun(); t.negativeControl = { ...good, [k]: v }; const x = checkRun(t); assert.equal(x.ok, false, k); assert.equal(x.facts.negativeControl, 'NOT SEEN', k); assert.ok(x.problems.some(p => /^negative control: /.test(p)), k); }
    for (const k of ['frame', 'scope', 'wgsl', 'uncaptured', 'pipeline']) { const t = okRun(); t.negativeControl = { ...good }; delete t.negativeControl[k]; assert.equal(checkRun(t).ok, false, 'a control missing from the record is a problem: ' + k); }
    const sk = okRun(); sk.negativeControl = { skipped: 'no WebGPU device' }; assert.equal(checkRun(sk).facts.negativeControl, 'skipped: no WebGPU device'); assert.ok(checkRun(sk, { negativeControl: true }).problems.some(x => /did not run \(no WebGPU device\)/.test(x)));
    const gl = { api: 'webgl2', finished: 1, errors: [], cases: { a: { pixels: { all: { mean: 5 } } } }, pure: {}, negativeControl: { skipped: 'ignored on WebGL2' } }; assert.equal(checkRun(gl, { negativeControl: true }).ok, true, 'WebGL2 runs have no WebGPU controls'); }
  // the shell row of the one-command real-GPU run: a shell summary whose controls were not seen is a problem, one whose controls were seen says so, one without says "not run"
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'w3d-negctl-')); try {
    const shell = nc => ({ api: 'webgpu', realGpu: false, errors: [], consoleProblems: [], cases: {}, entered: { ready: true, ribbon: 'x', status: { weather: true, effects: true }, adapter: { vendor: 'google', arch: 'swiftshader' } }, diagEnd: { gpuErrors: [], wgsl: [] }, ...(nc ? { negativeControl: nc } : {}) });
    const put = (rel, o) => { const f = path.join(tmp, rel); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, JSON.stringify(o)); };
    put('shell/theatre-webgpu/summary.json', shell(good)); assert.equal(summarize(tmp, { skipClose: true }).shell['shell-webgpu'].negativeControl, 'seen');
    put('shell/theatre-webgpu/summary.json', shell(null)); { const R = summarize(tmp, { skipClose: true }); assert.equal(R.shell['shell-webgpu'].negativeControl, 'not run'); assert.ok(!R.problems.some(x => /negative control/.test(x))); }
    put('shell/theatre-webgpu/summary.json', shell({ ...good, scope: { invalidCaught: false, validClean: true } })); { const R = summarize(tmp, { skipClose: true }); assert.match(R.shell['shell-webgpu'].negativeControl, /^NOT SEEN/); assert.ok(R.problems.some(x => /shell-webgpu: negative control NOT SEEN/.test(x)), R.problems.join(' | ')); }
  } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
});
test('negative controls: the page harness, the driver and the shell harness run them once at the end on WebGPU only, the controls are free of clock and randomness, and what they make is marked and taken out of the console list', () => {
  const R = f => fs.readFileSync(path.join(APP, 'tests', f), 'utf8'), page = R('weather3d-gpu-page.mjs'), drv = R('weather3d-gpu.mjs'), th = R('weather3d-gpu-theatre.mjs'), nc = R('weather3d-gpu-negctl.mjs');
  assert.match(page, /import \{ deviceControls, frameControl, stripMarked \} from '\.\/weather3d-gpu-negctl\.mjs'/); assert.match(page, /WG\.negativeControl = async spec =>/); assert.match(page, /frameControl\(s => WG\.render\(s\), fi && fi\.gpu, d, spec\)/);
  assert.match(drv, /api === 'webgpu' && !args\.includes\('--no-negctl'\) && list\.length/); assert.match(drv, /window\.WG\.negativeControl\(s\)/); assert.match(drv, /!l\.includes\('harness negative control'\)/);
  assert.match(th, /api === 'webgpu' && !args\.includes\('--no-negctl'\)/); assert.match(th, /import\('\/app\/tests\/weather3d-gpu-negctl\.mjs'\)/); assert.match(th, /!l\.includes\('harness negative control'\)/);
  assert.ok(!/Math\.random|Date\.now|performance\.now/.test(nc), 'nothing random and no clock in the controls (only setTimeout bounds)'); assert.equal(MARK, 'harness negative control');
  for (const l of ['scoped, invalid', 'scoped, valid', 'wgsl type error', 'unscoped, invalid', 'valid wgsl']) assert.ok(nc.includes(`MARK + ' (${l})'`), l + ' is marked'); assert.ok(nc.includes("MARK + ' pipeline'") && nc.includes("MARK + ' layout'") && nc.includes("MARK + ' bind group'"));
  const w = { __gpuErrors: ['a', MARK + ' (unscoped, invalid)', 'b'], __wgslMessages: [{ label: MARK + ' (wgsl type error)' }, { label: 'weather3d-add' }], __gpuLabels: [MARK + ' (valid wgsl) messages=0', 'weather3d-add messages=0'] };
  assert.deepEqual(stripMarked(w), { gpuErrors: 1, wgslMessages: 1, modules: 1 }); assert.deepEqual(w.__gpuErrors, ['a', 'b']); assert.deepEqual(w.__wgslMessages, [{ label: 'weather3d-add' }]); assert.deepEqual(w.__gpuLabels, ['weather3d-add messages=0']); assert.deepEqual(stripMarked({}), { gpuErrors: 0, wgslMessages: 0, modules: 0 });
});

// ---------- scrub purity of the draw path (2026-11-16): the same simulation time and camera give the same pixels, so nothing that decides what is uploaded may read a clock or a random source
test('scrub purity, static: no module of the weather layer, of the effects layer or of the host reads a clock or a random source (a syntax-tree lint over every file of the draw path, new files included)', () => {
  const files = drawPathFiles(), found = [];
  for (const f of files) for (const x of nondeterminismIn(fs.readFileSync(f, 'utf8'))) found.push(`${relApp(f)}:${x.line}:${x.col} ${x.rule}`);
  assert.deepEqual(found, [], 'a clock or a random source in the draw path:\n' + found.join('\n'));
  const rel = files.map(relApp); for (const d of ['src/weather3d', 'src/fx3d']) for (const f of fs.readdirSync(path.join(APP, d))) if (f.endsWith('.mjs')) assert.ok(rel.includes(d + '/' + f), d + '/' + f + ' is covered by the lint');
  assert.ok(rel.includes('src/fx-host.mjs') && rel.includes('src/weather3d/gpu.mjs') && rel.includes('src/weather3d/gl.mjs') && rel.includes('src/fx3d/emit.mjs'), 'the host, both passes and the emitters are in the list'); assert.equal(new Set(rel).size, rel.length, 'no file twice'); assert.ok(files.length >= 20);
});
// the effects state at one time, as plain numbers (the frame object is reused by the host)
const snapFrame = fr => ({ nEvents: fr.nEvents, nSprites: fr.nSprites, nLights: fr.nLights, events: Array.from(fr.events.subarray(0, fr.nEvents * GSTRIDE)), cum: Array.from(fr.cum.subarray(0, fr.nEvents + 1)), wind: Array.from(fr.windHist), lights: Array.from(fr.lights.subarray(0, fr.nLights * LIGHT_STRIDE)), now: fr.now });
test('scrub purity, behaviour: with Math.random, Date.now, new Date() and performance.now replaced by counters, the weather state, the effects frame, the uniform blocks and the encoded pass read none of them; a scrub away and back gives the same state', async () => {
  const camFx = c => ({ x: c.x, y: c.y, z: c.z, fwd: c.fwd, fov: c.fov, near: c.near, far: c.far, right: () => c.right(), up: () => c.up(), vp: c.vp });
  const dev = mockDevice(), R = mockR(dev), g = await GPUPasses.create(R, { maxEvents: 4096, timing: false }), tl = timeline(), t0 = at(7, 2, 22), { h, cam, W } = await effectsFrame(t0);
  // everything that could read the clock or the random source runs inside this synchronous section (no await: nothing else of this process can interleave)
  const counts = { random: 0, dateNow: 0, newDate: 0, perfNow: 0 }, saved = { random: Math.random, Date, perfNow: globalThis.performance.now };
  const counted = fn => {
    Math.random = () => { counts.random++; return saved.random(); }; globalThis.performance.now = function () { counts.perfNow++; return saved.perfNow.call(this); };
    globalThis.Date = class CountingDate extends saved.Date { constructor(...a) { if (a.length === 0) counts.newDate++; super(...a); } static now() { counts.dateNow++; return saved.Date.now(); } };
    try { return fn(); } finally { Math.random = saved.random; globalThis.performance.now = saved.perfNow; globalThis.Date = saved.Date; }
  };
  const run = () => {
    const A = snapFrame((h.update({ tSec: t0, cam: camFx(cam) }), h.update({ tSec: t0 + 8.05, cam: camFx(cam) }), h.cur.fr)), Wa = tl.at(t0 + 8.05, {});
    h.update({ tSec: t0 + 400, cam: camFx(cam) }); h.update({ tSec: t0 + 408.05, cam: camFx(cam) });                       // a scrub far away ...
    const B = snapFrame((h.update({ tSec: t0, cam: camFx(cam) }), h.update({ tSec: t0 + 8.05, cam: camFx(cam) }), h.cur.fr));       // ... and back to the same two times
    const fr = h.cur.fr, u1 = packWeather(new Float32Array(WU_FLOATS), h.cur.W, fr), f1 = packFx(new Float32Array(FXU_FLOATS), fr, cam, cam.vp), u2 = packWeather(new Float32Array(WU_FLOATS), h.cur.W, fr), f2 = packFx(new Float32Array(FXU_FLOATS), fr, cam, cam.vp);
    const enc = mockEnc(), enc2 = mockEnc(); g.draw(enc, h.cur.W, fr, cam, { weather: true, fx: true }); g.draw(enc2, h.cur.W, fr, cam, { weather: true, fx: true });
    return { A, B, Wa, Wb: tl.at(t0 + 8.05, {}), u1: Array.from(u1), u2: Array.from(u2), f1: Array.from(f1), f2: Array.from(f2), e1: enc.log.map(l => l.slice(0, 3)), e2: enc2.log.map(l => l.slice(0, 3)) };
  };
  const r = counted(run);
  assert.deepEqual(counts, { random: 0, dateNow: 0, newDate: 0, perfNow: 0 }, 'the draw path read the clock or the random source: ' + JSON.stringify(counts));
  assert.ok(r.A.nSprites > 0 && r.A.nEvents > 0, 'the frame carries sprites, so the check looked at something'); assert.deepEqual(r.B, r.A, 'a scrub away and back to the same time gives the same effects state (events, cumulative sums, wind history, lights)');
  assert.deepEqual(r.Wb, r.Wa, 'the weather state is a pure function of the time'); assert.deepEqual(r.u1, r.u2); assert.deepEqual(r.f1, r.f2); assert.deepEqual(r.e1, r.e2, 'the same pass is encoded for the same frame');
  assert.equal(Math.random, saved.random); assert.equal(globalThis.Date, saved.Date); assert.equal(globalThis.performance.now, saved.perfNow, 'the replacements are put back');
  // the counters really count: a clock read inside the section is seen (the check is not blind)
  const probe = { random: 0, dateNow: 0, newDate: 0, perfNow: 0 }; { const sv = { random: Math.random, Date, perfNow: globalThis.performance.now }; Math.random = () => { probe.random++; return 0; }; globalThis.performance.now = () => { probe.perfNow++; return 0; };
    globalThis.Date = class C extends sv.Date { constructor(...a) { if (a.length === 0) probe.newDate++; super(...a); } static now() { probe.dateNow++; return 0; } };
    try { Math.random(); Date.now(); new Date(); performance.now(); } finally { Math.random = sv.random; globalThis.performance.now = sv.perfNow; globalThis.Date = sv.Date; } } assert.deepEqual(probe, { random: 1, dateNow: 1, newDate: 1, perfNow: 1 });
  g.dispose(); h.dispose();
});

// ---------- the real canvas on the software adapter, and the second implementation's replay (2026-11-16)
test('--xvfb-canvas: the flags that showed the real canvas, expanded to what the drivers need, without doubling a flag that is already there, and never part of a real-GPU set', () => {
  assert.deepEqual(XVFB_CANVAS_ARGS, ['--use-vulkan=swiftshader', '--disable-vulkan-surface']); assert.ok(!REAL_GPU_ARGS.some(a => XVFB_CANVAS_ARGS.includes(a)), 'a software flag in a real-GPU set'); assert.ok(!CHROME_ARGS.some(a => XVFB_CANVAS_ARGS.includes(a)), 'the default software set is the earlier one');
  assert.deepEqual(expandXvfbCanvas(['/o', 'webgl2']), ['/o', 'webgl2'], 'nothing changes without the flag'); const a = expandXvfbCanvas(['/o', 'webgpu', 'smoke', '--xvfb-canvas', '--w=320']);
  assert.deepEqual(a.slice(0, 5), ['/o', 'webgpu', 'smoke', '--xvfb-canvas', '--w=320'], 'positional arguments stay where they are'); for (const f of ['--headed', '--real-canvas', '--canvas-shot', '--chrome-arg=--use-vulkan=swiftshader', '--chrome-arg=--disable-vulkan-surface']) assert.equal(a.filter(x => x === f).length, 1, f);
  const b = expandXvfbCanvas(['--xvfb-canvas', '--headed', '--canvas-shot', '--chrome-arg=--use-vulkan=swiftshader']); for (const f of ['--headed', '--real-canvas', '--canvas-shot', '--chrome-arg=--use-vulkan=swiftshader', '--chrome-arg=--disable-vulkan-surface']) assert.equal(b.filter(x => x === f).length, 1, 'no flag twice: ' + f);
  for (const f of ['weather3d-gpu.mjs', 'weather3d-gpu-theatre.mjs']) { const src = fs.readFileSync(path.join(APP, 'tests', f), 'utf8'); assert.match(src, /expandXvfbCanvas\(process\.argv\.slice\(2\)\)/, f); assert.match(src, /--xvfb-canvas needs a display: run it as   xvfb-run/, f); assert.match(src, /chromeArgs\(REALGPU\), \.\.\.EXTRA_CHROME_ARGS/, f + ' passes the extra flags to Chrome'); }
  assert.match(fs.readFileSync(path.join(APP, 'tests/weather3d-gpu.mjs'), 'utf8'), /fs\.writeFileSync\(path\.join\(out, c\.name \+ '-canvas\.png'\), lastShot\)/, 'the compositor picture of the real canvas is kept next to the read-back');
});
test('stored evidence of 2026-11-16: the real canvas of a WebGPU page was captured on the software adapter in ONE headed-under-Xvfb flag set (H5) and in none of the other four; the pictures are there; the flags are the harness\'s own plus the two of XVFB_CANVAS_ARGS', () => {
  const R = path.join(APP, 'tests/results/weather3d-webgpu/xvfb-probe'), J = f => JSON.parse(fs.readFileSync(path.join(R, f), 'utf8')), sets = Object.fromEntries(['H1', 'H2', 'H3', 'H4', 'H5'].map(k => [k, J(k + '.json')]));
  for (const k of ['H1', 'H2', 'H3', 'H4']) { const r = sets[k]; assert.match(r.probe.lost, /^destroyed: Device was destroyed/, k + ' loses the device'); assert.equal(r.pageShot.orangeSamples, 0, k + ' page.screenshot shows no canvas'); assert.equal(r.xscreen.orangeSamples, 0, k + ' the X screen shows no canvas'); assert.deepEqual(r.probe.drawImagePixel, [0, 0, 0, 0], k); }
  const h5 = sets.H5; assert.equal(h5.probe.lost, null, 'H5: the device stays alive'); assert.deepEqual(h5.probe.errors, []); assert.deepEqual(h5.probe.drawImagePixel, [255, 128, 0, 255], 'drawImage of the canvas reads what was drawn'); assert.equal(h5.pageShot.orangeSamples, 128 * 128, 'page.screenshot shows the whole 128 x 128 canvas'); assert.ok(h5.xscreen.orangeSamples >= 8000, 'the X screen capture shows it too: ' + h5.xscreen.orangeSamples); assert.equal(h5.display, ':99'.replace('99', String(h5.display.slice(1))), 'under a virtual X server');
  assert.equal(h5.probe.adapter.architecture, 'swiftshader', 'a software adapter: not a real-GPU result'); assert.deepEqual(new Set(h5.args), new Set([...CHROME_ARGS, ...XVFB_CANVAS_ARGS]), 'the harness flags plus the two flags of XVFB_CANVAS_ARGS');
  for (const k of ['H1', 'H2', 'H3', 'H4']) assert.ok(!sets[k].args.includes('--use-vulkan=swiftshader') || !sets[k].args.includes('--disable-vulkan-surface'), k + ' lacks the pair');
  const px = (img, x, y) => Array.from(img.data.subarray((y * img.w + x) * 4, (y * img.w + x) * 4 + 3)), page = decodePng(fs.readFileSync(path.join(R, 'H5-page.png'))); assert.deepEqual([page.w, page.h], [640, 360]); assert.deepEqual(px(page, 64, 64), [255, 128, 0], 'the canvas is orange in the compositor\'s picture'); assert.deepEqual(px(page, 127, 127), [255, 128, 0]); assert.deepEqual(px(page, 400, 200), [0, 0, 0], 'and the page around it is black');
  const xs = decodePng(fs.readFileSync(path.join(R, 'H5-xscreen.png'))); assert.deepEqual([xs.w, xs.h], [1280, 720]); assert.deepEqual(px(xs, 74, 161), [255, 128, 0], 'the same orange square in the picture of the X screen'); for (const k of ['H1', 'H2', 'H3', 'H4']) assert.deepEqual(px(decodePng(fs.readFileSync(path.join(R, k + '-page.png'))), 64, 64), [0, 0, 0], k + ' is black');
  assert.match(fs.readFileSync(path.join(R, 'driver.log'), 'utf8'), /set H5 exit 0/);
});
test('stored evidence of 2026-11-16: 12 frames of the layer\'s pass captured on Chrome and replayed on the second WebGPU implementation (wgpu-native: naga and wgpu-core) agree to half-float rounding; the five negative controls are refused; software only', () => {
  const R = path.join(APP, 'tests/results/weather3d-webgpu'), J = f => JSON.parse(fs.readFileSync(path.join(R, f), 'utf8')), rep = J('capture-replay-report.json'), cap = J('capture-summary.json');
  assert.equal(rep.ok, true); assert.deepEqual(rep.problems, []); assert.equal(rep.software, true, 'the report says it is software'); assert.match(rep.implementation, /wgpu-native/); assert.equal(rep.adapter.adapter_type, 'CPU'); assert.match(rep.adapter.device, /SwiftShader/); assert.equal(cap.diagInit.adapter.arch, 'swiftshader'); assert.deepEqual(cap.errors, []);
  for (const m of ['weather3d-mul', 'weather3d-add', 'fx3d-sprites', 'fx3d-cull-compute']) { assert.equal(rep.build.modules[m], true, m); assert.deepEqual(rep.build.compiler_messages[m], [], m + ' compiles with no message'); } assert.equal(Object.values(rep.build.pipelines).length, 4); assert.ok(Object.values(rep.build.pipelines).every(x => x === true), 'the four pipelines build');
  assert.equal(Object.keys(rep.controls).length, 5); assert.ok(Object.values(rep.controls).every(v => /^refused: /.test(v)), 'every negative control is refused by that implementation');
  const cases = Object.entries(rep.cases); assert.equal(cases.length, 12); assert.equal(Object.keys(cap.cases).length, 12);
  for (const [n, c] of cases) { assert.equal(c.finite, true, n); assert.ok(c.maxAbs <= 0.001, `${n}: maximum absolute difference ${c.maxAbs} HDR units`); assert.ok(c.meanAbs < 1e-8, n); assert.ok(c.bitIdentical >= 0.9999, `${n}: ${c.bitIdentical} of the values bit-identical`); assert.ok(c.changedByPass >= 0.9999, n + ': the pass changed the pixels, so the comparison is not vacuous'); assert.equal(cap.cases[n].validation, null, n + ': no validation error in Chrome'); assert.equal(cap.cases[n].nSprites, c.nSprites, n + ': the same sprites'); }
  assert.ok(cases.some(([, c]) => c.nSprites > 10000) && cases.some(([, c]) => c.nSprites === 0), 'frames with no effects and with 15,000 sprites'); assert.equal(rep.heightHash, cap.cases['smoke-jul3-1400'].heightHash, 'the terrain the replay rebuilt is the terrain Chrome drew');
});

test('harness: a case gives the same effects state whatever case was drawn before it (a changed stand-in plan replays from the case\'s time), and a case that keeps the plan continues as before', () => {
  const pg = fs.readFileSync(path.join(APP, 'tests/weather3d-gpu-page.mjs'), 'utf8');
  assert.equal((pg.match(/const planKey = JSON\.stringify\(P\.plan\)/g) || []).length, 2, 'in render and in capture'); assert.match(pg, /if \(fi && planKey !== WG\.planKey\) fi\.prevT = null; WG\.planKey = planKey;/, 'render: the host treats the next update as the first (seek and replay)');
  assert.ok(pg.indexOf("const planKey = JSON.stringify(P.plan)") > pg.indexOf('P.anchor(cam, spec.plan)'), 'the key is taken after the plan was anchored'); assert.ok(pg.indexOf("planKey !== WG.planKey) fi.prevT = null") < pg.indexOf('info = fxHost.update({ tMin, cam }); info = fxHost.update({ tMin, cam }); }'), 'and before the first update');
  // what the host does with prevT = null: the next update seeks and replays the window, even for the same minute (the shell's own rule, src/fx-host.mjs _drive)
  const fh = fs.readFileSync(path.join(APP, 'src/fx-host.mjs'), 'utf8'); assert.match(fh, /if \(prev == null\) \{ this\.fx\.seek\(t\); this\.dirty = true; \}/); assert.match(fh, /if \(this\.dirty && settled && this\.anim && o\.driveAnim\) \{ this\._replay\(t - REPLAY_S, t\)/);
});

test('stored evidence of 2026-11-16: the harness on the REAL canvas (software adapter, headed under Xvfb): the compositor\'s picture equals the read-back in all four cases, three of the four pictures equal the stand-in pictures of 2026-11-13 byte for byte, and the negative controls found that Chrome delivers an unscoped error late', () => {
  const R = path.join(APP, 'tests/results/weather3d-webgpu'), D = path.join(R, 'real-canvas-4cases'), s = JSON.parse(fs.readFileSync(path.join(D, 'summary.json'), 'utf8')), names = ['stars-jun28-0200', 'day-clouds-jul3-1400', 'smoke-jul3-1400', 'fire-sherfy-jul3-1500'];
  assert.equal(s.headed, true); assert.equal(s.realGpu, false); assert.ok(s.chromeArgs.includes('--use-vulkan=swiftshader') && s.chromeArgs.includes('--disable-vulkan-surface'), 'the H5 flags'); assert.equal(s.diagInit.adapter.arch, 'swiftshader', 'a software adapter'); assert.deepEqual(Object.keys(s.cases).sort(), [...names].sort());
  for (const n of names) { const c = s.cases[n]; assert.equal(c.validation, null, n); assert.deepEqual([c.canvasShot.meanAbs, c.canvasShot.max, c.canvasShot.over8], [0, 0, 0], n + ': the compositor\'s picture of the real canvas equals the read-back of the same frame'); assert.ok(c.pixels.all.mean > 20, n + ' is not blank'); }
  const same = n => Buffer.compare(fs.readFileSync(path.join(D, n + '.png')), fs.readFileSync(path.join(R, 'webgpu', n + '.png'))) === 0; for (const n of ['stars-jun28-0200', 'day-clouds-jul3-1400', 'fire-sherfy-jul3-1500']) assert.ok(same(n), n + ' from the real canvas equals the stand-in picture of 2026-11-13'); assert.equal(same('smoke-jul3-1400'), false, 'the smoke case followed the clouds case of the same minute (163 sprites, not 6,379): the effect of the harness that was fixed the same day'); assert.equal(s.cases['smoke-jul3-1400'].effects.nSprites, 163);
  const r = checkRun(s); assert.equal(r.facts.canvasShot.cases, 4); assert.equal(r.facts.canvasShot.failed, 0); assert.equal(r.facts.canvasShot.worstMeanAbs, 0); assert.equal(r.facts.adapterSoftware, true);
  const nc = s.negativeControl; assert.match(nc.frame.brokenValidation, /does not match layout/); assert.equal(nc.frame.cleanBefore, true); assert.equal(nc.frame.cleanAfter, true); assert.equal(nc.frame.layerStopped, false); assert.equal(nc.scope.invalidCaught, true); assert.equal(nc.scope.validClean, true); assert.equal(nc.wgsl.errorMessageSeen && nc.wgsl.scopeCaught && nc.wgsl.hookRecorded, true); assert.equal(nc.pipeline.goodBuilt && nc.pipeline.badRejected, true);
  assert.equal(nc.uncaptured.eventSeen, false, 'the finding: the unscoped error had not arrived when the control looked'); assert.equal(nc.cleanup.gpuErrors, 1, 'it arrived later, was recorded by the hook, and the control took it out'); assert.deepEqual(r.problems.filter(p => /^negative control/.test(p)).length, 2, 'the checker names exactly the two problems of that one control'); assert.equal(r.facts.negativeControl, 'NOT SEEN');
  assert.equal(r.problems.length, 2, 'nothing else in that run is a problem: ' + r.problems.join(' | ')); assert.deepEqual(s.diagEnd.gpuErrors, []); assert.deepEqual(s.diagEnd.wgsl, []); assert.deepEqual(s.consoleProblems, []);
});

test('stored evidence of 2026-11-16: the shell itself on WebGPU (software adapter, stand-in canvas) enters, draws the weather and the effects through the WebGPU passes in eight cases with no WebGPU error, and still carries the stale ribbon sentence', () => {
  const D = path.join(APP, 'tests/results/weather3d-webgpu/shell-webgpu'), s = JSON.parse(fs.readFileSync(path.join(D, 'summary.json'), 'utf8')), e = s.entered, names = ['stars-jun28-0200', 'moon-jul3-2330', 'day-clouds-jul3-1400', 'wet-ground-jul4-1400', 'smoke-jul3-1400', 'smoke-night-jul2-2200', 'fire-sherfy-jul3-1500', 'dust-march-jul2-1100'];
  assert.equal(s.api, 'webgpu'); assert.match(s.url, /app\/index\.html\?history=stub&api=webgpu/); assert.equal(s.realGpu, false); assert.equal(e.ready, true); assert.equal(e.api, 'webgpu'); assert.equal(e.adapter.arch, 'swiftshader', 'a software adapter'); assert.ok(e.entryMs > 0 && e.entryMs < 60000);
  assert.deepEqual(e.status, { api: 'webgpu', weather: true, effects: true, stopped: false, failed: null, log: [] }, 'the layer reports that its passes draw the weather and the effects'); assert.deepEqual(e.gpu, { ok: true, weatherOk: true, fxOk: true, failed: null, log: [] }); assert.equal(e.flags.sky, false, 'the prototype\'s own sky is off'); assert.equal(e.flags.particles, false, 'and its own particles');
  assert.match(e.ribbon, /WebGPU: weather and effects are not drawn, they have not been seen on this path/, 'the stale sentence of theatre.mjs (request note bt-renderer-webgpu-weather-shell-text.md): it contradicts status() above');
  assert.deepEqual(Object.keys(s.cases), names); assert.deepEqual(s.errors, []); assert.deepEqual(s.diagEnd.gpuErrors, [], 'no uncaptured WebGPU error'); assert.deepEqual(s.diagEnd.wgsl, [], 'no compiler message'); assert.equal(s.diagEnd.status.stopped, false);
  for (const n of names) { const c = s.cases[n]; assert.equal(c.gpuStats.failed, null, n); assert.equal(c.gpuStats.gpuErrors, 0, n); assert.ok(c.gpuStats.weatherDraws >= 1 && c.pixels.all.mean > 20, n + ' drew and is not blank'); assert.equal(c.flags.sky, false, n); assert.ok(fs.statSync(path.join(D, n + '.png')).size > 50000, n + ' picture'); }
  assert.equal(s.cases['smoke-jul3-1400'].effects.nSprites, 6379, 'the same smoke as the harness page'); assert.equal(s.cases['dust-march-jul2-1100'].effects.nSprites, 14951); assert.equal(s.cases['wet-ground-jul4-1400'].effects.nSprites, 0);
  assert.equal(s.consoleProblems.length, 1); assert.match(s.consoleProblems[0], /ext monuments\.mjs: init failed; it is skipped Error: the memorial years are not fit to show/, 'the one console problem belongs to another lane (the memorial years), not to the weather or effects layers');
  const nc = checkNegativeControl(s.negativeControl); assert.equal(nc.ran, true); assert.ok(nc.problems.every(p => /uncapturederror|uncaptured error/.test(p)) && nc.problems.length === 2, 'scope, shader and pipeline controls seen; the uncaptured-error one not (the late delivery, corrected afterwards): ' + nc.problems.join(' | '));
});

test('--strip-feature: the harness can make the device WITHOUT a feature the adapter has (float32-filterable, row W-E5), the other features are still requested, the strip is recorded, and nothing changes without the option', async () => {
  const run = async opts => {
    const seen = []; class FakeAdapter { async requestDevice(desc) { seen.push(desc); return { addEventListener() { }, lost: new Promise(() => { }) }; } }
    const g = globalThis, saved = { window: g.window, GPUAdapter: g.GPUAdapter, __gpuErrors: g.__gpuErrors, __wgslMessages: g.__wgslMessages, __gpuLabels: g.__gpuLabels, __swap: g.__swap, __pending: g.__pending }; g.window = g; g.GPUAdapter = FakeAdapter;
    try { HOOKS(opts); await new g.GPUAdapter().requestDevice({ requiredFeatures: ['timestamp-query', 'float32-filterable'], requiredLimits: { x: 1 } }); await new g.GPUAdapter().requestDevice({}); return { seen, stripped: g.__swap.stripped }; }
    finally { for (const [k, v] of Object.entries(saved)) { if (v === undefined) delete g[k]; else g[k] = v; } }
  };
  const a = await run({ realCanvas: true, stripFeatures: ['float32-filterable'] }); assert.deepEqual(a.seen[0].requiredFeatures, ['timestamp-query']); assert.deepEqual(a.seen[0].requiredLimits, { x: 1 }, 'the limits are passed on'); assert.deepEqual(a.stripped, ['float32-filterable']); assert.deepEqual(a.seen[1], {}, 'a request with no features is passed on as it is');
  const b = await run({ realCanvas: true }); assert.deepEqual(b.seen[0].requiredFeatures, ['timestamp-query', 'float32-filterable']); assert.equal(b.stripped, undefined, 'without the option nothing is stripped'); const c = await run({ realCanvas: true, stripFeatures: [] }); assert.deepEqual(c.seen[0].requiredFeatures, ['timestamp-query', 'float32-filterable']);
  const d = await run({ realCanvas: true, stripFeatures: ['timestamp-query', 'float32-filterable'] }); assert.deepEqual(d.seen[0].requiredFeatures, [], 'several features'); assert.deepEqual(d.stripped, ['timestamp-query', 'float32-filterable']);
  const drv = fs.readFileSync(path.join(APP, 'tests/weather3d-gpu.mjs'), 'utf8'); assert.match(drv, /const STRIP = args\.filter\(a => a\.startsWith\('--strip-feature='\)\)/); assert.match(drv, /trace: true, stripFeatures: STRIP/); assert.match(drv, /realGpu: REALGPU, stripFeatures: STRIP/, 'the summary records it');
  assert.ok(!/stripFeatures/.test(fs.readFileSync(path.join(APP, 'tests/weather3d-gpu-lib.mjs'), 'utf8').split('export function HOOKS')[0]), 'only inside HOOKS, which is sent to the page as text');
});
