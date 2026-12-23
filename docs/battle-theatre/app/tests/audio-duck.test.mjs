// Masking duck of the audio host: pure level function plus graph wiring on a mock context. (Sibling of audio-host.test.mjs, which has the harness.)
// [original header follows] sound is off until started, the mixer (master / music / effects / voices / mute), the DEC-001 setting with all
// options, the causal clock (no sound from the future after a scrub, pause, speed change), node and context release, and offline rendering of the mix.
// Nothing here is listening: it checks numbers, graph wiring on a mock context, and offline renders. Sound quality is in BROWSER-VERIFICATION-LIST-AUDIO.md.
//   node --test docs/battle-theatre/app/tests/audio-host.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), APP = path.resolve(here, '..'), D = path.join(APP, 'data/audio3d/');
const imp = (f) => import(pathToFileURL(path.join(APP, f)).href);
const J = (f) => JSON.parse(fs.readFileSync(path.join(D, f), 'utf8'));
const H = await imp('src/audio-host.mjs'), Off = await imp('src/audio3d/offline.mjs'), Ph = await imp('src/audio3d/physics.mjs'), Cat = await imp('src/audio3d/catalog.mjs');
const DATA = { sources: J('sources.json'), commands: J('commands.json'), calls: J('calls.json') };
const memStore = () => { const m = new Map(); return { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)), m }; };
const WX = { tempF: 79, wind: { mph: [2, 6] }, precip: { kind: 'none', intensity: 0 } };

function mockContext() {
  const log = { nodes: [], sources: [], conn: [], started: [], stopped: 0, closed: 0 };
  const param = (v = 0) => ({ value: v, target: undefined, setValueAtTime() { }, linearRampToValueAtTime() { }, setTargetAtTime(x) { this.target = x; }, cancelScheduledValues() { } });
  const node = (extra = {}) => { const n = { listeners: [], connect(d) { log.conn.push([n, d]); return d; }, disconnect() { n.disconnected = true; }, addEventListener(t, f) { if (t === 'ended') n.listeners.push(f); }, ...extra }; log.nodes.push(n); return n; };
  const ctx = { sampleRate: 44100, currentTime: 100, state: 'running', outputLatency: 0.04, baseLatency: 0.01, destination: node({ isDest: true }),
    createGain() { return node({ gain: param(1) }); }, createConvolver() { return node({ buffer: null }); }, createDynamicsCompressor() { return node({ threshold: param(), knee: param(), ratio: param(), attack: param(), release: param() }); }, createWaveShaper() { return node({ curve: null, oversample: 'none' }); },
    createBuffer(ch, n, sr) { const d = new Float32Array(n); return { numberOfChannels: ch, length: n, sampleRate: sr, duration: n / sr, getChannelData: () => d, copyToChannel(a) { d.set(a); } }; },
    createBufferSource() { const s = node({ buffer: null, loop: false, playbackRate: param(1), isSrc: true, start(t, o) { log.started.push({ t, o }); s.didStart = true; }, stop() { log.stopped++; s.didStop = true; }, onended: null }); log.sources.push(s); return s; },
    createBiquadFilter() { return node({ type: '', frequency: param(), Q: param() }); }, createPanner() { return node({ positionX: param(), positionY: param(), positionZ: param(), panningModel: '' }); }, createStereoPanner() { return node({ pan: param() }); },
    getOutputTimestamp() { return { contextTime: ctx.currentTime }; }, resume: async () => { ctx.state = 'running'; }, suspend: async () => { ctx.state = 'suspended'; }, close: async () => { ctx.state = 'closed'; log.closed++; } };
  return { ctx, log };
}
const fakeBus = () => { const h = new Map(); return { on(n, f) { (h.get(n) || h.set(n, []).get(n)).push(f); }, off(n, f) { const a = h.get(n) || []; const i = a.indexOf(f); if (i >= 0) a.splice(i, 1); }, emit(n, ...a) { for (const f of [...(h.get(n) || [])]) f(...a); }, count: (n) => (h.get(n) || []).length }; };
const frame = (tS, o = {}) => ({ t: tS / 60, playing: true, speed: 1, dt: 0.1, cam: { x: 0, y: 3, z: 0, yaw: 0 }, weather: WX, ...o });
const P = (x, z = 0, y = 1.5) => new Float32Array([x, y, z]), DIR = new Float32Array([1, 0, 0]);
async function mk(o = {}) {
  const { ctx, log } = mockContext(), bus = fakeBus(), storage = memStore();
  const host = { createContext: () => ctx, bus, audioData: DATA, storage, ...o }; const A = H.init(host); return { A, ctx, log, bus, storage, host };
}
const clean = () => H.dispose();


