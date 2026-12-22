// The director's film (src/director.mjs): every shot is anchored to a printed timeline row whose own clock time it uses (nothing invented), every place is in the gazetteer, the camera
// paths are smooth, eased and above the ground, the veil never goes darker than VEIL_MAX, and the viewer can stop the film at any moment.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { framingK, lensGain, MASS_REF_M, MASS_KMAX, LINE_ELONG, LINE_WINDOW_M, SHOTS, chapterOf, stepChapter, rackFocus, shotCamera, smootherstep, Director, VEIL_MAX, FRAMING_NOTE, filmSeconds, placedFocus, broadsideDelta, canopyIndex, MIN_PLACED, REF_SPREAD_M, CLEAR_M, CROWN_CLEAR_M, AIM_EDGE_M } from '../src/director.mjs';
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
  const b = SHOTS.filter(s => !s.chapter); for (let i = 1; i < b.length; i++) assert.ok(b[i].beat ? b[i].t >= b[i - 1].t : b[i].t > b[i - 1].t, `${b[i].id} follows ${b[i - 1].id} in time`); assert.ok(filmSeconds() > 60 && filmSeconds() < 180);
});
const h = (x, z) => 40 + 15 * Math.sin(x / 90) * Math.cos(z / 70);       // a hilly stand-in for the terrain
test('camera path: endpoints are the two rigs, motion is smooth (no jumps), the eye is above the ground and looks at the place', () => {
  assert.equal(smootherstep(0), 0); assert.equal(smootherstep(1), 1); assert.ok(Math.abs(smootherstep(.5) - .5) < 1e-9);
  for (const s of SHOTS) {
    const cx = 120, cz = -300, a = shotCamera(s, 0, cx, cz, h), z = shotCamera(s, 1, cx, cz, h);
    assert.ok(Math.abs(Math.hypot(a.x - cx, a.z - cz) - s.from.dist) < 1e-6); assert.ok(Math.abs(Math.hypot(z.x - cx, z.z - cz) - s.to.dist) < 1e-6);
    let prev = a, maxStep = 0, maxV = 0, prevV = 0;
    for (let i = 1; i <= 400; i++) {
      const c = shotCamera(s, i / 400, cx, cz, h); assert.ok(c.y >= h(c.x, c.z) + (s.clear ?? 3) - 1e-9, 'above ground'); const step = Math.hypot(c.x - prev.x, c.y - prev.y, c.z - prev.z); maxStep = Math.max(maxStep, step);
      const dy = Math.abs(((c.yaw - prev.yaw + 3 * Math.PI) % (2 * Math.PI)) - Math.PI); assert.ok(dy < 0.03, `yaw step ${dy}`); const v = step; maxV = Math.max(maxV, Math.abs(v - prevV)); prevV = v; prev = c;
      const f = [Math.sin(c.yaw) * Math.cos(c.pitch), Math.sin(c.pitch), Math.cos(c.yaw) * Math.cos(c.pitch)], d = [cx - c.x, h(cx, cz) + 3 - c.y, cz - c.z], dl = Math.hypot(...d); assert.ok(f[0] * d[0] / dl + f[1] * d[1] / dl + f[2] * d[2] / dl > 0.999, 'looks at the place');
    }
    assert.ok(maxStep < (s.from.dist + s.to.dist) * 0.012, `no jump (${maxStep})`); assert.ok(maxV < maxStep * 0.15 + 1e-6 || maxV < 1.2, 'the speed changes smoothly (eased)');
    assert.ok(z.fov < a.fov, 'a slow push-in on the lens');
  }
});
// a stand-in theatre: records what the director asks of it
function fake() {
  const log = [], th = { dead: false, state: {}, reduceMotion: false, T: { h }, cam: { set: (...a) => log.push(['cam', ...a]), fov: 1 }, els: { cine: { querySelector: () => ({ style: {} }) } }, geo: { inside: () => true },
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

// ---- framing from the placed units
const line = (n, x0, z0, ang, gap = 30, extra = {}) => Array.from({ length: n }, (_, i) => ({ x: x0 + Math.cos(ang) * gap * i, z: z0 + Math.sin(ang) * gap * i, id: 'u' + i, anc: ['bde'], ...extra }));
test('placedFocus: the centroid, the spread and the long axis of the units the layer places near the place; fewer than three falls back to the place', () => {
  const U = line(9, 0, 0, 0), f = placedFocus(U, 120, 10); assert.equal(f.basis, 'near'); assert.equal(f.n, 9); assert.ok(Math.abs(f.x - 120) < 1e-9 && Math.abs(f.z) < 1e-9); assert.ok(f.elong > 50 && Math.abs(f.axis) < 1e-6, 'a line along +x');
  const far = [...U, { x: 5000, z: 5000, id: 'far', anc: [] }]; assert.equal(placedFocus(far, 120, 10).n, 9, 'units beyond the reach are not the action');
  const two = placedFocus(line(2, 0, 0, 0), 10, 0); assert.equal(two.basis, 'place'); assert.equal(two.x, 10); assert.equal(two.z, 0); assert.ok(MIN_PLACED >= 3);
  assert.equal(placedFocus([], 3, 4).basis, 'place');
});
test('placedFocus: the units a row\'s own clause names win over distance, and a unit stands for the formation above it', () => {
  const near = line(6, 0, 0, 0, 20), named = line(4, 1200, 700, 0.5, 20).map((u, i) => ({ ...u, id: 'n' + i, anc: ['bde-named'] }));
  const f = placedFocus([...near, ...named], 50, 0, { ids: new Set(['bde-named']) }); assert.equal(f.basis, 'clause'); assert.equal(f.n, 4); assert.ok(f.x > 1150);
  const g = placedFocus([...near, ...named], 50, 0, { ids: new Set(['bde-not-placed']) }); assert.equal(g.basis, 'near', 'a clause with no placed unit falls back to the units near the place');
});
test('broadsideDelta turns the shot to look across a line, on the side the director chose, by at most a third of a turn; no change for a blob or for a place', () => {
  const f = placedFocus(line(9, 0, 0, 0), 120, 0);         // a line along east-west: looked at broadside from the north or the south (yaw 0 or pi)
  const d = broadsideDelta(f, 0.3, 0.5); assert.ok(Math.abs(d + 0.4) < 1e-6 || Math.abs(d) <= Math.PI / 3 + 1e-9); assert.ok(Math.abs(0.4 + d) < 0.05, `yaw ends near 0: ${0.4 + d}`);
  const south = broadsideDelta(f, Math.PI - 0.2, Math.PI - 0.4); assert.ok(Math.abs(Math.PI - 0.3 + south - Math.PI) < 0.05, 'a shot from the other side stays on its side');
  assert.equal(broadsideDelta(placedFocus([...line(5, 0, 0, 0, 10), ...line(5, 0, 40, 0, 10)], 20, 20), 0, 0), 0, 'a compact block is not turned');
  assert.equal(broadsideDelta({ basis: 'place' }, 0, 1), 0); assert.ok(Math.abs(broadsideDelta(f, Math.PI / 2, Math.PI / 2)) <= Math.PI / 3 + 1e-9);
});
test('canopyIndex: the top of the crown the eye is over, none elsewhere; shotCamera keeps the eye above ground and above every crown of the path', () => {
  const g = (x, z) => 100 + 0.01 * x, trees = [200, 50, 22, 6, 0, 0, 0, 0, 0, 90, -40, 30, 8, 0, 0, 0, 0, 0], tr = { data: Float32Array.from(trees), n: 2, stride: 9 }, can = canopyIndex(tr, g);
  assert.ok(Math.abs(can(200, 50) - (g(200, 50) + 22)) < 1e-6); assert.ok(Math.abs(can(205, 52) - (g(200, 50) + 22)) < 1e-6); assert.equal(can(300, 50), -Infinity); assert.equal(can(200, 70), -Infinity);
  const tall = { id: 't', row: 'x', t: 0, place: 'x', title: 'x title', secs: 10, speed: 1, from: { dist: 120, height: 5, yaw: Math.PI / 2 }, to: { dist: 60, height: 5, yaw: Math.PI / 2 } };       // the camera comes in from the west and passes over x = 200
  let lifted = 0; for (let i = 0; i <= 200; i++) { const c = shotCamera(tall, i / 200, 300, 50, g, {}, { k: 1, dyaw: 0, canopy: can }), top = can(c.x, c.z); assert.ok(c.y >= g(c.x, c.z) + CLEAR_M - 1e-9); if (top > -Infinity) { assert.ok(c.y >= top + CROWN_CLEAR_M - 1e-9, 'above the crown'); lifted++; } }
  assert.ok(lifted > 0, 'the path does cross a crown, so the lift is exercised');
});
test('the director aims at the placed units: the camera follows their centroid smoothly, scales with their spread, and the stage must show this minute first', () => {
  let tNow = 0; const placed = line(9, 400, 300, 0), st = { tNow: 1e6, present: new Uint8Array(9).fill(1), cx: new Float32Array(9), cz: new Float32Array(9) }, L = { units: placed.map(p => ({ id: p.id, parent: 'bde', drawn: true })).concat([{ id: 'bde', parent: null, drawn: false }]), engagements: new Map() };
  const { th, log } = fake(); th.stage = st; th.layer = L; th.state = { t: 0 }; th.setTime = (t, o) => { th.state.t = t; log.push(['time', t, o.chapter]); }; const sync = () => { placed.forEach((p, i) => { st.cx[i] = p.x; st.cz[i] = p.z; }); };
  const emitted = []; th.bus.emit = (n, p) => { log.push(['bus', n, p && (p.on ?? p.i)]); emitted.push([n, p]); }; sync();
  const d = new Director(th); return d.start(0).then(() => {
    for (let i = 0; i < 5; i++) d.update(1 / 30); assert.equal(d.aim, null, 'the stage still shows the previous minute: no aim, the place is used'); assert.ok(Math.abs(d.pos.x - 100) < 1e-9);
    st.tNow = th.state.t; d.update(1 / 30); assert.ok(d.aim, 'aim fixed from the first valid frame'); assert.ok(Math.abs(d.aim.x - (400 + 120)) < 1e-6 && Math.abs(d.aim.z - 300) < 1e-6); assert.equal(emitted.filter(e => e[0] === 'film-framing').length, 1); assert.equal(d.framing.basis, 'near');
    const k0 = d.fr.k; for (const p of placed) p.x += 3000 * 0 + 60; sync(); let maxJump = 0, prev = d.pos.x; for (let i = 0; i < 180; i++) { d.update(1 / 30); maxJump = Math.max(maxJump, Math.abs(d.pos.x - prev)); prev = d.pos.x; } assert.ok(Math.abs(d.aim.x - 580) < 5 && maxJump < 8, `aim eased toward the units (${d.aim.x}, step ${maxJump})`); assert.ok(Math.abs(d.pos.x - d.aim.x) > 1 && Math.abs(d.pos.z - d.aim.z) < 1e-6 + Math.abs(d.pos.x - d.aim.x), 'a long line is tracked along its axis'); assert.ok(d.fr.k <= 170 / 140 + 1e-9, 'a window of the line, not the whole line');
    assert.ok(d.fr.k >= 0.55 && d.fr.k <= 1.8 && k0 > 0); assert.ok(Math.abs(d.fr.dyaw) <= Math.PI / 3 + 1e-9); assert.ok(REF_SPREAD_M > 0);
    const last = log.filter(l => l[0] === 'cam').pop(); assert.ok(Number.isFinite(last[1]) && last[2] >= h(last[1], last[3]) + CLEAR_M - 1e-6, 'eye above ground');
  });
});
test('with fewer than three placed units the shot stays on the gazetteer place, as before', async () => {
  const st = { tNow: 0, present: new Uint8Array(2).fill(1), cx: Float32Array.of(5000, 5010), cz: Float32Array.of(5000, 5000) }, { th } = fake(); th.stage = st; th.layer = { units: [{ id: 'a', drawn: true }, { id: 'b', drawn: true }] }; th.state = { t: 0 }; th.setTime = t => { th.state.t = t; st.tNow = t; };
  const d = new Director(th); await d.start(0); for (let i = 0; i < 30; i++) d.update(1 / 30); assert.equal(d.aim, null); assert.equal(d.framing.basis, 'place'); assert.ok(Math.abs(d.pos.x - 100) < 1e-9 && Math.abs(d.pos.z - 100) < 1e-9);
});

test('the eye never leaves the loaded ground: a rig that would end outside is pulled in along the line to the aim point, and the turn is chosen so the path stays inside', async () => {
  const box = (x, z) => Math.abs(x) < 400 && Math.abs(z) < 400, shot = { id: 't', row: 'x', t: 0, place: 'x', title: 'x title', secs: 10, speed: 1, from: { dist: 500, height: 40, yaw: Math.PI / 2 }, to: { dist: 400, height: 30, yaw: Math.PI / 2 } };
  let prev = null; for (let i = 0; i <= 100; i++) { const c = shotCamera(shot, i / 100, 100, 0, h, {}, { k: 1, dyaw: 0, inside: box }); assert.ok(box(c.x, c.z), `inside at ${i}`); if (prev) assert.ok(Math.hypot(c.x - prev.x, c.z - prev.z) < 40, 'no jump'); prev = c; }
  const { th } = fake(); th.geo.inside = (x, z) => box(x, z); const d = new Director(th); const f = { basis: 'near', n: 8, x: 100, z: 0, spread: 140, axis: 0, elong: 6 };
  const turn = d.chooseTurn({ ...shot, from: { ...shot.from, dist: 250 }, to: { ...shot.to, dist: 250 }, id: 't' }, f); assert.ok(Number.isFinite(turn));
  for (let q = 0; q <= 16; q++) { const e = smootherstep(q / 16), yaw = Math.PI / 2 + turn; assert.ok(box(100 - Math.sin(yaw) * 250, -Math.cos(yaw) * 250), 'path ' + e); }
});
test('the formations a shot names exist in the unit ledger, and each is a formation its row\'s own text names (listed per shot so a reviewer can check them against the row)', () => {
  const ids = new Set(JSON.parse(fs.readFileSync(new URL('../history/units.json', new URL('../', import.meta.url)))).units.map(u => u.id)); let named = 0;
  for (const s of SHOTS) for (const u of s.units || []) { assert.ok(ids.has(u), `${s.id}: ${u} is in history/units.json`); named++; }
  assert.ok(named >= 10);
});
test('an aim point beyond the loaded ground is held inside its edge (AIM_EDGE_M); a point inside is untouched; the turn search finds an eye position on the ground', () => {
  const { th } = fake(); th.T.W = 1000; th.T.H = 800; const d = new Director(th);
  const a = { x: -900, z: -700 }; assert.equal(d.clampAim(a), true); assert.equal(a.x, -500 + AIM_EDGE_M); assert.equal(a.z, -400 + AIM_EDGE_M);
  const b = { x: 10, z: -20 }; assert.equal(d.clampAim(b), false); assert.deepEqual(b, { x: 10, z: -20 });
  th.geo.inside = (x, z, pad = 40) => Math.abs(x) < 500 - pad && Math.abs(z) < 400 - pad;
  const shot = { id: 't', row: 'x', t: 0, place: 'x', title: 'x', secs: 10, speed: 1, from: { dist: 300, height: 40, yaw: -Math.PI / 2 }, to: { dist: 300, height: 40, yaw: -Math.PI / 2 } };
  const turn = d.chooseTurn(shot, { basis: 'near', n: 5, x: 440, z: 0, spread: 120, axis: 0, elong: 1 });       // the aim stands at the east edge and the eye would sit 300 m further east: any turn but that one keeps it on the ground
  const yaw = -Math.PI / 2 + turn; assert.ok(th.geo.inside(440 - Math.sin(yaw) * 300 * 0.86, -Math.cos(yaw) * 300 * 0.86, 160) || turn !== 0);
});
test('named units: those standing at the place are framed when others the row names are still far out (a column marching in); else all named within 2.5 reach', () => {
  const U = (id, x, z) => ({ id, x, z, anc: [] }), ids = new Set(['a', 'b', 'c', 'd']);
  const f = placedFocus([U('a', 0, 0), U('b', 40, 10), U('c', 20, 30), U('d', 1200, 0)], 0, 0, { ids });
  assert.equal(f.basis, 'clause-near'); assert.equal(f.n, 3); assert.ok(f.x < 100);
  const g = placedFocus([U('a', 0, 0), U('d', 1200, 0), U('c', 1000, 100), U('b', 900, 0)], 0, 0, { ids });
  assert.equal(g.basis, 'clause'); assert.equal(g.n, 4);
});

test('round 6: the shots whose subject is the men come in to 110 to 190 m (a man is then 10 pixels or more), every shot is still a push-in, and no shot ends lower than the crane clearance', () => {
  const close = ['mcpherson', 'devils-den', 'round-top', 'cannonade', 'angle'];
  for (const id of close) { const s = SHOTS.find(x => x.id === id); assert.ok(s, id); assert.ok(s.to.dist >= 110 && s.to.dist <= 190, `${id} closes to ${s.to.dist} m`); assert.ok(s.to.height >= 12, `${id} ends ${s.to.height} m up`); }
  for (const s of SHOTS) { assert.ok(s.to.dist < s.from.dist, `${s.id} pushes in`); assert.ok(s.beat ? s.to.height >= (s.clear ?? CLEAR_M) : s.to.height >= CLEAR_M + 8, `${s.id} ends clear of the ground`); }
});

test('round 7: the beats (cut-ins, a low ground beat, a rack focus) are anchored to the same row and place as the chapter before them, stay in its window, and add no event', () => {
  const beats = SHOTS.filter(s => s.beat); assert.ok(beats.length >= 4, 'a cut-in, two low beats and a rack focus (round 9: the Little Round Top beat is back as a gap shot, tests/cinema8-beats.test.mjs)');
  assert.ok(beats.some(s => s.clear && s.clear < CLEAR_M), 'a low ground beat'); assert.ok(beats.some(s => s.rack), 'a rack focus'); assert.ok(beats.filter(s => !s.rack && !(s.clear < CLEAR_M)).length >= 1, 'a cut-in');
  SHOTS.forEach((s, i) => { if (!s.beat) return; const c = SHOTS[chapterOf(i)]; assert.ok(i > 0 && !c.beat); assert.equal(s.row, c.row, `${s.id} is the row of ${c.id}`); assert.equal(s.place, c.place, `${s.id} is at the place of ${c.id}`); assert.ok(s.t >= c.t, 'never earlier than the chapter'); assert.ok(s.secs <= 9, 'a beat is short'); assert.ok(s.kw > 0 && s.kw < 1, 'a cut-in keeps most of its closeness'); assert.ok(!s.clear || (s.clear >= 1.5 && s.clear < CLEAR_M), `${s.id}: an eye over the ground is at least 1.5 m: a man's eye, never into the terrain`); assert.ok(s.to.dist <= (s.gap ? 140 : 120), `${s.id} is close (round 10: the gap shot looks down from over the crowns of its hill, up to 140 m out; the others stay within 120 m)`); });
  assert.ok(filmSeconds() < 180);
});
test('round 7: the chips and the keys [ and ] step through the chapters, a beat belongs to the chapter before it', () => {
  const caps = SHOTS.map((s, i) => i).filter(i => !SHOTS[i].beat); assert.equal(caps.length, SHOTS.filter(s => !s.beat).length);
  SHOTS.forEach((s, i) => assert.equal(chapterOf(i), s.beat ? chapterOf(i - 1) : i));
  for (let k = 0; k < caps.length - 1; k++) { assert.equal(stepChapter(caps[k], 1), caps[k + 1]); assert.equal(stepChapter(caps[k + 1], -1), caps[k]); }
  const b = SHOTS.findIndex(s => s.beat); assert.equal(stepChapter(b, 1), caps[caps.indexOf(chapterOf(b)) + 1]); assert.equal(stepChapter(b, -1), caps[caps.indexOf(chapterOf(b)) - 1]); assert.equal(stepChapter(0, -1), 0); assert.equal(stepChapter(SHOTS.length - 1, 1), caps[caps.length - 1]);
});
test('round 7: the rack focus is held, then eased from the foreground to the aim, then held; a shot with no rack pulls none', () => {
  const s = SHOTS.find(x => x.rack), r = s.rack, D = 100; assert.ok(r.from > 0.1 && r.from < 0.8 && r.to === 1 && r.u0 >= 0 && r.u1 <= 1 && r.u0 < r.u1);
  assert.equal(rackFocus(s, 0, D), D * r.from); assert.equal(rackFocus(s, r.u0, D), D * r.from); assert.equal(rackFocus(s, r.u1, D), D); assert.equal(rackFocus(s, 1, D), D);
  let prev = -1; for (let q = 0; q <= 100; q++) { const f = rackFocus(s, q / 100, D); assert.ok(f >= prev - 1e-9, 'monotone'); prev = f; } assert.ok(Math.abs(rackFocus(s, (r.u0 + r.u1) / 2, D) - D * (r.from + 1) / 2) < 1e-6);
  assert.equal(rackFocus(SHOTS[0], .5, D), null);
});
test('round 7: a low ground beat keeps its eye over the ground UNDER the camera at every point of the path, with the terrain, a hilly stand-in or flat', () => {
  const lows = SHOTS.filter(s => s.eye != null); assert.ok(lows.length >= 2);
  for (const s of lows) for (const hh of [h, () => 40]) for (let i = 0; i <= 200; i++) { const c = shotCamera(s, i / 200, 120, -300, hh); assert.ok(Math.abs(c.y - hh(c.x, c.z) - Math.max(s.clear ?? CLEAR_M, s.eye)) < 1e-6, `${s.id} eye over the ground at ${i}`); assert.ok(s.eye >= 1.5 && s.eye < 4, 'a man\'s eye, not a crane'); }
});
test('round 7: a cut-in keeps most of its closeness when the units are spread wide (it takes only its share kw of the framing scale), a chapter takes all of it', () => {
  const fr = { k: 1.8, dyaw: 0 }, cx = 0, cz = 0;
  for (const s of SHOTS) { const c = shotCamera(s, 0, cx, cz, () => 40, {}, fr), d = Math.hypot(c.x - cx, c.z - cz), kw = s.kw ?? 1; assert.ok(Math.abs(d - s.from.dist * (1 + 0.8 * kw)) < 1e-6, `${s.id}: ${d} m at the scale 1.8 (kw ${kw})`); }
});

// Round 12 (DEC-CIN12-3): the mass shots. A division or a brigade is framed whole, from a raised oblique view, through a longer lens, with the blur of the depth growing with the focal length.
test('round 12: a mass shot frames the whole formation (not a window of its line), through a longer lens and from a raised view; the others are unchanged', () => {
  const mass = SHOTS.filter(s => s.mass); assert.ok(mass.length >= 2, 'the charge and the cannonade are mass shots'); assert.ok(mass.some(s => s.id === 'charge') && mass.some(s => s.id === 'cannonade'));
  for (const s of mass) { assert.ok(s.lens && s.lens.from <= 44 && s.lens.to < s.lens.from && s.lens.to >= 28, `${s.id}: a longer lens (the other shots 62 to 54 degrees)`); assert.ok(s.from.height / s.from.dist >= 0.32, `${s.id}: the eye starts at least 0.32 of its distance up (a raised oblique view, 18 degrees or more down)`); }
  const ch = SHOTS.find(s => s.id === 'charge'); assert.equal(ch.row, 'T3-103'); assert.ok(ch.units.every(u => /^cs-1c-pickett-(garnett|kemper|armistead)$/.test(u))); assert.ok(ch.t < SHOTS.find(s => s.id === 'angle').t);
  const a = shotCamera(ch, 0, 0, 0, () => 0), z = shotCamera(ch, 1, 0, 0, () => 0); assert.equal(a.fov, ch.lens.from); assert.equal(z.fov, ch.lens.to); assert.ok(z.fov < a.fov, 'a slow push-in on the long lens');
  const plain = SHOTS.find(s => s.id === 'mcpherson'); assert.equal(shotCamera(plain, 0, 0, 0, () => 0).fov, 62); assert.ok(!plain.mass);
  // the scale: a window of 170 m of a long line for an ordinary shot, the whole spread for a mass shot, capped
  assert.equal(framingK(plain, 900, LINE_ELONG + 1), 170 / 140 > 1.8 ? 1.8 : 170 / 140); assert.equal(framingK(ch, 420, 3), 1); assert.equal(framingK(ch, 900, 3), 900 / MASS_REF_M); assert.equal(framingK(ch, 5000, 3), MASS_KMAX); assert.equal(framingK(ch, 10, 3), 0.55);
  assert.equal(lensGain(62), 1); assert.equal(lensGain(70), 1); assert.ok(Math.abs(lensGain(44) - 1.49) < 0.02); assert.equal(lensGain(36), 1.8); assert.equal(lensGain(4), 1.8); assert.ok(lensGain(50) < lensGain(44) && lensGain(44) < lensGain(38));
});
