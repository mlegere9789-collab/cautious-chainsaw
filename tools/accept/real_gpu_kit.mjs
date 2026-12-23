#!/usr/bin/env node
// tools/accept/real_gpu_kit.mjs - ONE command for a machine with a REAL GPU and a REAL Chrome: the checks of the Battle Theatre that software GL cannot settle.
//
//   Windows PowerShell:   .\tools\accept\real_gpu_kit.ps1          (or:  node tools/accept/real_gpu_kit.mjs)
//   Linux / macOS:        bash tools/accept/real_gpu_kit.sh
//
// It prints one PASS or FAIL line per check and writes docs/accept/REAL-GPU-RUN-<date>.json (and .md, and the frames it looked at with a contact sheet).
// There is nothing to interpret: every scored row is a number against a threshold that already exists in the repository (tools/accept/thresholds.json for frame time;
// the Q10 numbers of docs/battle-theatre/app/tests/sky.spec.mjs for night; the specs' own assertions). No threshold is chosen or loosened here.
// The last line says OVERALL: PASS or OVERALL: FAIL. PASS needs every scored row to PASS and the renderer to be real hardware (never SwiftShader, llvmpipe, WARP).
//
// Rows that need EYES (seams, far crowns, smoke volume, WebGPU vegetation, group billboards, label legibility) are NOT scored and are never reported as passed: they are
// listed after the verdict as "OWNER LOOK" with the exact question and the picture to open (contact sheet: docs/accept/real-gpu-frames/<date>/SHEET.html, hardware frame
// next to the software-GL reference frame). Their numbers (frame time, triangle counts) ARE scored above.
//
// Options:  --out-dir <dir> (default docs/accept)   --date YYYY-MM-DD   --quick (shorter timing windows; for a first look, still scored)   --only ID,ID   --skip ID,ID
//           --skip-specs (do not run the repository specs)   --skip-weather (do not run the weather/effects WebGPU parity run)   --headed (visible Chrome for the weather run)
//           --perf-frames N (frames in each timing window, default 240)   --allow-software (PLUMBING TEST ONLY: runs on SwiftShader; GPU-01 FAILs by design, the verdict can never be PASS)
//           --shots a,b (capture only these shots; makes the run partial)   --dry (print the plan and stop)   --port N
// Exit code 0 = OVERALL PASS, 1 = OVERALL FAIL, 2 = could not start.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(HERE, '..', '..');
const BT = path.join(REPO, 'docs', 'battle-theatre', 'app');
const TESTS = path.join(BT, 'tests');

// ------------------------------------------------------------------ arguments
export function parseKitArgs(argv) {
  const a = { _: [] }, bool = new Set(['quick', 'skip-specs', 'skip-weather', 'headed', 'allow-software', 'dry', 'help']);
  for (let i = 0; i < argv.length; i++) {
    const x = argv[i];
    if (!x.startsWith('--')) { a._.push(x); continue; }
    const eq = x.indexOf('='), k = eq > 0 ? x.slice(2, eq) : x.slice(2);
    if (eq > 0) a[k] = x.slice(eq + 1); else if (bool.has(k) || i + 1 >= argv.length || argv[i + 1].startsWith('--')) a[k] = true; else a[k] = argv[++i];
  }
  return a;
}

