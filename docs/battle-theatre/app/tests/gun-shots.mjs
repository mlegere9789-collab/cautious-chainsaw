// Harness (not a gate): the real shell with the real crowd on software rendering (SwiftShader), the camera stood beside a battery of XII Corps that serves guns on the morning of July 3,
// and the picture taken at chosen seconds around a shot of its gunner: the unlimber, the cycle, the shot and the recoil, the canister range; then the same piece with a man down and with the enemy on it (a staging of the
// driver's own animator: the segments and falls are set on the animator, nothing is added to the layer).
//   tools/horde/bench.sh node docs/battle-theatre/app/tests/gun-shots.mjs <outDir> [webgl2|webgpu] [--w=800] [--h=450] [--entry-timeout=1500]
import fs from 'node:fs'; import path from 'node:path';
import { chromium } from '../../../../node_modules/playwright-core/index.mjs';
import { serve } from '../tools/serve.mjs';
import { encodePng, chromeArgs, HOOKS } from './weather3d-gpu-lib.mjs';
const args = process.argv.slice(2), flag = (k, d) => { const a = args.find(x => x.startsWith('--' + k + '=')); return a ? a.slice(k.length + 3) : d; };
const pos = args.filter(a => !a.startsWith('--')), out = path.resolve(pos[0] || '.'), api = pos[1] === 'webgpu' ? 'webgpu' : 'webgl2', W = +flag('w', 800), H = +flag('h', 450), ENTRY_MS = +flag('entry-timeout', 1500) * 1000;
fs.mkdirSync(out, { recursive: true });
const t00 = Date.now(), say = (...a) => console.log(((Date.now() - t00) / 1000).toFixed(0).padStart(5) + 's', ...a), logs = [];
const srv = await serve(0), port = srv.address().port, url = `http://127.0.0.1:${port}/app/index.html?history=real&api=${api}&structures=off&fx=off&ext=off`;
let browser;
try {
  browser = await chromium.launch({ channel: 'chrome', headless: true, args: chromeArgs(false) });
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 }); await ctx.addInitScript(HOOKS, { realCanvas: false, trace: false }); ctx.setDefaultTimeout(0);
  const page = await ctx.newPage(); page.on('console', m => logs.push(m.type() + ': ' + m.text())); page.on('pageerror', e => logs.push('pageerror: ' + e.message));
  await page.goto(url, { waitUntil: 'load', timeout: 300000 }); await page.evaluate(() => document.querySelector('[data-bt-enter]').click());
  await page.waitForFunction(() => window.btApp && (window.btApp.ready || document.querySelector('.loading-card .fail')), null, { timeout: ENTRY_MS, polling: 1000 });
  say('entered');
  const info = await page.evaluate(async () => {
    const a = window.btApp, th = a.theatre, host = th.host, R = host.R, { minOf } = await import('/app/src/clock.mjs'), { soldierPlace } = await import('/render/prototype/src/world.mjs');
    const grabGL = () => { const gl = R.gl, w = R.W, h = R.H, px = new Uint8Array(w * h * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px); const o = new Uint8Array(w * h * 4); for (let y = 0; y < h; y++) o.set(px.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4); return Promise.resolve({ w, h, data: o }); };
    const grabGPU = () => { const d = R.dev, tex = R.ctx.getCurrentTexture(), w = tex.width, h = tex.height, bpr = Math.ceil(w * 4 / 256) * 256, buf = d.createBuffer({ size: bpr * h, usage: GPUBufferUsage.COPY_DST | GPUBufferUsage.MAP_READ }), enc = d.createCommandEncoder();
      enc.copyTextureToBuffer({ texture: tex }, { buffer: buf, bytesPerRow: bpr }, [w, h]); d.queue.submit([enc.finish()]);
      return buf.mapAsync(GPUMapMode.READ).then(() => { const src = new Uint8Array(buf.getMappedRange()), o = new Uint8Array(w * h * 4), bgra = /^bgra/.test(tex.format); for (let y = 0; y < h; y++) o.set(src.subarray(y * bpr, y * bpr + w * 4), y * w * 4); if (bgra) for (let i = 0; i < o.length; i += 4) { const t = o[i]; o[i] = o[i + 2]; o[i + 2] = t; } buf.unmap(); buf.destroy(); return { w, h, data: o }; }); };
    const orig = host.frame.bind(host); host.frame = (t, cam) => { const r = orig(t, cam); if (window.__grab) { window.__grab = false; window.__grabP = host.api === 'webgpu' ? grabGPU() : grabGL(); } return r; };
    th.setPlaying(false); th.controls.flight = null; const T0 = minOf(7, 3, 4, 40); a.setTime(T0); await a.frames(6);
    const crowd = host.crowd, D = crowd.driver, st = a.stage, w = st.w, nL = a.layer.units.length; let pick = -1, seg = null;
    for (let ui = nL; ui < w.units.length && pick < 0; ui++) { const sg = D._segsOf(ui); const s = sg.find((s, i) => s.activity === 'serve_guns' && s.plan && s.plan.round && s.t0 <= T0 * 60 && T0 * 60 < (i + 1 < sg.length ? sg[i + 1].t0 : Infinity)); if (s) { pick = ui; seg = s; } }
    if (pick < 0) throw new Error('no serving piece at 04:40 on July 3');
    const ua = D.get(pick), plan = seg.plan; let k = 0; while (plan.shotTime(0, k) < T0 * 60 + 5) k++;
    const ts = plan.shotTime(0, k);
    window.__sub = { pick, id: D.unitId(pick), t0: seg.t0, round: plan.round, target: plan.target, origin: plan.origin, ts, T0 };
    window.__shot = async (o) => {         // o: dt seconds from the shot; D metres; ang degrees round the piece
      const t = (ts + o.dt) / 60; a.setTime(t); await a.frames(1);
      const u = w.units[pick], fi = u.first + 0, tmp = [0, 0, 0]; soldierPlace(w, fi, host.animT ?? 0, tmp); const hd = tmp[2];
      const gx = tmp[0], gz = tmp[1]; const ex = gx + Math.sin(hd + o.ang * Math.PI / 180) * o.D, ez = gz + Math.cos(hd + o.ang * Math.PI / 180) * o.D, ey = th.T.h(ex, ez) + o.eye, ty = th.T.h(gx, gz) + 1.0;
      th.controls.flyTo({ x: ex, y: ey, z: ez, yaw: Math.atan2(gx - ex, gz - ez), pitch: Math.atan2(ty - ey, Math.hypot(gx - ex, gz - ez)), fov: 55 }, 0);
      await a.frames(2); window.__grab = true; await a.frames(2); const pic = await window.__grabP; let b = ''; const d = pic.data; for (let i = 0; i < d.length; i += 0x8000) b += String.fromCharCode.apply(null, d.subarray(i, i + 0x8000));
      return { w: pic.w, h: pic.h, px: btoa(b), animT: host.animT, state: [0, 1, 4, 8].map(q => ua.gunState(q, ts + o.dt)) };
    };
    window.__stage = async (what) => {      // stage the animator only (the layer is untouched): nothing is added, the nine figures stay nine
      const t = ts, segs = D._segsOf(pick).map(s => ({ ...s }));
      if (what === 'fall') { const fT = new Float64Array(9).fill(Infinity), fate = new Uint8Array(9); fT[1] = t - 3; fT[4] = t - 2; fT[7] = t - 1; fate[4] = 1; ua.setFalls(fT, fate); }
      if (what === 'melee') { const i = segs.findIndex(s => s === seg || (s.t0 === seg.t0 && s.activity === 'serve_guns')); const m = { ...segs[i], activity: 'melee', plan: undefined, t0: t - 20, t1: t + 60 }; ua.setSegments([m]); }
    };
    return window.__sub;
  });
  say('piece', JSON.stringify(info));
  const shot = async (name, o) => { const r = await page.evaluate(o => window.__shot(o), o); const b = Buffer.from(r.px, 'base64'); fs.writeFileSync(path.join(out, name + '.png'), encodePng(r.w, r.h, new Uint8Array(b.buffer, b.byteOffset, b.length))); say(name, 'states', r.state.join(','), 'animT', r.animT); };
  for (const [n, dt] of [['a-unlimber', info.t0 - info.ts + 4], ['b-sponge', -22], ['c-point', -5], ['d-fire', 0.15], ['e-recoil', 0.45], ['f-runup', 1.6]]) await shot(n, { dt, D: 12, ang: 120, eye: 2.2 });
  await shot('g-wide', { dt: 0.4, D: 40, ang: 100, eye: 5 });
  await page.evaluate(() => window.__stage('fall')); await shot('h-casualty', { dt: 0.2, D: 12, ang: 120, eye: 2.2 });
  await page.evaluate(() => window.__stage('melee')); await shot('i-melee', { dt: 0.5, D: 12, ang: 120, eye: 2.2 });
  fs.writeFileSync(path.join(out, 'console.log'), logs.join('\n'));
} catch (e) { console.error(e); fs.writeFileSync(path.join(out, 'console.log'), logs.join('\n') + '\n' + String(e.stack)); process.exitCode = 1; } finally { if (browser) await browser.close(); srv.close(); }
