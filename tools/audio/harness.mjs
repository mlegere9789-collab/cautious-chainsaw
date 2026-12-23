// In-page renderer for the audio audit. Runs in headless Chromium, loaded by render_scenes.mjs. Everything is rendered with an OfflineAudioContext (48 kHz, stereo, float)
// through the SHIPPED code (src/audio3d: createAudio3D -> planner -> Audio3DEngine graph with the master limiter) so the measurements are of what the page would output.
// It never uses Math.random: the site code that does is run with a seeded generator so a re-run gives identical samples.
import { createAudio3D, createBank, SOUNDS, ambientState } from '/docs/battle-theatre/app/src/audio3d/index.mjs';
import { hash3, strSeed } from '/docs/battle-theatre/app/src/audio3d/rng.mjs';

const SR = 48000;
const DATA_URL = new URL('/docs/battle-theatre/app/data/audio3d/', location.href).href;

function b64(f32) {
  const u8 = new Uint8Array(f32.buffer, f32.byteOffset, f32.byteLength); let s = ''; const CH = 0x8000;
  for (let i = 0; i < u8.length; i += CH) s += String.fromCharCode.apply(null, u8.subarray(i, i + CH));
  return btoa(s);
}
function interleave(ab) {
  const ch = ab.numberOfChannels, n = ab.length, o = new Float32Array(n * ch);
  for (let c = 0; c < ch; c++) { const d = ab.getChannelData(c); for (let i = 0; i < n; i++) o[i * ch + c] = d[i]; }
  return { channels: ch, data: o };
}
function pack(name, ab, meta = {}) { const { channels, data } = interleave(ab); let pk = 0; for (let i = 0; i < data.length; i++) { const a = Math.abs(data[i]); if (a > pk) pk = a; } return { name, sr: ab.sampleRate, channels, frames: ab.length, b64: b64(data), peakLin: pk, meta }; }
const unit01 = (a, b) => (hash3(strSeed(String(a)), b >>> 0, 77) >>> 0) / 4294967296;
function mulberry32(a) { return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// ------------------------------------------------------------------------------------------------- dry bank buffers
export async function bankDry() {
  const load = async (n) => { try { const r = await fetch(DATA_URL + n); return r.ok ? await r.json() : null; } catch { return null; } };
  const data = { commands: await load('commands.json'), calls: await load('calls.json'), sources: await load('sources.json') };
  const bank = createBank({ sr: SR, data }), out = [];
  const phrase = ((data.commands && data.commands.phrases) || [])[0];
  for (const [id, s] of Object.entries(SOUNDS)) {
    for (let v = 0; v < s.variants; v++) {
      const extra = id === 'voice.command' && phrase ? { words: phrase.words } : {};
      let r = null, err = null;
      try { r = bank.get(id, v, extra); } catch (e) { err = String(e && e.message || e); }
      if (!r || !r.buf) { out.push({ name: `${id}#${v}`, soundId: id, variant: v, none: true, err }); continue; }
      const ab = new AudioBuffer({ length: r.buf.length, sampleRate: SR, numberOfChannels: 1 }); ab.copyToChannel(r.buf, 0);
      out.push({ ...pack(`${id}#${v}`, ab, { soundId: id, variant: v, family: s.family, kind: s.kind, loop: !!r.loop, mainAtSamples: r.mainAtSamples || 0, peakDb1m: s.peakDb1m }) });
    }
  }
  return out;
}

// ------------------------------------------------------------------------------------------------- engine scenes
const WX = {
  day81: { tempF: 81, precip: { kind: 'none', intensity: 0 } },            // 2 July 14:00 Jacobs reading (secondary, weather_timeline.json)
  hot87: { tempF: 87, precip: { kind: 'none', intensity: 0 } },            // 3 July 14:00
  night76: { tempF: 76, precip: { kind: 'none', intensity: 0 } },          // 2 July 21:00
  windy: { tempF: 81, wind: { mph: [8, 8] }, precip: { kind: 'none', intensity: 0 } },
  rain: { tempF: 74, precip: { kind: 'rain', intensity: 0.5 } },
};
const LISTENER = { pos: [0, 1.6, 0], vel: [0, 0, 0], yaw: 0, hAbove: 1.6 };

async function mkScene(durS, wx, band, minOfDay, { hrtf = false } = {}) {
  const ctx = new OfflineAudioContext(2, Math.round(durS * SR), SR);
  const audio = await createAudio3D({ ctx, baseUrl: DATA_URL, woods: false, budget: hrtf ? {} : { hrtfVoices: 0 } });   // hrtfVoices 0: every voice takes the equal-power + ITD path (see the HRTF note below)
  audio.update({ battleNow: 0, warp: 1, listener: LISTENER, weather: wx, sun: { band }, min: minOfDay });
  const o = window.auditOpts || {};     // experiments only (never set by the audit itself): window.auditOpts = { oversample: 'none'|'2x'|'4x', bypassCeiling: true }
  if (o.oversample && audio.engine.ceiling) audio.engine.ceiling.oversample = o.oversample;
  if (o.noReverb) audio.engine.reverbIn.disconnect();
  if (o.noFolded) audio.engine.scheduleFoldedBed = () => {};
  if (o.bypassCeiling && audio.engine.limiter) { audio.engine.limiter.disconnect(); audio.engine.limiter.connect(ctx.destination); }
  return { ctx, audio };
}
// pump progressively (once per second of battle time, as the page does each frame) so the engine's run-time voice cap sees what it would see live
function pumpSchedule(ctx, audio, durS, wx, band, minOfDay, plansOut) {
  const seen = new Set(), take = (r) => { if (!r || seen.has(r)) return; seen.add(r); if (r.voices) for (const v of r.voices) plansOut.push(v); if (r.folded) plansOut.folded = (plansOut.folded || 0) + r.folded.length; };  // pump() returns the last allocation again when nothing is due
  take(audio.pump(30));
  for (let t = 1; t < durS; t += 1) ctx.suspend(t).then(() => { try { audio.update({ battleNow: t, warp: 1, listener: LISTENER, weather: wx, sun: { band }, min: minOfDay }); take(audio.pump(30)); } catch (e) { plansOut.errors = (plansOut.errors || []).concat(String(e && e.stack || e)); } finally { ctx.resume(); } });   // a throw must never leave the context suspended
}
const summ = (plans) => plans.map((p) => ({ soundId: p.soundId, distance: +p.distance.toFixed(2), tFire: p.tFire, tArrive: +p.tArrive.toFixed(5), delay: +p.delay.toFixed(5), levelDb: +p.levelDb.toFixed(2), variant: p.variant, gainLin: p.gainLin, fc: +p.filter.fc.toFixed(1), stages: p.filter.stages, panner: p.panner }));

let ONLY = null;
async function shotScene({ name, weapon, d, n = 1, front = 0, spread = 0, t0 = 1, wx = WX.hot87, band = 0, min = 840, tail = 5, soundId = null, y = 1.5, event = null }) {
  if (ONLY && !ONLY.includes(name)) return { name, skipped: true };
  const c0 = 331.3 * Math.sqrt(1 + ((wx.tempF - 32) * 5 / 9) / 273.15);
  const dur = t0 + spread + d / c0 + tail;
  const { ctx, audio } = await mkScene(dur, wx, band, min);
  for (let i = 0; i < n; i++) {
    const z = n > 1 ? (unit01(name + 'z', i) - 0.5) * front : 0, dx = d + (n > 1 ? (unit01(name + 'x', i) - 0.5) * 20 : 0), t = t0 + unit01(name + 't', i) * spread;
    if (event) audio.onEvent({ ...event, id: 1000 + i, t, x: dx, y, z });
    else audio.onFire(`${name}-u`, i, t, weapon, [dx, y, z], [-1, 0, 0]);
  }
  const plans = []; pumpSchedule(ctx, audio, dur, wx, band, min, plans);
  const ab = await ctx.startRendering();
  const atm = audio.planner.atmosphere;
  return pack(name, ab, { kind: 'scene', weapon, distanceM: d, shooters: n, tFire0: t0, fireSpreadS: spread, tempF: wx.tempF, c: atm.c, cEff: atm.cEff, expectedDelayS: d / atm.c, plans: summ(plans.slice(0, 400)), plansCount: plans.length, folded: plans.folded || 0, status: audio.status().text });
}


// A delay probe: the shot is replaced by a 2 ms Hann pulse (a recording registered under the musket id, mainAtSamples 0), so the arrival time of what comes out of the Web Audio graph is
// measurable to the millisecond whatever the attack of a synthesized shot is. Same planner, same graph, same filters and panner as a real shot.
async function probeScene({ name, d, wx, hrtf = false }) {
  if (ONLY && !ONLY.includes(name)) return { name, skipped: true };
  const c0 = 331.3 * Math.sqrt(1 + ((wx.tempF - 32) * 5 / 9) / 273.15), dur = 1 + d / c0 + 0.6;
  const { ctx, audio } = await mkScene(dur, wx, 0, 840, { hrtf });
  const n = Math.round(0.002 * SR), imp = new Float32Array(n); for (let i = 0; i < n; i++) imp[i] = 0.5 * (1 - Math.cos(2 * Math.PI * i / (n - 1)));
  audio.setRecordings(new Map([['arms.rifle_musket', [{ buf: imp, ledgerId: 'PROBE', mainAtSamples: 0 }]]]));
  audio.onFire(name, 0, 1.0, 'rifle_musket', [d, 1.5, 0], [-1, 0, 0]);
  const plans = []; pumpSchedule(ctx, audio, dur, wx, 0, 840, plans);
  const ab = await ctx.startRendering(), atm = audio.planner.atmosphere;
  return pack(name, ab, { kind: 'probe', hrtf, distanceM: d, tFire0: 1.0, tempF: wx.tempF, c: atm.c, expectedDelayS: Math.hypot(d, 1.5 - 1.6) / atm.c, plans: summ(plans) });
}

async function bedScene({ name, wx, band, min, beds, dur = 40, thunder = null }) {
  if (ONLY && !ONLY.includes(name)) return { name, skipped: true };
  const { ctx, audio } = await mkScene(dur, wx, band, min);
  const atm = audio.planner.atmosphere, amb = ambientState(wx, { band }, atm), used = [];
  const map = [['insects', 'amb.insects'], ['birds', 'amb.birds'], ['rain', 'amb.rain'], ['wind', 'amb.wind']];
  for (const [k, id] of map) { const b = amb[k]; if (b && beds.includes(k)) { const on = !!b.on && b.levelDb > 0; audio.engine.setBed(k, id, on, b.levelDb); used.push({ bed: k, on, levelDb: b.levelDb }); } }
  if (thunder) audio.onEvent({ type: 'move', soundId: 'amb.thunder', id: 5, t: 2, x: thunder, y: 50, z: 0 });
  const plans = []; pumpSchedule(ctx, audio, dur, wx, band, min, plans);
  const ab = await ctx.startRendering();
  return pack(name, ab, { kind: 'bed', mayBeSilent: !used.some((u) => u.on) && !thunder, beds: used, ambientFloorDb: amb.ambientFloorDb, bedLoopSeconds: { insects: 12, birds: 14, rain: 10, wind: 12 }, analyseFromS: 8, plans: summ(plans) });
}

export async function engineScenes(which = null) {
  ONLY = which;
  const defs = [
    ...[100, 500, 2000].map((d) => () => shotScene({ name: `musket-single-${d}m`, weapon: 'rifle_musket', d })),
    ...[100, 500, 2000].map((d) => () => shotScene({ name: `volley-300men-${d}m`, weapon: 'rifle_musket', d, n: 300, front: 200, spread: 0.4 })),
    ...[500, 2000, 5000].map((d) => () => shotScene({ name: `napoleon-single-${d}m`, weapon: 'napoleon_12pdr', d, y: 2 })),
    () => shotScene({ name: 'parrott20-single-1000m', weapon: 'parrott_20pdr', d: 1000, y: 2 }),
    () => shotScene({ name: 'battery-12guns-1000m', weapon: 'napoleon_12pdr', d: 1000, n: 12, front: 150, spread: 0.6, y: 2 }),
    () => shotScene({ name: 'cannonade-150guns-1500m', weapon: 'napoleon_12pdr', d: 1500, n: 150, front: 2000, spread: 20, y: 2, tail: 10 }),
    // near field and stress: where the master chain is most likely to overload
    () => shotScene({ name: 'near-musket-10m', weapon: 'rifle_musket', d: 10 }),
    () => shotScene({ name: 'near-musket-30m', weapon: 'rifle_musket', d: 30 }),
    () => shotScene({ name: 'near-napoleon-30m', weapon: 'napoleon_12pdr', d: 30, y: 2 }),
    () => shotScene({ name: 'near-battery-12guns-30m', weapon: 'napoleon_12pdr', d: 30, n: 12, front: 100, spread: 0.3, y: 2 }),
    () => shotScene({ name: 'near-volley-1000men-30m', weapon: 'rifle_musket', d: 30, n: 1000, front: 300, spread: 0.5 }),
    () => bedScene({ name: 'ambience-day', wx: WX.day81, band: 0, min: 840, beds: ['insects', 'birds', 'rain', 'wind'] }),
    () => bedScene({ name: 'ambience-day-windy', wx: WX.windy, band: 0, min: 840, beds: ['insects', 'birds', 'rain', 'wind'] }),
    () => bedScene({ name: 'ambience-dawn', wx: WX.day81, band: 1, min: 330, beds: ['insects', 'birds', 'rain', 'wind'] }),
    () => bedScene({ name: 'ambience-night', wx: WX.night76, band: 4, min: 1290, beds: ['insects', 'birds', 'rain', 'wind'] }),
    () => bedScene({ name: 'ambience-rain', wx: WX.rain, band: 0, min: 840, beds: ['insects', 'birds', 'rain', 'wind'] }),
    () => bedScene({ name: 'thunder-3000m', wx: WX.rain, band: 0, min: 1080, beds: [], dur: 25, thunder: 3000 }),
    () => shotScene({ name: 'signal-drum-300m', event: { type: 'signal', instrument: 'drum' }, d: 300, tail: 6, weapon: null }),
    () => shotScene({ name: 'crowd-cheer-500-men-400m', event: { type: 'crowd', kind: 'cheer', men: 500 }, d: 400, tail: 6, weapon: null }),
    () => shotScene({ name: 'horse-whinny-100m', event: { type: 'move', soundId: 'horse.whinny' }, d: 100, tail: 4, weapon: null }),
  ];
  const T = (f) => ({ tempF: f, precip: { kind: 'none', intensity: 0 } });
  defs.unshift(...[50, 100, 500, 1000, 2000, 5000].map((d) => () => probeScene({ name: `probe-delay-${d}m-87F`, d, wx: WX.hot87 })), ...[500, 2000].flatMap((d) => [50, 68].map((f) => () => probeScene({ name: `probe-delay-${d}m-${f}F`, d, wx: T(f) }))));
  const out = [];
  for (const f of defs) {
    let r, tries = 0;
    // Chromium's HRTF panner can render silence in an OfflineAudioContext while its database is still loading in the background (observed in this audit: the same scene silent on one run and
    // full level on the next). A scene that must contain sound and comes back silent is rendered again (up to 4 attempts) and the number of attempts is recorded in the report.
    for (; tries < 4; tries++) {
      try { r = await Promise.race([f(), new Promise((_, rej) => setTimeout(() => rej(new Error('scene timed out after 240 s')), 240000))]); } catch (e) { r = { name: 'FAILED', error: String(e && e.stack || e) }; break; }
      if (r.skipped || r.peakLin > 0 || (r.meta && r.meta.mayBeSilent)) break;
      await new Promise((res) => setTimeout(res, 500));
    }
    if (r.meta) r.meta.renderAttempts = tries + 1;
    if (!r.skipped) out.push(r);
  }
  return out;
}

// ------------------------------------------------------------------------------------------------- the site's own code (immersive.html, the map bundle)
function offlineWith(dur) { return new OfflineAudioContext(2, Math.round(dur * SR), SR); }
/** The HRTF panner in an OfflineAudioContext: the same 100 m and 500 m pulse rendered `n` times with HRTF voices on. Chromium's output of this path varies from run to run (silent, a few percent, or full level), so the
 *  audit measures the engine on the equal-power path and reports this spread instead of a level. */
export async function hrtfStability(n = 6) {
  ONLY = null;
  const out = [];
  for (const d of [50, 100, 500]) {
    const runs = [];
    for (let k = 0; k < n; k++) { const r = await probeScene({ name: `hrtf-probe-${d}m-${k}`, d, wx: WX.hot87, hrtf: true }); runs.push(+r.peakLin.toFixed(5)); }
    const r0 = await probeScene({ name: `hrtf-probe-${d}m-basic-ref`, d, wx: WX.hot87, hrtf: false });
    out.push({ distanceM: d, hrtfPeaks: runs, equalPowerPeak: +r0.peakLin.toFixed(5) });
  }
  return out;
}

export async function siteScenes({ immersive, bundleJk, bundleUk }) {
  const out = [];
  const build = (volumePct, ctx, rnd) => {
    const M = Object.create(Math); M.random = rnd;
    const fakeDoc = { getElementById: () => ({ value: String(volumePct) }) }, fakeWin = { AudioContext: function () { return ctx; } };
    const body = `let audioCtx=null, masterGain=null, droneOsc=null; ${immersive.initAudio} ${immersive.cannonBoom} ${immersive.musketCrackle} return { initAudio, cannonBoom, musketCrackle };`;
    return new Function('Math', 'document', 'window', body)(M, fakeDoc, fakeWin);
  };
  const run = async (name, volumePct, dur, calls, meta, drone = true) => {
    const ctx = offlineWith(dur), f = build(volumePct, ctx, mulberry32(1863)); f.initAudio();
    if (!drone) { /* the drone oscillator cannot be removed from initAudio; the one-shot scenes are measured with it present and analysed on their own window */ }
    const fire = (c) => (c.fn === 'cannon' ? f.cannonBoom() : f.musketCrackle(c.n));
    for (const c of calls) { if (c.t === 0) fire(c); else ctx.suspend(c.t).then(() => { fire(c); ctx.resume(); }); }
    const ab = await ctx.startRendering(); return pack(name, ab, { kind: 'site', page: 'immersive.html', volumePct, calls, ...meta });
  };
  out.push(await run('site-immersive-drone-only-default', 55, 8, [], { note: 'initAudio drone: 55 Hz sine at 0.06 into master (slider 55 percent x 0.35)' }));
  out.push(await run('site-immersive-cannon-default', 55, 3, [{ t: 0.5, fn: 'cannon' }], { analyse: [0.5, 1.6], note: 'cannonBoom() at the default slider (drone present underneath)' }));
  out.push(await run('site-immersive-musket6-default', 55, 2, [{ t: 0.5, fn: 'musket', n: 6 }], { analyse: [0.5, 0.75] }));
  out.push(await run('site-immersive-cannon-max', 100, 3, [{ t: 0.5, fn: 'cannon' }], { analyse: [0.5, 1.6] }));
  const mix = [{ t: 0, fn: 'cannon' }, { t: 1.0, fn: 'musket', n: 6 }, { t: 2.0, fn: 'cannon' }, { t: 2.05, fn: 'musket', n: 6 }, { t: 2.1, fn: 'cannon' }, { t: 3.0, fn: 'musket', n: 6 }];
  out.push(await run('site-immersive-mix-default', 55, 6, mix, { note: 'three cannons and three crackles overlapping, default slider (worst case the page schedules: both fire in one tick)' }));
  out.push(await run('site-immersive-mix-max', 100, 6, mix, { note: 'same at slider 100 percent' }));
  // the map bundle's cannon button (jk)
  const ctx = offlineWith(2.5), rnd = mulberry32(1863), M = Object.create(Math); M.random = rnd;
  const fakeWin = { AudioContext: function () { return ctx; } };
  const jk = new Function('Math', 'window', `let r2=null,oT=true; ${bundleUk} ${bundleJk} return jk;`)(M, fakeWin);
  jk(); const ab = await ctx.startRendering(); out.push(pack('site-map-cannon-button-jk', ab, { kind: 'site', page: 'map bundle index-*.js (jk)', note: 'sawtooth sweep 60 to 20 Hz through a 200 Hz low-pass plus 0.15 s noise burst, straight to the destination (no master gain, no limiter)' }));
  return out;
}

// Chromium keeps its HRTF database alive only while a panner exists, and loads it on a background thread each time it is needed again; an offline render is far faster than real time, so a
// scene whose panners are the first ones created after the previous scene's were collected can render its direct path silent (this audit saw 0, 3 percent and full level for one scene on
// three runs). One live HRTF panner on a real-time context is kept for the life of the page, and the warm-up waits until an offline render through an HRTF panner is at full level.
const KEEP = [];
async function warmHrtf() {
  try { const kc = new AudioContext(), kp = kc.createPanner(); kp.panningModel = 'HRTF'; kp.positionX.value = 3; KEEP.push(kc, kp); } catch (e) { /* no real-time context: fall through to the offline warm-up only */ }
  for (let k = 0; k < 40; k++) {
    const c = new OfflineAudioContext(2, SR >> 1, SR), o = c.createOscillator(), p = c.createPanner(); p.panningModel = 'HRTF'; p.positionX.value = 3; o.connect(p); p.connect(c.destination); o.start();
    const ab = await Promise.race([c.startRendering(), new Promise((r) => setTimeout(() => r(null), 10000))]);
    if (ab) { const d = ab.getChannelData(1); let pk = 0; for (let i = 0; i < d.length; i++) pk = Math.max(pk, Math.abs(d[i])); if (pk > 0.5) return k; }
    await new Promise((r) => setTimeout(r, 250));
  }
  return -1;
}
window.hrtfWarmTries = await warmHrtf();
window.audit = { bankDry, engineScenes, siteScenes, hrtfStability, SR };
window.auditReady = true;
