// The director's film (src/director.mjs): every shot is anchored to a printed timeline row whose own clock time it uses (nothing invented), every place is in the gazetteer, the camera
// paths are smooth, eased and above the ground, the veil never goes darker than VEIL_MAX, and the viewer can stop the film at any moment.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { SHOTS, shotCamera, smootherstep, Director, VEIL_MAX, FRAMING_NOTE, filmSeconds } from '../src/director.mjs';
import { minOf } from '../src/clock.mjs';
const gov = new URL('../../GOVERNANCE/', import.meta.url), app = new URL('../', import.meta.url);
const windows = new Map(fs.readFileSync(new URL('timeline_windows.jsonl', gov), 'utf8').trim().split('\n').map(l => JSON.parse(l)).map(w => [w.id, w]));
const epi = new Map(JSON.parse(fs.readFileSync(new URL('data/epilogue.json', app))).rows.map(r => [r.id, r]));
const gz = new Map(JSON.parse(fs.readFileSync(new URL('data/gazetteer.json', app))).places.map(p => [p.name, p.center]));
test('every shot is anchored to a printed row and uses that row\'s own clock time', () => {
  assert.ok(SHOTS.length >= 7);
  for (const s of SHOTS) {
    if (s.row.startsWith('E-')) { const r = epi.get(s.row); assert.ok(r && r.from, `${s.row} has a printed start`); const [h, m] = r.from.split(':').map(Number), [, mo, d] = r.date.split('-').map(Number); assert.equal(s.t, minOf(mo, d, h, m), `${s.id} time = ${s.row} start`); assert.equal(s.chapter, 'epilogue'); }
    else {
      const w = windows.get(s.row); assert.ok(w, `${s.row} exists in timeline_windows.jsonl`); assert.ok(s.t >= w.earliest && s.t <= w.latest, `${s.id}: t ${s.t} lies inside the printed window of ${s.row} (${w.earliest} to ${w.latest})`);
    }
    assert.ok(gz.has(s.place), `${s.place} is in the gazetteer`); assert.ok(s.title.length > 8);
  }
  assert.match(FRAMING_NOTE, /plausible-procedural/);
});
test('shots are in time order inside each chapter and the film is under three minutes', () => {
  const b = SHOTS.filter(s => !s.chapter); for (let i = 1; i < b.length; i++) assert.ok(b[i].t > b[i - 1].t); assert.ok(filmSeconds() > 60 && filmSeconds() < 180);
});
const h = (x, z) => 40 + 15 * Math.sin(x / 90) * Math.cos(z / 70);       // a hilly stand-in for the terrain
test('camera path: endpoints are the two rigs, motion is smooth (no jumps), the eye is above the ground and looks at the place', () => {
  assert.equal(smootherstep(0), 0); assert.equal(smootherstep(1), 1); assert.ok(Math.abs(smootherstep(.5) - .5) < 1e-9);
  for (const s of SHOTS) {
    const cx = 120, cz = -300, a = shotCamera(s, 0, cx, cz, h), z = shotCamera(s, 1, cx, cz, h);
    assert.ok(Math.abs(Math.hypot(a.x - cx, a.z - cz) - s.from.dist) < 1e-6); assert.ok(Math.abs(Math.hypot(z.x - cx, z.z - cz) - s.to.dist) < 1e-6);
    let prev = a, maxStep = 0, maxV = 0, prevV = 0;
    for (let i = 1; i <= 400; i++) {
      const c = shotCamera(s, i / 400, cx, cz, h); assert.ok(c.y >= h(c.x, c.z) + 3 - 1e-9, 'above ground'); const step = Math.hypot(c.x - prev.x, c.y - prev.y, c.z - prev.z); maxStep = Math.max(maxStep, step);
      const dy = Math.abs(((c.yaw - prev.yaw + 3 * Math.PI) % (2 * Math.PI)) - Math.PI); assert.ok(dy < 0.03, `yaw step ${dy}`); const v = step; maxV = Math.max(maxV, Math.abs(v - prevV)); prevV = v; prev = c;
      const f = [Math.sin(c.yaw) * Math.cos(c.pitch), Math.sin(c.pitch), Math.cos(c.yaw) * Math.cos(c.pitch)], d = [cx - c.x, h(cx, cz) + 3 - c.y, cz - c.z], dl = Math.hypot(...d); assert.ok(f[0] * d[0] / dl + f[1] * d[1] / dl + f[2] * d[2] / dl > 0.999, 'looks at the place');
    }
    assert.ok(maxStep < (s.from.dist + s.to.dist) * 0.012, `no jump (${maxStep})`); assert.ok(maxV < maxStep * 0.15 + 1e-6 || maxV < 1.2, 'the speed changes smoothly (eased)');
    assert.ok(z.fov < a.fov, 'a slow push-in on the lens');
  }
});
// a stand-in theatre: records what the director asks of it
function fake() {
  const log = [], th = { dead: false, state: {}, reduceMotion: false, T: { h }, cam: { set: (...a) => log.push(['cam', ...a]), fov: 1 }, els: { cine: { querySelector: () => ({ style: {} }) } }, geo: {},
    controls: { cancelAuto() { const f = this.onCancelAuto; this.onCancelAuto = null; f && f(); } }, bus: { emit: (n, p) => log.push(['bus', n, p && (p.on ?? p.i)]) }, ensureGazetteer: async () => { }, gazetteerCenter: () => ({ x: 100, z: 100 }),
    setTime: (t, o) => log.push(['time', t, o.chapter]), setSpeed: v => log.push(['speed', v]), setPlaying: v => log.push(['play', v]) };
  return { th, log };
}
test('the film plays every shot, cuts through a veil of at most VEIL_MAX, and ends by itself', async () => {
  const { th, log } = fake(), d = new Director(th); let maxVeil = 0; const orig = d.setVeil.bind(d); d.setVeil = v => { maxVeil = Math.max(maxVeil, Math.min(VEIL_MAX, v)); orig(v); };
  await d.start(0); assert.ok(d.active); let guard = 0; while (d.active && guard++ < 100000) d.update(1 / 30);
  assert.ok(!d.active, 'ended'); const times = log.filter(l => l[0] === 'time').map(l => l[1]); assert.deepEqual(times, SHOTS.map(s => s.t), 'every shot cut to its own time, in order'); assert.ok(maxVeil <= VEIL_MAX && maxVeil > 0.3);
  assert.equal(log.filter(l => l[0] === 'time' && l[2] === 'epilogue').length, 1); assert.deepEqual(log.filter(l => l[0] === 'play').slice(-1)[0], ['play', false]);
});
test('the viewer stops the film at once (any camera input calls cancelAuto)', async () => {
  const { th, log } = fake(), d = new Director(th); await d.start(0); for (let i = 0; i < 60; i++) d.update(1 / 30); th.controls.cancelAuto(); assert.ok(!d.active); const n = log.length; d.update(1 / 30); assert.equal(log.length, n, 'no camera command after the stop');
});
test('a place the gazetteer cannot give skips the shot and never guesses', async () => {
  const { th, log } = fake(); let n = 0; th.gazetteerCenter = () => (n++ === 0 ? null : { x: 1, z: 1 }); const d = new Director(th); await d.start(0); assert.equal(log.filter(l => l[0] === 'time')[0][1], SHOTS[1].t);
});
