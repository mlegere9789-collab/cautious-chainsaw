// tools/accept/real_gpu_kit.selftest.mjs - plumbing tests of the real-GPU kit that need no GPU and no browser: the TAP reader, the spec verdict, the frame rows, the argument parser.
// Negative controls are inside: each verdict function is shown to FAIL on a defective input. node tools/accept/real_gpu_kit.selftest.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseTap, judgeSpec, frameRows, parseKitArgs, parityRow, PARITY_LIMIT, LOOK } from './real_gpu_kit.mjs';
import { Q10, q10Misses, SHOTS } from './lib/gpu_shots.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const thresholds = JSON.parse(fs.readFileSync(path.join(HERE, 'thresholds.json'), 'utf8'));
let n = 0; const t = (name, f) => { f(); n++; console.log('ok', n, '-', name); };

const TAP_GOOD = `# renderer: NVIDIA GeForce RTX 4070 Direct3D11 (hardware; hardware flags); WebGPU adapter: nvidia ada
TAP version 13
ok 1 - frame time p95 webgl2
ok 2 - long tasks
1..2
`;
const TAP_SOFT = TAP_GOOD.replace('NVIDIA GeForce RTX 4070 Direct3D11 (hardware', 'ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device)) (SOFTWARE').replace('hardware flags', 'software GL flags');
const TAP_SKIP = TAP_GOOD.replace('ok 2 - long tasks', 'ok 2 - long tasks # SKIP NEEDS_GPU, 1 assertion(s) NOT RUN on a software renderer');
const TAP_FAIL = TAP_GOOD.replace('ok 2 - long tasks', 'not ok 2 - long tasks');