// ------------------------------------------------------------------ TAP of `node --test --test-reporter=tap` (pure; tested in real_gpu_kit.selftest.mjs)
export function parseTap(text) {
  const r = { ok: 0, notOk: [], skipped: [], needsGpuSkips: 0, todo: 0, plan: null, tests: 0, renderer: null, software: null };
  for (const line of String(text).split(/\r?\n/)) {
    let m;      // node --test prints a spec's own '# ...' stdout line as '# \# ...'
    if ((m = /^(?:# \\)?# renderer: (.*?)(?:\s*\((SOFTWARE|hardware)[;)])/.exec(line))) {  r.renderer = m[1]; r.software = m[2] === 'SOFTWARE'; continue; }
    if ((m = /^(\s*)(not ok|ok) (\d+) - (.*?)(?: # (SKIP|TODO)\S*\s*(.*))?$/.exec(line))) {
      if (m[1].length) continue;                       // only the top level counts (sub-tests are nested in the parent's result)
      r.tests++;
      if (m[2] === 'not ok') { r.notOk.push(m[4]); continue; }
      if (m[5] === 'SKIP') { r.skipped.push(m[4] + (m[6] ? ' [' + m[6].slice(0, 160) + ']' : '')); if (/NEEDS_GPU/.test(m[6] || '')) r.needsGpuSkips++; continue; }
      if (m[5] === 'TODO') { r.todo++; continue; }
      r.ok++;
    }
    if ((m = /^1\.\.(\d+)$/.exec(line))) r.plan = +m[1];
  }
  return r;
}

/** the verdict of one spec run, from its exit code and TAP (pure) */
export function judgeSpec(exit, tap) {
  const why = [];
  if (exit !== 0) why.push(`exit code ${exit}`);
  if (tap.notOk.length) why.push(`${tap.notOk.length} failed: ${tap.notOk.slice(0, 3).join(' | ').slice(0, 300)}`);
  if (tap.needsGpuSkips) why.push(`${tap.needsGpuSkips} test(s) skipped as NEEDS_GPU (the spec believed it was on a software renderer)`);
  if (tap.skipped.length - tap.needsGpuSkips > 0) why.push(`${tap.skipped.length - tap.needsGpuSkips} test(s) skipped`);
  if (tap.software === true) why.push('the spec ran on a SOFTWARE renderer: ' + tap.renderer);
  if (tap.renderer == null) why.push('the spec printed no renderer line (cannot tell what it drew with)');
  if (tap.tests === 0) why.push('no test result was read');
  if (tap.ok === 0 && tap.tests > 0 && !tap.notOk.length) why.push('no test passed');
  return { pass: why.length === 0, why };
}

// ------------------------------------------------------------------ frame rows (pure; tested in the selftest)
export function frameRows(cap, thresholds, Q10, q10Misses) {
  const T = thresholds.frames, rows = {};
  const names = Object.keys(cap.shots || {});
  const bad = (f) => names.filter((n) => cap.shots[n] && !cap.shots[n].error && f(cap.shots[n]));
  const errs = names.filter((n) => cap.shots[n].error);
  rows.captured = { pass: errs.length === 0 && names.length > 0 && cap.errors.length === 0, detail: errs.length || cap.errors.length ? `could not capture: ${[...cap.errors].slice(0, 4).join(' | ')}` : `${names.length} frames captured at ${cap.w}x${cap.h}, ${cap.api}` };
  const blank = bad((s) => s.luma.mean < 2 || s.luma.white > 0.9 || s.luma.p5 === s.luma.p95);
  const flatScene = bad((s) => !s.scene || s.scene.p5 === s.scene.p95 || s.scene.mean < 0.5);      // the 3D canvas alone: one flat colour (or not measurable) means nothing was drawn
  rows.notBlank = { pass: names.length > 0 && blank.length === 0 && flatScene.length === 0, detail: blank.length ? `blank or uniform frame(s): ${blank.join(', ')}` : flatScene.length ? `the 3D canvas alone is one flat colour (nothing drawn) or could not be read in: ${flatScene.join(', ')}` : 'no frame is black, white or one flat colour, and the 3D canvas alone holds a picture in every shot' };
  const timed = names.filter((n) => cap.shots[n].perf), slow = timed.filter((n) => cap.shots[n].perf.p95 > T.p95FrameMsDesktop), jank = timed.filter((n) => cap.shots[n].perf.p99 > T.maxJankFrameMs);
  rows.frameP95 = { pass: timed.length > 0 && slow.length === 0, detail: !timed.length ? 'no timing window was measured' : slow.length ? `p95 over ${T.p95FrameMsDesktop} ms in: ${slow.map((n) => `${n} ${cap.shots[n].perf.p95.toFixed(1)}`).join(', ')}` : `p95 <= ${T.p95FrameMsDesktop} ms in all ${timed.length} shots (worst ${Math.max(...timed.map((n) => cap.shots[n].perf.p95)).toFixed(1)} ms)` };
  rows.jank = { pass: timed.length > 0 && jank.length === 0, detail: !timed.length ? 'no timing window was measured' : jank.length ? `more than 1 percent of frames over ${T.maxJankFrameMs} ms in: ${jank.map((n) => `${n} p99 ${cap.shots[n].perf.p99.toFixed(0)}`).join(', ')}` : `p99 <= ${T.maxJankFrameMs} ms in all shots` };
  const night = names.filter((n) => cap.shots[n].night && cap.shots[n].luma), nm = night.map((n) => [n, q10Misses(cap.shots[n].luma)]).filter(([, m]) => m.length);
  rows.nightQ10 = { pass: night.length > 0 && nm.length === 0, detail: !night.length ? 'no night frame was captured' : nm.length ? nm.map(([n, m]) => `${n}: ${m.join('; ')}`).join(' || ') : `night is night and never black in ${night.length} frames (gate Q10: mean>=${Q10.meanMin}, p5>=${Q10.p5Min}, near-black<=${Q10.darkShareMax * 100}%, contrast>=${Q10.michelsonMin})` };
  const c = cap.console || {}, real = [...(c.errors || []), ...(c.pageerrors || [])];
  rows.console = { pass: real.length === 0 && (c.failed || []).length === 0, detail: real.length || (c.failed || []).length ? `${real.length} console error(s), ${(c.failed || []).length} failed request(s): ${[...real, ...(c.failed || [])][0].slice(0, 200)}` : 'no console error, page error or failed request' };
  const all = [...(c.errors || []), ...(c.warnings || []), ...(c.pageerrors || [])], shader = all.filter((m) => /shader|compile|link|context.?lost|GL_INVALID|INVALID_(OPERATION|VALUE|ENUM)|WebGPU|validation|device.?lost/i.test(m) && !/GPU stall due to ReadPixels|GL_CLOSE_PATH_NV|Automatic fallback to software WebGL/i.test(m));
  rows.shaderContext = { pass: shader.length === 0, detail: shader.length ? `${shader.length} driver/shader/context message(s): ${shader[0].slice(0, 220)}` : 'no shader compile or link error, no lost context, no GL or WebGPU validation message' };
  return rows;
}

/** the WebGL2/WebGPU picture-parity row (pure): every compared shot within the repository's own limit (weather3d-gpu-check.mjs checkCompare: mean absolute difference 6 of 255) */
export const PARITY_LIMIT = 6;
export function parityRow(compared, limit = PARITY_LIMIT) {
  const bad = compared.filter((c) => c.error || !(c.meanAbs <= limit));
  return { pass: compared.length > 0 && bad.length === 0, detail: !compared.length ? 'no shot could be compared (a capture is missing)' : bad.length ? `mean absolute difference over ${limit} of 255 (WebGL2 against WebGPU, the 3D canvas alone) in: ${bad.map((c) => `${c.shot} ${c.error || c.meanAbs.toFixed(1)}`).join(', ')}` : `the 3D canvas of WebGPU is within ${limit} of 255 (mean absolute difference) of WebGL2 in all ${compared.length} shots (worst ${Math.max(...compared.map((c) => c.meanAbs)).toFixed(2)})` };
}

// ------------------------------------------------------------------ small helpers
const nowIso = () => new Date().toISOString();
const sh = (s, n = 200) => String(s ?? '').replace(/\s+/g, ' ').slice(0, n);
const readJson = (f) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return null; } };

function runChild(cmd, args, { cwd = REPO, env = {}, logFile, timeoutMs = 90 * 60 * 1000 } = {}) {
  return new Promise((resolve) => {
    const chunks = [], t0 = Date.now(); let timedOut = false;
    const p = spawn(cmd, args, { cwd, env: { ...process.env, ...env }, stdio: ['ignore', 'pipe', 'pipe'] });
    const timer = setTimeout(() => { timedOut = true; try { p.kill('SIGKILL'); } catch { /* gone */ } }, timeoutMs);
    p.stdout.on('data', (d) => chunks.push(d)); p.stderr.on('data', (d) => chunks.push(d));
    p.on('error', (e) => { clearTimeout(timer); resolve({ exit: -1, out: String(e), ms: Date.now() - t0 }); });
    p.on('close', (code) => { clearTimeout(timer); const out = Buffer.concat(chunks).toString('utf8'); if (logFile) { fs.mkdirSync(path.dirname(logFile), { recursive: true }); fs.writeFileSync(logFile, out); } resolve({ exit: timedOut ? -2 : code, out, ms: Date.now() - t0, timedOut }); });
  });
}

// ------------------------------------------------------------------ the plan
const SPECS = [
  { id: 'GPU-60', file: 'perf.spec.mjs', title: 'Frame time at the full crowd (165,000 soldiers) and long tasks, WebGL2 and WebGPU (perf.spec.mjs)' },
  { id: 'GPU-61', file: 'sky.spec.mjs', title: 'Night, sky and light on real frames (gate Q10, sky.spec.mjs)' },
  { id: 'GPU-62', file: 'webgl2.spec.mjs', title: 'The WebGL2 tier: crowd, arrivals, scrubber, no leaked context (webgl2.spec.mjs)' },
  { id: 'GPU-63', file: 'structures3d.spec.mjs', title: 'Structures in 3D: the assertions that were NOT RUN on software GL (structures3d.spec.mjs)' },
  { id: 'GPU-64', file: 'leak.spec.mjs', title: 'Nothing leaks across a visit: GPU devices and contexts (leak.spec.mjs)' },
  { id: 'GPU-65', file: 'casualties.spec.mjs', title: 'Casualties through the page on hardware (casualties.spec.mjs)' },
];
const ROW_TITLES = {
  'GPU-00': 'The kit can run: Node, the repository, Playwright, Google Chrome',
  'GPU-01': 'The renderer is real hardware (not SwiftShader, llvmpipe, WARP or any software GL)',
  'GPU-02': 'WebGPU adapter present and not a fallback (software) adapter',
  'GPU-03': 'WebGL2 context facts recorded (renderer, limits, shader precision, GPU timer)',
  'GPU-10': 'WebGL2: the 14 frames were captured',
  'GPU-11': 'WebGL2: no frame is black, white or one flat colour; the 3D canvas alone holds a picture',
  'GPU-12': 'WebGL2: p95 frame time <= thresholds.json (frames.p95FrameMsDesktop) in every shot, desktop 1440x900',
  'GPU-13': 'WebGL2: no stutter (more than 1 percent of frames over frames.maxJankFrameMs)',
  'GPU-14': 'WebGL2: night is night but never black (gate Q10 numbers) in the night frames',
  'GPU-15': 'WebGL2: no console error, page error or failed request',
  'GPU-16': 'WebGL2: no shader compile/link error, no lost context, no GL validation message',
  'GPU-20': 'WebGPU: the theatre enters on WebGPU and the 14 frames were captured',
  'GPU-21': 'WebGPU: no frame is black, white or one flat colour; the 3D canvas alone holds a picture',
  'GPU-22': 'WebGPU: p95 frame time <= thresholds.json in every shot',
  'GPU-23': 'WebGPU: no stutter',
  'GPU-24': 'WebGPU: night is night but never black (gate Q10 numbers)',
  'GPU-25': 'WebGPU: no console error, page error or failed request',
  'GPU-26': 'WebGPU: no WebGPU validation error, no device loss, no WGSL compiler message',
  'GPU-27': 'WebGPU vegetation parity: trees and ground cover are drawn on WebGPU as on WebGL2',
  'GPU-28': 'WebGPU picture parity: the 3D canvas alone differs from WebGL2 by at most 6 of 255 (mean absolute difference, the repository limit of weather3d-gpu-check.mjs) in every shot',
  'GPU-70': 'Weather and effects layers: WebGL2 against WebGPU on hardware, adapters named, timing (weather3d-gpu-realrun.mjs)',
};
for (const s of SPECS) ROW_TITLES[s.id] = s.title;

export const LOOK = [
  { id: 'LOOK-G6', title: 'G6 seams (ground cover meets steep ground; two grounds of different colour; November fields)', shots: ['g6-steep-cover', 'g6-november-fields'], question: 'Is there any crack or gap where the ground cover meets steep ground (you see sky, black or the bare terrain colour through a line), any flicker/z-fighting along an edge, or a hard-edged dark polygon? A hard seam between two grounds of different colour is the known open item DEC-CIN10-7; a crack is a new defect.' },
  { id: 'LOOK-FAR-CROWNS', title: 'Far tree crowns (past 100 m)', shots: ['far-horizon', 'day-mass-ridge'], question: 'Do the far crowns read as trees (scalloped rim, shaded), with no shimmering sheet, no bright or dark squares, no pop when the camera moves? Frame time with them is scored in GPU-12.' },
  { id: 'LOOK-SMOKE', title: 'Marched smoke volume', shots: ['smoke-cannonade', 'smoke-high'], question: 'Is the smoke a soft lit volume (no hard slices, no visible billboard planes, no banding), does it fade into the sky and lie on the ground, and is it never black? Frame time with it is scored in GPU-12.' },
  { id: 'LOOK-WEBGPU-VEG', title: 'WebGPU vegetation parity', shots: ['day-mass-ridge', 'g6-steep-cover'], apiPair: true, question: 'Open the WebGL2 and the WebGPU frame of the same shot: are trees and ground cover present in both? (GPU-27 counts them; the source says the layer is WebGL2 only.)' },
  { id: 'LOOK-BILLBOARDS', title: 'Crowd group billboards and level-of-detail hand-over', shots: ['dense-line-distance', 'close-crowd'], question: 'In the dense line at distance: no flat cards visibly turning, no gaps or doubled files, no flicker between the near figures and the distant groups; in the close crowd: individual men, one per file, nothing floating.' },
  { id: 'LOOK-LEGIBILITY', title: 'Labels, overlay, gap tray and the later memorial', shots: ['map-overlay', 'gap-tray', 'monument'], question: 'Can every label and the gap tray be read against the picture (contrast, size)? Is the memorial marked as a later memorial and not a feature of 1863?' },
  { id: 'LOOK-LIGHT', title: 'Day, dusk and night read as the same place', shots: ['dusk-early', 'night-9jul', 'night-lrt'], question: 'Do dusk and night keep detail in the shadows (the numbers are scored in GPU-14) and look like moonlight, not a blue filter?' },
];

// ------------------------------------------------------------------ main
export async function main(argv) {
  const args = parseKitArgs(argv);
  if (args.help) { console.log(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').slice(1, 26).map((l) => l.replace(/^\/\/ ?/, '')).join('\n')); return 0; }
  const date = args.date || new Date().toISOString().slice(0, 10);
  const outDir = path.resolve(REPO, args['out-dir'] || 'docs/accept');
  const framesDir = path.join(outDir, 'real-gpu-frames', date);
  const logsDir = path.join(outDir, 'real-gpu-frames', date, 'logs');
  const jsonFile = path.join(outDir, `REAL-GPU-RUN-${date}.json`), mdFile = path.join(outDir, `REAL-GPU-RUN-${date}.md`);
  const only = args.only ? new Set(String(args.only).split(',')) : null, skip = new Set(String(args.skip || '').split(',').filter(Boolean));
  const want = (id) => (!only || only.has(id)) && !skip.has(id);
  const soft = !!args['allow-software'];
  const perfFrames = Number(args['perf-frames'] || (args.quick ? 90 : 240));
  const thresholds = readJson(path.join(HERE, 'thresholds.json'));
  if (!thresholds) { console.error('tools/accept/thresholds.json is missing or unreadable'); return 2; }

  const plan = [
    ...['GPU-00', 'GPU-01', 'GPU-02', 'GPU-03', 'GPU-10', 'GPU-11', 'GPU-12', 'GPU-13', 'GPU-14', 'GPU-15', 'GPU-16', 'GPU-20', 'GPU-21', 'GPU-22', 'GPU-23', 'GPU-24', 'GPU-25', 'GPU-26', 'GPU-27', 'GPU-28'],
    ...(args['skip-specs'] ? [] : SPECS.map((s) => s.id)), ...(args['skip-weather'] ? [] : ['GPU-70']),
  ].filter(want);
  if (args.dry) { console.log('real-GPU kit plan (' + plan.length + ' scored checks):'); for (const id of plan) console.log(' ', id, ROW_TITLES[id]); console.log('  OWNER LOOK:', LOOK.map((l) => l.id).join(', ')); return 0; }

  const rows = [], byId = new Map();
  const say = (m) => console.log(m);
  const record = (id, status, detail, extra = {}) => { const r = { id, title: ROW_TITLES[id] || id, status, detail: sh(detail, 600), ...extra }; rows.push(r); byId.set(id, r); say(`${status.padEnd(8)} ${id}  ${r.title}${status === 'PASS' ? '' : '\n         -> ' + r.detail}`); };
  const notRun = (ids, why) => { for (const id of ids) if (want(id) && !byId.has(id)) record(id, 'NOT-RUN', why); };

  const run = { kit: 'tools/accept/real_gpu_kit.mjs', startedAt: nowIso(), date, quick: !!args.quick, perfFrames, allowSoftware: soft, node: process.version, platform: `${os.platform()} ${os.release()} ${os.arch()}`, cpus: os.cpus().length, thresholdsFile: 'tools/accept/thresholds.json', thresholds: { p95FrameMsDesktop: thresholds.frames.p95FrameMsDesktop, maxJankFrameMs: thresholds.frames.maxJankFrameMs } };
  say(`Gettysburg Battle Theatre: real-GPU kit, ${date}${soft ? '  (SOFTWARE PLUMBING TEST: not a GPU result)' : ''}`);
  say(`node ${process.version}, ${run.platform}, repository ${REPO}\n`);

  // ---- GPU-00
  let lib = null, shots = null, hardware = false;
  const caps = {};
  try {
    const miss = [];
    if (Number(process.versions.node.split('.')[0]) < 18) miss.push('Node 18 or newer (found ' + process.version + ')');
    for (const f of ['docs/battle-theatre/app/index.html', 'docs/battle-theatre/app/tests/lib.mjs', 'docs/battle-theatre/sim', 'node_modules/playwright-core/index.mjs']) if (!fs.existsSync(path.join(REPO, f))) miss.push(f + (f.startsWith('node_modules') ? ' (run: npm install)' : ' (the whole repository is needed, not a sparse copy)'));
    if (miss.length) { record('GPU-00', 'FAIL', 'missing: ' + miss.join('; ')); notRun(plan.filter((i) => i !== 'GPU-00'), 'GPU-00 failed'); return finish(); }
    process.env.BT_GL = soft ? 'software' : 'gpu';
    lib = await import(pathToFileURL(path.join(TESTS, 'lib.mjs')).href);
    shots = await import(pathToFileURL(path.join(HERE, 'lib', 'gpu_shots.mjs')).href);
    record('GPU-00', 'PASS', `node ${process.version}, repository complete, playwright-core present`);
  } catch (e) { record('GPU-00', 'FAIL', 'cannot load the repository libraries: ' + (e && e.message)); notRun(plan.filter((i) => i !== 'GPU-00'), 'GPU-00 failed'); return finish(); }

  // ---- GPU-01..03: the renderer, read from the browser itself
  const S0 = await lib.startServer(Number(args.port || 10760));
  let B0 = null;
  try {
    B0 = await lib.launch();
    run.browser = B0.version(); run.renderer = lib.RENDER.renderer; run.webgpuAdapter = lib.RENDER.webgpu;
    hardware = !lib.RENDER.software && !!lib.RENDER.renderer && !/swiftshader|llvmpipe|softpipe|software|warp|basic render|microsoft basic|mesa offscreen/i.test(lib.RENDER.renderer);
    if (want('GPU-01')) record('GPU-01', hardware ? 'PASS' : 'FAIL', hardware ? `${lib.RENDER.renderer} (Chrome ${run.browser})` : `renderer is ${lib.RENDER.renderer || 'no WebGL2 context at all'}: this is software (or no) GL, not a real GPU. On Windows: update the graphics driver, open chrome://gpu and check that "WebGL2" says "Hardware accelerated"; do not run the kit in a remote desktop or a virtual machine without GPU passthrough.`, { renderer: lib.RENDER.renderer });
    const ctx = await B0.newContext(), page = await ctx.newPage();
    await page.goto(S0.base.replace('/app/index.html', '/app/styles.css')).catch(() => { });
    const gpu = await page.evaluate(async () => {
      const o = { webgpu: null, webgl2: null };
      try { if ('gpu' in navigator) { const a = await navigator.gpu.requestAdapter(); if (a) { const i = a.info || {}; o.webgpu = { vendor: i.vendor || '', architecture: i.architecture || '', device: i.device || '', description: i.description || '', isFallbackAdapter: !!(a.isFallbackAdapter || i.isFallbackAdapter), features: [...a.features].slice(0, 40), maxTextureDimension2D: a.limits.maxTextureDimension2D, maxBufferSize: a.limits.maxBufferSize }; } } } catch (e) { o.webgpuError = String(e).slice(0, 200); }
      const c = document.createElement('canvas'), gl = c.getContext('webgl2');
      if (gl) { const e = gl.getExtension('WEBGL_debug_renderer_info'), pf = (t) => { const f = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, t); return f ? { rangeMin: f.rangeMin, rangeMax: f.rangeMax, precision: f.precision } : null; };
        o.webgl2 = { renderer: e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER), vendor: e ? gl.getParameter(e.UNMASKED_VENDOR_WEBGL) : gl.getParameter(gl.VENDOR), version: gl.getParameter(gl.VERSION), maxTextureSize: gl.getParameter(gl.MAX_TEXTURE_SIZE), maxArrayTextureLayers: gl.getParameter(gl.MAX_ARRAY_TEXTURE_LAYERS), maxRenderbufferSize: gl.getParameter(gl.MAX_RENDERBUFFER_SIZE), fragHighp: pf(gl.HIGH_FLOAT), fragMediump: pf(gl.MEDIUM_FLOAT), colorBufferFloat: !!gl.getExtension('EXT_color_buffer_float'), floatLinear: !!gl.getExtension('OES_texture_float_linear'), timerQuery: !!gl.getExtension('EXT_disjoint_timer_query_webgl2'), maxSamples: gl.getParameter(gl.MAX_SAMPLES) };
        gl.getExtension('WEBGL_lose_context')?.loseContext(); }
      return o;
    });
    await ctx.close();
    run.webgpu = gpu.webgpu; run.webgl2 = gpu.webgl2;
    if (want('GPU-02')) {
      const w = gpu.webgpu, soft2 = w && (w.isFallbackAdapter || /swiftshader|llvmpipe|warp|software|microsoft basic/i.test([w.vendor, w.architecture, w.device, w.description].join(' ')));
      const ok = !!w && !soft2 && (w.vendor || w.architecture || w.description);
      record('GPU-02', ok ? 'PASS' : 'FAIL', ok ? `${[w.vendor, w.architecture, w.description].filter(Boolean).join(' ')}` : !w ? 'navigator.gpu has no adapter. Use a current Chrome (113 or newer) on a GPU with a current driver; on Linux start Chrome with --enable-unsafe-webgpu --enable-features=Vulkan. The WebGPU rows (GPU-2x) cannot be checked until it has one.' : `adapter is a software/fallback adapter: ${[w.vendor, w.architecture, w.description].filter(Boolean).join(' ')}`, { adapter: w });
    }
    if (want('GPU-03')) record('GPU-03', gpu.webgl2 ? 'PASS' : 'FAIL', gpu.webgl2 ? `${gpu.webgl2.renderer}; ${gpu.webgl2.version}; max texture ${gpu.webgl2.maxTextureSize}; fragment highp ${gpu.webgl2.fragHighp ? gpu.webgl2.fragHighp.precision + ' bits' : 'n/a'} (every shader of the theatre declares highp; 23 bits is float32), mediump ${gpu.webgl2.fragMediump ? gpu.webgl2.fragMediump.precision + ' bits' : 'n/a'} (a desktop GPU usually runs it as highp: a phone GPU is NOT tested here); GPU timer query ${gpu.webgl2.timerQuery}` : 'no WebGL2 context', { webgl2: gpu.webgl2 });
  } catch (e) {
    record('GPU-01', 'FAIL', 'Chrome could not be started or probed: ' + sh(e && e.message, 300) + '  Install Google Chrome (the kit uses the installed "chrome" channel).');
  } finally { try { if (B0) await B0.close(); } catch { /* gone */ } try { await S0.close(); } catch { /* gone */ } }
  if (!hardware && !soft) { notRun(plan.filter((i) => !byId.has(i)), 'GPU-01 failed: no real GPU, so a timing or picture measured here would say nothing about a GPU'); return finish(); }
  if (!hardware && soft) say('\n--allow-software: continuing as a PLUMBING TEST. Frame-time rows are expected to FAIL on software GL (that is why this kit needs a GPU); no threshold is changed.\n');

  // ---- GPU-10..16 WebGL2 frames, GPU-20..27 WebGPU frames
  for (const api of ['webgl2', 'webgpu']) {
    const base = api === 'webgl2' ? 10 : 20, ids = [0, 1, 2, 3, 4, 5, 6].map((k) => `GPU-${base + k}`).filter((i) => ROW_TITLES[i]);
    if (!ids.some(want) && !want('GPU-27') && !want('GPU-28')) continue;
    say(`\n--- frames on ${api} (${args.shots ? String(args.shots).split(',').length : shots.SHOTS.length} shots, ${perfFrames}-frame timing window each) ---`);
    let cap;
    try { cap = await shots.captureShots({ out: path.join(framesDir, api), only: args.shots ? String(args.shots).split(',') : null, fmt: 'png', perfFrames, api, port: Number(args.port || 10760) + 1, say, enterTimeout: 300000 }); }
    catch (e) { cap = { shots: {}, errors: ['capture crashed: ' + sh(e && e.message, 300)], console: {}, w: 1440, h: 900, api }; }
    caps[api] = cap; run['capture_' + api] = { renderer: cap.renderer, apiReported: cap.api, adapter: cap.adapter || null, errors: cap.errors, startedAt: cap.startedAt, finishedAt: cap.finishedAt };
    const r = shots.SHOTS.length ? frameRows(cap, thresholds, shots.Q10, shots.q10Misses) : {};
    const entered = cap.api === api && Object.keys(cap.shots || {}).length > 0;
    const put = (k, key, extra) => { const id = `GPU-${base + k}`; if (want(id)) record(id, r[key].pass && entered ? 'PASS' : 'FAIL', entered ? r[key].detail : `the theatre did not run on ${api} (reported ${cap.api}): ${(cap.errors || [])[0] || ''}`, extra); };
    put(0, 'captured', { frames: Object.fromEntries(Object.entries(cap.shots || {}).map(([k, v]) => [k, v.file || null])) });
    put(1, 'notBlank'); put(2, 'frameP95', { perShot: Object.fromEntries(Object.entries(cap.shots || {}).filter(([, v]) => v.perf).map(([k, v]) => [k, { p50: v.perf.p50, p95: v.perf.p95, p99: v.perf.p99, max: v.perf.max, gpuP95: v.perf.gpuP95, soldiers: v.counts && v.counts.soldiers, tris: v.counts && v.counts.tris }])) });
    put(3, 'jank'); put(4, 'nightQ10', { night: Object.fromEntries(Object.entries(cap.shots || {}).filter(([, v]) => v.night && v.luma).map(([k, v]) => [k, v.luma])) });
    put(5, 'console'); put(6, 'shaderContext');
  }
  // GPU-27: vegetation counted on both APIs (the same shots)
  if (want('GPU-27')) {
    const g = caps.webgl2, w = caps.webgpu;
    if (!g || !w) record('GPU-27', 'NOT-RUN', 'needs both the WebGL2 and the WebGPU capture');
    else {
      const names = Object.keys(g.shots).filter((n) => g.shots[n].counts && g.shots[n].counts.veg && g.shots[n].counts.veg.treesDrawn > 0), miss = names.filter((n) => !(w.shots[n] && w.shots[n].counts && w.shots[n].counts.veg && w.shots[n].counts.veg.treesDrawn > 0));
      const st = w.shots[names[0]] && w.shots[names[0]].counts && w.shots[names[0]].counts.veg && w.shots[names[0]].counts.veg.status;
      record('GPU-27', names.length && !miss.length ? 'PASS' : 'FAIL', !names.length ? 'WebGL2 itself drew no trees in any shot (the layer did not start)' : miss.length ? `trees are drawn on WebGL2 in ${names.length} shots but on WebGPU in only ${names.length - miss.length}; WebGPU says: "${sh(st, 160)}"` : `trees drawn on WebGPU in all ${names.length} shots where WebGL2 draws them`, { perShot: Object.fromEntries(names.map((n) => [n, { webgl2: g.shots[n].counts.veg.treesDrawn, webgpu: w.shots[n] && w.shots[n].counts && w.shots[n].counts.veg ? w.shots[n].counts.veg.treesDrawn : null }])) });
    }
  }

  // GPU-28: the same shots on both APIs, the 3D canvas alone, compared in a browser page
  if (want('GPU-28')) {
    const g = caps.webgl2, w = caps.webgpu;
    if (!g || !w) record('GPU-28', 'NOT-RUN', 'needs both the WebGL2 and the WebGPU capture');
    else {
      let Bp = null; const compared = [];
      try {
        Bp = await lib.launch(); const cx = await Bp.newContext(), pg = await cx.newPage(); await pg.goto('about:blank');
        for (const n of Object.keys(g.shots)) {
          const a = g.shots[n] && g.shots[n].sceneFile, b = w.shots[n] && w.shots[n].sceneFile; if (!a || !b) { compared.push({ shot: n, error: 'no scene picture on one API' }); continue; }
          const r = await shots.meanAbsDiff(pg, fs.readFileSync(path.join(REPO, a)), fs.readFileSync(path.join(REPO, b))); compared.push(r.error ? { shot: n, error: r.error } : { shot: n, meanAbs: r.meanAbs, over24: r.over24 });
        }
        await cx.close();
      } catch (e) { compared.push({ shot: 'compare', error: sh(e && e.message, 160) }); } finally { try { if (Bp) await Bp.close(); } catch { /* gone */ } }
      const pr = parityRow(compared); record('GPU-28', pr.pass ? 'PASS' : 'FAIL', pr.detail, { perShot: compared });
    }
  }

  // ---- repository specs on the hardware (GPU-6x), each in its own process; the evidence goes to tests/results/real-gpu-<date>/ so committed results are never overwritten
  if (!args['skip-specs']) {
    for (const s of SPECS) {
      if (!want(s.id)) continue;
      say(`\n--- ${s.id} ${s.file} (this can take several minutes) ---`);
      const r = await runChild(process.execPath, ['--test', '--test-reporter=tap', path.join('docs', 'battle-theatre', 'app', 'tests', s.file)], { env: { BT_GL: soft ? 'software' : 'gpu', BT_OUT: `real-gpu-${date}` }, logFile: path.join(logsDir, s.file + '.log'), timeoutMs: 120 * 60 * 1000 });
      const tap = parseTap(r.out), j = judgeSpec(r.exit, tap);
      if (r.timedOut) j.pass = false, j.why.push('timed out after 120 minutes');
      record(s.id, j.pass ? 'PASS' : 'FAIL', j.pass ? `${tap.ok} test(s) passed on ${tap.renderer}` : j.why.join('; '), { tests: tap.tests, passed: tap.ok, failed: tap.notOk, skipped: tap.skipped, renderer: tap.renderer, seconds: Math.round(r.ms / 1000), log: path.relative(REPO, path.join(logsDir, s.file + '.log')).split(path.sep).join('/') });
    }
  }

  // ---- GPU-70 the weather and effects layers (WebGL2 against WebGPU, picture parity, adapters, 600-frame timing)
  if (want('GPU-70') && !args['skip-weather']) {
    say('\n--- GPU-70 weather and effects, WebGL2 against WebGPU (long: several minutes to an hour) ---');
    const wout = path.join(framesDir, 'weather');
    const wargs = [path.join('docs', 'battle-theatre', 'app', 'tests', 'weather3d-gpu-realrun.mjs'), wout, ...(args.headed ? ['--headed'] : []), ...(args.quick ? ['--timing-frames=200', '--timing-warm=60', '--timing-rounds=1', '--skip-close'] : [])];
    const r = await runChild(process.execPath, wargs, { env: { BT_GL: soft ? 'software' : 'gpu' }, logFile: path.join(logsDir, 'weather3d-gpu-realrun.log'), timeoutMs: 180 * 60 * 1000 });
    const R = readJson(path.join(wout, 'REAL-GPU-RESULT.json'));
    if (!R) record('GPU-70', 'FAIL', `the run wrote no REAL-GPU-RESULT.json (exit ${r.exit}); see ${path.relative(REPO, path.join(logsDir, 'weather3d-gpu-realrun.log'))}`);
    else {
      const ok = R.realGpu === true && (R.problems || []).length === 0 && r.exit === 0;
      record('GPU-70', ok ? 'PASS' : 'FAIL', ok ? `real GPU confirmed by the harness (${(R.adapters || []).map((a) => a.run).length} runs, adapters named); no problem` : `realGpu=${R.realGpu}; ${(R.problems || []).slice(0, 4).join(' | ')}`, { problems: R.problems, adapters: R.adapters, owedLook: Object.fromEntries(Object.entries(R.rows || {}).filter(([, v]) => v.owed).map(([k, v]) => [k, sh(v.owed, 300)])), resultFile: path.relative(REPO, path.join(wout, 'REAL-GPU-RESULT.md')).split(path.sep).join('/') });
    }
  }
  return finish();

  // ------------------------------------------------------------------ the report
  function finish() {
    run.finishedAt = nowIso();
    const scored = rows, fails = scored.filter((r) => r.status === 'FAIL'), nr = scored.filter((r) => r.status === 'NOT-RUN'), passes = scored.filter((r) => r.status === 'PASS');
    const complete = !only && !args.shots && skip.size === 0 && !args['skip-specs'] && !args['skip-weather'];
    let overall = 'PASS';
    const why = [];
    if (fails.length) { overall = 'FAIL'; why.push(`${fails.length} check(s) FAILED`); }
    if (nr.length) { overall = 'FAIL'; why.push(`${nr.length} check(s) NOT RUN`); }
    if (soft) { overall = 'FAIL'; why.push('software renderer (plumbing test): can never PASS'); }
    if (!hardware) { overall = 'FAIL'; if (!soft) why.push('no real GPU'); }
    if (!complete) { overall = 'FAIL'; why.push('partial run (--only / --skip / --shots / --skip-specs / --skip-weather): a partial run can never be the acceptance'); }
    if (!scored.length) { overall = 'FAIL'; why.push('no check ran'); }
    const look = LOOK.map((l) => ({ ...l, files: l.shots.map((s) => ({ shot: s, webgl2: (caps.webgl2 && caps.webgl2.shots[s] && caps.webgl2.shots[s].file) || null, webgpu: (caps.webgpu && caps.webgpu.shots[s] && caps.webgpu.shots[s].file) || null, softwareReference: refFor(s) })) }));
    const doc = { ...run, overall, overallWhy: why, counts: { pass: passes.length, fail: fails.length, notRun: nr.length }, rows, ownerLook: look, notCoveredByAnyRowHere: NOT_COVERED, sheet: null };
    try {
      fs.mkdirSync(outDir, { recursive: true });
      doc.sheet = writeSheet(look, caps) ? path.relative(REPO, path.join(framesDir, 'SHEET.html')).split(path.sep).join('/') : null;
      fs.writeFileSync(jsonFile, JSON.stringify(doc, null, 2) + '\n');
      fs.writeFileSync(mdFile, renderMd(doc));
    } catch (e) { console.error('could not write the report: ' + e.message); }
    say(`\n${'='.repeat(78)}\nSCORED CHECKS: ${passes.length} PASS, ${fails.length} FAIL, ${nr.length} NOT-RUN`);
    for (const r of fails) say(`  FAIL ${r.id}: ${r.detail}`);
    for (const r of nr) say(`  NOT-RUN ${r.id}: ${r.detail}`);
    say(`OVERALL: ${overall}${why.length ? '  (' + why.join('; ') + ')' : ''}`);
    say(`\nOWNER LOOK (not scored, never reported as passed; open ${doc.sheet || 'the frames'}):`);
    for (const l of look) say(`  ${l.id}: ${l.title}\n      ${l.question}`);
    say(`\nwritten: ${path.relative(REPO, jsonFile)}  ${path.relative(REPO, mdFile)}`);
    process.exitCode = overall === 'PASS' ? 0 : 1;
    return process.exitCode;
  }
  function refFor(shot) { for (const ext of ['png', 'jpg']) { const f = path.join(REPO, 'docs', 'accept', 'frames', `${shot}.${ext}`); if (fs.existsSync(f)) return path.relative(REPO, f).split(path.sep).join('/'); } return null; }
  function writeSheet(look, caps2) {
    if (!caps2.webgl2 && !caps2.webgpu) return false;
    const rel = (f) => (f ? path.relative(framesDir, path.join(REPO, f)).split(path.sep).join('/') : null);
    const img = (f, cap) => (f ? `<figure><img loading="lazy" src="${rel(f)}"><figcaption>${cap}</figcaption></figure>` : `<figure class="none"><figcaption>${cap}: none</figcaption></figure>`);
    const h = ['<!doctype html><meta charset="utf-8"><title>Real-GPU kit: frames to look at</title><style>body{font:14px system-ui;background:#111;color:#ddd;margin:16px}h2{margin-top:28px}.q{background:#222;padding:8px 12px;border-left:3px solid #c9a94b}.row{display:flex;gap:8px;flex-wrap:wrap}figure{margin:0;width:32%}img{width:100%;display:block}figcaption{font-size:12px;color:#999}.none{border:1px dashed #555;padding:20px}</style>', `<h1>Real-GPU kit ${date}: frames to look at</h1><p>${run.renderer || ''}. Left to right: this machine on WebGL2, this machine on WebGPU, the software-GL reference of the repository. Nothing here is scored; the scored rows are in the report.</p>`];
    for (const l of look) { h.push(`<h2>${l.id}: ${l.title}</h2><p class="q">${l.question}</p>`); for (const f of l.files) h.push(`<h3>${f.shot}</h3><div class="row">${img(f.webgl2, 'WebGL2 (this machine)')}${img(f.webgpu, 'WebGPU (this machine)')}${img(f.softwareReference, 'software GL reference')}</div>`); }
    fs.mkdirSync(framesDir, { recursive: true }); fs.writeFileSync(path.join(framesDir, 'SHEET.html'), h.join('\n')); return true;
  }
}

const NOT_COVERED = [
  'Frame time and picture on a PHONE (mobile GPU, mediump precision, thermal throttling, touch): needs the phone; this kit measures the desktop GPU it runs on.',
  'Other vendors and drivers than the machine it runs on: run the kit once per machine (NVIDIA, AMD, Intel, Apple).',
  'Safari and Firefox (the kit drives Google Chrome).',
  'A 10-minute soak on hardware (tools/accept/run_eight.mjs --soak-seconds 600 does that for the site).',
  'The listening review of the sound (nothing here plays audio to a person).',
];

function renderMd(d) {
  const L = [`# Real-GPU kit run ${d.date}`, '', `**OVERALL: ${d.overall}**${d.overallWhy.length ? ' (' + d.overallWhy.join('; ') + ')' : ''}`, '',
    `Renderer: ${d.renderer || 'none'}; Chrome ${d.browser || '?'}; WebGPU adapter: ${d.webgpuAdapter || 'none'}; ${d.platform}; node ${d.node}. Counts: ${d.counts.pass} PASS, ${d.counts.fail} FAIL, ${d.counts.notRun} NOT-RUN. Thresholds: ${d.thresholdsFile} (not changed by this kit).`, '',
    '| Status | Check | Detail |', '|---|---|---|'];
  for (const r of d.rows) L.push(`| ${r.status} | ${r.id} ${r.title.replace(/\|/g, '/')} | ${String(r.detail).replace(/\|/g, '/').slice(0, 400)} |`);
  L.push('', '## Owner look (not scored)', '');
  for (const l of d.ownerLook) L.push(`- **${l.id}** ${l.title}: ${l.question}`);
  L.push('', d.sheet ? `Contact sheet: \`${d.sheet}\`.` : '', '', '## Not covered by any row here', '', ...d.notCoveredByAnyRowHere.map((x) => '- ' + x), '');
  return L.join('\n');
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main(process.argv.slice(2)).then((c) => process.exit(c ?? 0), (e) => { console.error('real-GPU kit crashed: ' + (e && e.stack || e)); process.exit(2); });
}