test('duckLevel: no duck for quiet voices, full duck (about -8 dB) for loud ones, monotone in between', () => {
  assert.equal(H.duckLevel(0), 1); assert.equal(H.duckLevel(0.001), 1); assert.equal(H.duckLevel(0.5), H.DUCK_FLOOR); assert.equal(H.duckLevel(1), H.DUCK_FLOOR);
  let prev = 1; for (let db = -36; db <= -8; db += 1) { const l = H.duckLevel(10 ** (db / 20)); assert.ok(l <= prev + 1e-12 && l >= H.DUCK_FLOOR); prev = l; }
  assert.ok(Math.abs(20 * Math.log10(H.DUCK_FLOOR) + 8) < 0.1, 'the floor is about -8 dB');
});
test('duckPeak counts a voice only while it reaches the listener (arrival time, after the delay), not when it was fired', () => {
  const list = [{ at: 110, peak: 0.6 }, { at: 100, peak: 0.9 }]; assert.equal(H.duckPeak(list, 100.1), 0.9); assert.equal(H.duckPeak(list, 105), 0, 'nothing sounds at 105'); assert.equal(H.duckPeak(list, 109.97), 0.6); assert.equal(H.duckPeak(list, 99), 0, 'the report has not arrived yet at 99');
  // a gun 3.4 km away fired at t=100 arrives about 10 s later (distance / speed of sound): the duck follows the arrival
  const d = 3400, c = 343, arrive = 100 + d / c; assert.equal(H.duckPeak([{ at: arrive, peak: 0.8 }], 100.5), 0); assert.equal(H.duckPeak([{ at: arrive, peak: 0.8 }], arrive), 0.8);
});
test('wiring: the beds pass through the duck gain, a near gun pulls it down when its report arrives, it releases, and music, voices and the gun itself are not on it', async () => {
  const { A, log, bus } = await mk(); await A.start(); const eng = A.audio.engine, m = A.mixer; assert.ok(m.beds, 'a beds gain exists'); assert.equal(m.beds.gain.value, 1);
  const into = (a, b) => log.conn.some(([x, y]) => x === a && y === b); assert.ok(into(m.beds, m.chan.effects), 'beds feed the effects channel');
  assert.equal(into(m.beds, m.chan.music) || into(m.beds, m.chan.voices), false);
  A.update(frame(6000)); assert.equal(A.duckLevelNow, 1, 'quiet: no duck');
  bus.emit('fire', 'CS-ART-1', 0, 6000.1, 'cannon', P(60, 0), DIR, { weaponId: 'napoleon_12pdr_m1857', round: 'shell' }); A.update(frame(6000.1));
  A.update(frame(6000.4)); assert.ok(A.duckLevelNow < 1, `a near gun ducks the beds (${A.duckLevelNow})`); assert.ok(A.duckLevelNow >= H.DUCK_FLOOR); assert.ok(m.beds.gain.target <= A.duckLevelNow + 1e-9);
  for (let t = 6001; t < 6006; t += 0.5) A.update(frame(t)); assert.equal(A.duckLevelNow, 1, 'released when the report has passed'); assert.equal(A.stats.causalityViolations, 0); clean();
});