t('parseTap reads the renderer line and the counts', () => { const r = parseTap(TAP_GOOD); assert.equal(r.ok, 2); assert.equal(r.software, false); assert.match(r.renderer, /RTX 4070/); assert.equal(r.tests, 2); });
t('parseTap reads the renderer line the way node --test really prints a spec stdout line (escaped hash)', () => { const r = parseTap(TAP_GOOD.replace('# renderer:', '# \\# renderer:')); assert.equal(r.software, false); assert.match(r.renderer, /RTX 4070/); });
t('judgeSpec passes a clean hardware run', () => assert.equal(judgeSpec(0, parseTap(TAP_GOOD)).pass, true));
t('negative: a software renderer never passes', () => assert.equal(judgeSpec(0, parseTap(TAP_SOFT)).pass, false));
t('negative: a NEEDS_GPU skip never passes', () => { const j = judgeSpec(0, parseTap(TAP_SKIP)); assert.equal(j.pass, false); assert.match(j.why.join(), /NEEDS_GPU/); });
t('negative: a failed test never passes', () => assert.equal(judgeSpec(1, parseTap(TAP_FAIL)).pass, false));
t('negative: no renderer line, no tests, a non-zero exit never pass', () => { assert.equal(judgeSpec(0, parseTap('1..0\n')).pass, false); assert.equal(judgeSpec(3, parseTap(TAP_GOOD)).pass, false); assert.equal(judgeSpec(0, parseTap(TAP_GOOD.replace(/^# renderer.*\n/, ''))).pass, false); });
t('nested sub-test lines are not counted as top-level tests', () => assert.equal(parseTap(TAP_GOOD + '    ok 1 - nested\n').tests, 2));

const good = (extra = {}) => ({ w: 1440, h: 900, api: 'webgl2', errors: [], console: { errors: [], pageerrors: [], failed: [], warnings: [] }, shots: {
  day: { luma: { mean: 110, p5: 30, p95: 190, white: 0, dark: 0, michelson: .7 }, scene: { mean: 100, p5: 20, p95: 200 }, perf: { frames: 240, p50: 8, p95: 12, p99: 15, max: 30 } },
  night: { night: true, luma: { mean: 40, p5: 12, p95: 90, white: 0, dark: 0, michelson: .55 }, scene: { mean: 30, p5: 8, p95: 80 }, perf: { frames: 240, p50: 8, p95: 12, p99: 15, max: 30 } }, ...extra } });
const rowsOf = (cap) => frameRows(cap, thresholds, Q10, q10Misses);
t('frameRows: a good capture passes every row', () => { const r = rowsOf(good()); for (const [k, v] of Object.entries(r)) assert.equal(v.pass, true, k + ': ' + v.detail); });
t('negative: slow p95 (software-like) fails the frame-time row and cites the threshold value', () => { const r = rowsOf(good({ day: { luma: { mean: 110, p5: 30, p95: 190, white: 0, dark: 0, michelson: .7 }, scene: { mean: 100, p5: 20, p95: 200 }, perf: { frames: 5, p50: 3000, p95: 3500, p99: 3600, max: 3600 } } })); assert.equal(r.frameP95.pass, false); assert.match(r.frameP95.detail, /20 ms/); assert.equal(r.jank.pass, false); });
t('negative: a black night frame fails Q10 and the blank-frame row', () => { const c = good({ night: { night: true, luma: { mean: 0.4, p5: 0, p95: 1, white: 0, dark: 1, michelson: 1 }, perf: { p95: 5, p99: 5 } } }); const r = rowsOf(c); assert.equal(r.nightQ10.pass, false); assert.equal(r.notBlank.pass, false); });
t('negative: a night frame under the Q10 window (mean 17.9, the software figure of 22:00) fails', () => assert.equal(rowsOf(good({ night: { night: true, luma: { mean: 17.9, p5: 8, p95: 25, white: 0, dark: .01, michelson: .13 }, perf: { p95: 5, p99: 5 } } })).nightQ10.pass, false));
t('negative: the 3D canvas alone is one flat colour while the page around it is busy (a WebGPU device lost on the software adapter): fails, and a missing scene read fails too', () => { const c = good(); c.shots.day.scene = { mean: 166, p5: 150, p95: 150 }; assert.equal(rowsOf(c).notBlank.pass, false); const d = good(); delete d.shots.day.scene; assert.equal(rowsOf(d).notBlank.pass, false); });
t('negative: a console error and a shader message fail their rows', () => { const c = good(); c.console.errors = ['THREE: shader compile error in fragment']; const r = rowsOf(c); assert.equal(r.console.pass, false); assert.equal(r.shaderContext.pass, false); });
t('driver noise about ReadPixels is not a shader error', () => { const c = good(); c.console.warnings = ['GL Driver Message (OpenGL, Performance, GL_CLOSE_PATH_NV, High): GPU stall due to ReadPixels']; assert.equal(rowsOf(c).shaderContext.pass, true); });
t('negative: no timing window at all fails (not passes vacuously)', () => { const c = good(); for (const s of Object.values(c.shots)) delete s.perf; assert.equal(rowsOf(c).frameP95.pass, false); });
t('negative: an empty capture fails', () => { const r = rowsOf({ w: 1, h: 1, api: 'webgl2', errors: ['x'], console: {}, shots: {} }); assert.equal(r.captured.pass, false); assert.equal(r.nightQ10.pass, false); });
t('the thresholds come from thresholds.json (20 ms, 100 ms) and the Q10 numbers are the gate\'s', () => { assert.equal(thresholds.frames.p95FrameMsDesktop, 20); assert.equal(thresholds.frames.maxJankFrameMs, 100); assert.deepEqual(Q10, { meanMin: 24, p5Min: 6, darkShareMax: 0.02, michelsonMin: 0.2 }); const spec = fs.readFileSync(path.join(HERE, '..', '..', 'docs/battle-theatre/app/tests/sky.spec.mjs'), 'utf8'); assert.match(spec, /mean 24, p5 6, under 2 percent near black, contrast 0\.2/); });
t('parityRow: within the limit passes; a sky-only WebGPU frame against a full scene (mean abs 40) fails; no comparison fails; the limit is the repository\'s 6', () => { assert.equal(PARITY_LIMIT, 6); assert.match(fs.readFileSync(path.join(HERE, '..', '..', 'docs/battle-theatre/app/tests/weather3d-gpu-check.mjs'), 'utf8'), /checkCompare\(c, limit = 6\)/); assert.equal(parityRow([{ shot: 'a', meanAbs: 1.2 }, { shot: 'b', meanAbs: 5.9 }]).pass, true); assert.equal(parityRow([{ shot: 'a', meanAbs: 1.2 }, { shot: 'b', meanAbs: 40 }]).pass, false); assert.equal(parityRow([{ shot: 'a', error: 'sizes differ' }]).pass, false); assert.equal(parityRow([]).pass, false); });
t('parseKitArgs', () => { const a = parseKitArgs(['--quick', '--only', 'GPU-01,GPU-02', '--perf-frames=10', '--allow-software']); assert.equal(a.quick, true); assert.equal(a.only, 'GPU-01,GPU-02'); assert.equal(a['perf-frames'], '10'); assert.equal(a['allow-software'], true); });
t('every LOOK row names shots that exist', () => { const names = new Set(SHOTS.map((s) => s.name)); for (const l of LOOK) for (const s of l.shots) assert.ok(names.has(s), l.id + ' -> ' + s); });
t('the four Cinema real-GPU items are all covered by a row or a LOOK row', () => { const ids = LOOK.map((l) => l.id).join(' '); for (const k of ['G6', 'FAR-CROWNS', 'SMOKE', 'WEBGPU-VEG', 'BILLBOARDS']) assert.match(ids, new RegExp(k)); });
console.log(`1..${n}`);
