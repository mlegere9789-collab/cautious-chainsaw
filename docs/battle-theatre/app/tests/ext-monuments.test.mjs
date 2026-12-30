// Node tests of the later-memorial layer (src/ext/monuments.mjs and the pure rules in src/ext/site-places.mjs). No browser: the real terrain is read from its files, the page is a small
// stand-in (tests/ext-site-places-lib.mjs). Checked: the data is fit; the layer is off at every entry and never an object of the 1863 scene (gate Q03); every mark and card says "later
// memorial" and carries its tier and the open gap of the year (gate Q23); all 512 are found, marked and flown to, those beyond the loaded ground from its edge; the projection is the
// renderer's own; the module's life (off at entry, on, picked, off, Back, a second visit) leaves nothing behind. The page itself: tests/ext-site-places-browser.mjs.
//   node --test docs/battle-theatre/app/tests/ext-monuments.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import * as P from '../src/ext/site-places.mjs';
import * as M from '../src/ext/monuments.mjs';
import { Camera } from '../../render/prototype/src/camera.mjs';
import { tierMark } from '../src/ui/extensions.mjs';
import { Scope } from '../src/scope.mjs';
import { APP, REPO, readJSON, realTerrain, overrideData, installFakeDocument, standIn, camAt, frameOf, markupProblems, recordingContext, FakeEl } from './ext-site-places-lib.mjs';

const mem = readJSON('site-memorials.json'), years = readJSON('site-memorial-years.json'), T = await realTerrain();
const byNo = no => mem.monuments.find(m => m.no === no);

// ---------------------------------------------------------------- the data and the layer's declaration
test('the memorial file is fit: 512 numbered memorials, every one a memorial by its name, nine state memorials matched to the Monuments list', () => {
  assert.deepEqual(P.validateMemorials(mem), []);
  assert.equal(mem.monuments.length, 512); assert.equal(mem.stars.length, 9); assert.equal(new Set(mem.monuments.map(m => m.no)).size, 512);
  assert.equal(Math.min(...mem.monuments.map(m => m.no)), 1); assert.equal(Math.max(...mem.monuments.map(m => m.no)), 512);
  for (const m of mem.monuments) { assert.ok(P.memorialKind(m.name), `${m.no} ${m.name}`); assert.ok(P.SIDES.includes(m.side)); }
  for (const [id, no] of Object.entries(P.STAR_MATCH)) assert.ok(mem.stars.some(s => s.id === id) && byNo(no), `${id} -> ${no}`);
  assert.equal(P.memorialKind('Alabama State Monument'), 'monument'); assert.equal(P.memorialKind('Eternal Light Peace Memorial'), 'memorial'); assert.equal(P.memorialKind('Boundary Stone'), null);
});
test('the layer is declared off at entry, never part of the scene, tier inferred, the year an open gap with a register entry', () => {
  assert.equal(P.LAYER.defaultOn, false); assert.equal(P.LAYER.inScene, false); assert.equal(P.LAYER.tier, 'inferred'); assert.equal(P.LAYER.yearTier, 'open gap');
  assert.match(P.LAYER.title, /post-battle/); assert.match(P.LAYER.title, /not part of the 1863 scene/); assert.match(P.LAYER.gap, /^ws-world-EG-MON-01$/); assert.match(P.LAYER.groundGap, /^ws-world-EG-MON-02$/);
  assert.ok(Object.isFrozen(P.LAYER) && Object.isFrozen(P.COPY) && Object.isFrozen(P.TOUR));
  assert.deepEqual(P.sceneObjectsAt(), []); for (let t = 0; t <= 246240; t += 997) assert.deepEqual(P.sceneObjectsAt(t), [], `minute ${t}`);
});
test('data that is not fit is refused with the reason: a count that disagrees, a name that is no memorial, a place that is not Gettysburg, an unmatched state memorial', () => {
  const clone = () => JSON.parse(JSON.stringify(mem));
  let d = clone(); d.monuments.pop(); assert.match(P.validateMemorials(d).join(' | '), /holds 511 memorials, its source record says 512/);
  d = clone(); d.monuments[3].name = 'Boundary Stone'; assert.match(P.validateMemorials(d).join(' | '), /does not name a monument, memorial, marker, tablet or statue/);
  d = clone(); d.monuments[3].lat = 12; assert.match(P.validateMemorials(d).join(' | '), /is not near Gettysburg/);
  d = clone(); d.monuments[3].side = 'Both'; assert.match(P.validateMemorials(d).join(' | '), /side "Both"/);
  d = clone(); d.monuments[4].no = d.monuments[3].no; assert.match(P.validateMemorials(d).join(' | '), /number used twice/);
  d = clone(); d.stars[0].lat += 0.01; assert.match(P.validateMemorials(d).join(' | '), /a match must be within 40 m/);
  d = clone(); d.stars.pop(); assert.match(P.validateMemorials(d).join(' | '), /holds 8 memorials, 9 are matched/);
  assert.match(P.validateMemorials({}).join(), /no monuments/); assert.match(P.validateMemorials(null).join(), /no monuments/);
});

// ---------------------------------------------------------------- the gate hook (docs/GATE-HOOKS.md)
test('gate hook checkLaterMemorials: ok on the real data and terrain, with the facts a gate report prints', () => {
  const r = P.checkLaterMemorials(mem, T); assert.deepEqual(r.problems, []); assert.equal(r.ok, true);
  assert.deepEqual(r.facts, { memorials: 512, defaultOn: false, sceneObjects: 0, marksWhenOff: 0, marksWhenOn: 512, tier: 'inferred', withoutLabel: 0, yearClaimed: 0, yearDocumented: 0, yearInferred: 0, yearOpenGap: 512, onLoadedGround: 500, beyondLoadedGround: 12, positionsWithNoStatedSource: 503, twoPositions: 9 }, 'without the years file no memorial has a year');
  const withYears = P.checkLaterMemorials(mem, T, years); assert.deepEqual(withYears.problems, []); assert.equal(withYears.ok, true); assert.equal(withYears.facts.yearDocumented, 74); assert.equal(withYears.facts.yearInferred, 1); assert.equal(withYears.facts.yearOpenGap, 437); assert.equal(withYears.facts.yearClaimed, 0, 'the list itself claims no year');
  const flat = P.checkLaterMemorials(mem); assert.equal(flat.ok, true); assert.equal(flat.facts.onLoadedGround, null, 'without a terrain the places are not claimed');
});
test('gate hook checkLaterMemorials: negative controls (a missing memorial, a name that is no memorial, a year claimed without a source)', () => {
  const clone = () => JSON.parse(JSON.stringify(mem));
  let d = clone(); d.monuments.pop(); let r = P.checkLaterMemorials(d, T); assert.equal(r.ok, false); assert.match(r.problems.join(' | '), /511 memorials/);
  d = clone(); d.monuments[0].name = 'Boundary Stone'; r = P.checkLaterMemorials(d, T); assert.equal(r.ok, false); assert.match(r.problems.join(' | '), /does not name a monument/);
  d = clone(); d.monuments[0].year = 1889; r = P.checkLaterMemorials(d, T); assert.equal(r.ok, false); assert.match(r.problems.join(' | '), /claim a year/);
  d = clone(); d.monuments[0].erected = '1889'; r = P.checkLaterMemorials(d, T); assert.equal(r.ok, false);
});

// ---------------------------------------------------------------- the index: where every memorial stands against the loaded ground
test('500 memorials stand on the loaded ground and 12 beyond it; the sides and the sources add up', () => {
  const idx = P.buildIndex(mem, T), c = idx.counts; assert.equal(idx.n, 512);
  assert.equal(c.inside, 500); assert.equal(c.beyond, 12);   // DEC-GROUND-EXTEND-1: 435 and 77 before the ground was extended east and north; assert.equal(c.inside + c.beyond, 512); assert.deepEqual(c.side, { Union: 457, Confederate: 40, Other: 15 });
  assert.equal(c.withSource, 9); assert.equal(c.withoutSource, 503); assert.equal(c.twoPositions, 9); assert.equal(c.groups.reduce((a, g) => a + g.n, 0), 512);
  for (const it of idx.items) { assert.equal(it.inside, Math.abs(it.x) < T.W / 2 && Math.abs(it.z) < T.H / 2, `${it.no} inside`); if (it.inside) { assert.equal(it.beyondM, 0); assert.equal(it.dir, null); } else { assert.ok(it.beyondM > 0 && it.dir, `${it.no} beyond`); } assert.ok(Number.isFinite(it.y) && it.y > -50 && it.y < 400, `${it.no} height ${it.y}`); }
  // the shell's own list disables exactly these: its rule is geo.inside(x, z, 0), the rule used here
  const shellOut = mem.monuments.filter(m => { const [x, z] = T.xz(m.lng, m.lat); return !(Math.abs(x) < T.W / 2 - 0 && Math.abs(z) < T.H / 2 - 0); }).length; assert.equal(shellOut, 12, 'the 12 are the monuments the shell\'s Views list shows as "outside the loaded ground"');
});
test('the nine state memorials hold two positions; the choice moves exactly those nine, by the distance the two lists differ; nothing else moves', () => {
  const a = P.buildIndex(mem, T, { positions: 'list' }), b = P.buildIndex(mem, T, { positions: 'state-list' }); let moved = 0;
  for (let i = 0; i < a.n; i++) { const d = Math.hypot(a.items[i].x - b.items[i].x, a.items[i].z - b.items[i].z); if (a.items[i].second) { moved++; assert.ok(Math.abs(d - a.items[i].second.apartM) < 1.5, `${a.items[i].name}: ${d.toFixed(1)} vs ${a.items[i].second.apartM.toFixed(1)}`); assert.equal(b.items[i].second.used, true); assert.equal(a.items[i].second.used, false); } else assert.equal(d, 0, a.items[i].name); }
  assert.equal(moved, 9); assert.equal(P.POSITION_CHOICES.length, 2); assert.equal(P.POSITION_CHOICES[0].key, 'list');
  const far = Math.max(...a.items.filter(i => i.second).map(i => i.second.apartM)); assert.ok(far > 20 && far < 40, `the two lists differ by up to ${far.toFixed(0)} m`);
});
test('the list: text, side, group and ground filters; the order is the site\'s', () => {
  const idx = P.buildIndex(mem, T), f = o => P.filterMemorials(idx, o);
  assert.equal(f({}).length, 512); assert.deepEqual(f({}).map(i => i.no), mem.monuments.map(m => m.no));
  assert.ok(f({ q: 'pennsylvania state' }).some(i => i.no === 46)); assert.equal(f({ q: '  PENNSYLVANIA State ' }).length, f({ q: 'pennsylvania state' }).length);
  assert.equal(f({ side: 'Confederate' }).length, 40); assert.equal(f({ side: 'Other' }).length, 15); assert.equal(f({ side: 'all' }).length, 512);
  assert.equal(f({ where: 'beyond' }).length, 12); assert.equal(f({ where: 'on' }).length, 500); assert.equal(f({ where: 'everywhere' }).length, 512);
  const g = idx.counts.groups[0].name; assert.equal(f({ group: g }).length, idx.counts.groups[0].n); assert.equal(f({ q: 'zzzz-no-such-memorial' }).length, 0);
  assert.ok(f({ side: 'Confederate', where: 'beyond' }).every(i => i.side === 'Confederate' && !i.inside));
  assert.ok(f({ q: byNo(46).loc.slice(0, 12) }).some(i => i.no === 46), 'the text search reaches the place line');
});

// ---------------------------------------------------------------- what is marked, and how
test('with the layer off nothing is marked; on, all 512; with one picked while off, just that one; every mark says later memorial and carries the tier', () => {
  const idx = P.buildIndex(mem, T);
  assert.equal(P.marksFor(idx, { on: false, selected: -1 }).length, 0); assert.equal(P.marksFor(idx, null).length, 0); assert.equal(P.marksFor(idx, {}).length, 0);
  const all = P.marksFor(idx, { on: true, selected: -1 }); assert.equal(all.length, 512);
  for (const m of all) { assert.match(m.label, /later memorial/); assert.equal(m.tier, 'inferred'); assert.equal(m.postBattle, true); assert.equal(m.scene, false); }
  assert.equal(all.filter(m => !m.onGround).length, 12); assert.ok(all.filter(m => !m.onGround).every(m => /beyond the loaded ground/.test(m.label)));
  const one = P.marksFor(idx, { on: false, selected: 46 }); assert.equal(one.length, 1); assert.equal(one[0].no, 46);
  assert.equal(P.marksFor(idx, { on: 'yes', selected: -1 }).length, 0, 'only true switches the layer on');
});

// ---------------------------------------------------------------- the camera: poses for every memorial, and the renderer's own projection
test('every memorial has a camera position over the loaded ground, above the ground, looking at it (from the edge, toward it, when it is beyond the ground)', () => {
  const idx = P.buildIndex(mem, T); const hx = T.W / 2, hz = T.H / 2;
  for (const it of idx.items) {
    const p = P.memorialPose(T, it); assert.ok([p.x, p.y, p.z, p.yaw, p.pitch, p.fov].every(Number.isFinite), `${it.no} finite`);
    assert.ok(Math.abs(p.x) < hx && Math.abs(p.z) < hz, `${it.no} ${it.name}: the camera stands over the loaded ground`); assert.ok(p.y >= T.h(p.x, p.z) + 1.7, `${it.no}: above the ground`);
    const dx = it.x - p.x, dz = it.z - p.z, dy = it.y - p.y, d = Math.hypot(dx, dy, dz), cp = Math.cos(p.pitch), f = (Math.sin(p.yaw) * cp * dx + Math.sin(p.pitch) * dy + Math.cos(p.yaw) * cp * dz) / d;
    assert.ok(f > (it.inside ? .98 : .9995), `${it.no} ${it.name}: the memorial is straight ahead (cos ${f.toFixed(5)})`);
    if (it.inside) assert.ok(d > 40 && d < 400, `${it.no}: ${d.toFixed(0)} m away`); else assert.ok(d > 200, `${it.no} ${it.name}: a memorial beyond the ground is seen from afar (${d.toFixed(0)} m)`);
  }
});
test('the words that say a memorial is beyond the ground name the distance and the edge; one on the ground does not', () => {
  const idx = P.buildIndex(mem, T), far = idx.byNo.get(367), near = idx.byNo.get(46);
  assert.match(P.memorialSay(far), /3rd Pennsylvania Cavalry Monument is a later memorial \d{3} m beyond the east edge of the loaded ground/); assert.match(P.groundLine(far), /not loaded, so the mark stands at the height of the nearest loaded ground/);
  assert.equal(P.memorialSay(near), 'Flying to Pennsylvania State Memorial, a later memorial.'); assert.equal(P.groundLine(near), 'On the loaded ground');
});
test('the projection is the renderer\'s own: the same matrix as the camera of the prototype, the same pixel as the shell\'s overlay, for any pose and any aspect', () => {
  let seed = 7; const rnd = () => (seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296;
  for (let k = 0; k < 40; k++) {
    const c = new Camera(); c.set((rnd() - .5) * 5000, 20 + rnd() * 600, (rnd() - .5) * 5000, (rnd() - .5) * 6.28, -1.2 + rnd() * 1.3, 40 + rnd() * 40); const aspect = .5 + rnd() * 2, vp = new Float32Array(16);
    P.viewProj(c, aspect, vp); c.update(aspect); for (let i = 0; i < 16; i++) assert.ok(Math.abs(vp[i] - c.vp[i]) <= 1e-6 * Math.max(1, Math.abs(c.vp[i])), `matrix ${i}`);
    const w = 800 + Math.round(rnd() * 800), h = 500 + Math.round(rnd() * 400), out = [0, 0, 0], X = c.x + (rnd() - .5) * 800, Y = c.y - rnd() * 100, Z = c.z + (rnd() - .5) * 800;
    const m = c.vp, cx = m[0] * X + m[4] * Y + m[8] * Z + m[12], cy = m[1] * X + m[5] * Y + m[9] * Z + m[13], cw = m[3] * X + m[7] * Y + m[11] * Z + m[15], seen = cw > 0.05;       // the shell's overlay.project, line for line
    assert.equal(P.project(vp, X, Y, Z, w, h, out), seen); if (seen) { assert.ok(Math.abs(out[0] - (cx / cw * .5 + .5) * w) < 1e-2); assert.ok(Math.abs(out[1] - (1 - (cy / cw * .5 + .5)) * h) < 1e-2); assert.ok(Math.abs(out[2] - cw) < 1e-3); }
  }
  // a point straight ahead is at the middle of the picture, a point behind the camera is not drawn
  const c = new Camera(); c.set(0, 100, 0, 0, 0, 60); const vp = new Float32Array(16), out = [0, 0, 0]; P.viewProj(c, 16 / 9, vp);
  assert.equal(P.project(vp, 0, 100, 500, 1600, 900, out), true); assert.ok(Math.abs(out[0] - 800) < 1 && Math.abs(out[1] - 450) < 1); assert.equal(P.project(vp, 0, 100, -500, 1600, 900, out), false);
});
test('the layout of the marks: the nearest are named, the names do not sit on one another, a tap finds the mark it is on and nothing else', () => {
  const idx = P.buildIndex(mem, T), it = idx.byNo.get(46), pose = P.poseAround(T, it.x, it.z, { dist: 240, height: 95 }), cam = camAt(pose), vp = new Float32Array(16), L = P.newLayout(idx.n), w = 1280, h = 720;
  P.viewProj(cam, w / h, vp); P.layoutMarks(idx, vp, cam, w, h, { on: true, selected: -1 }, L);
  assert.ok(L.n > 5, `${L.n} marks in view of the ridge`); assert.ok(L.nLabels >= 1 && L.nLabels <= P.LABEL.max, `${L.nLabels} names`);
  for (let i = 0; i < L.nLabels; i++) for (let j = i + 1; j < L.nLabels; j++) { const a = L.lab[i], b = L.lab[j], ax = L.sx[a] + 9, bx = L.sx[b] + 9, ay = L.sy[a] - 16, by = L.sy[b] - 16, aw = idx.items[L.idx[a]].lblW, bw = idx.items[L.idx[b]].lblW; assert.ok(!(ax < bx + bw && bx < ax + aw && Math.abs(ay - by) < P.LABEL.h + 2), `names ${i} and ${j} overlap`); }
  for (let i = 0; i < L.nLabels; i++) { const k = L.lab[i], q = idx.items[L.idx[k]]; assert.ok(Math.hypot(q.x - cam.x, q.y - cam.y, q.z - cam.z) < P.LABEL.range + 1, 'a name belongs to a memorial within reach'); assert.match(q.lbl, /later memorial$/); }
  for (let k = 0; k < Math.min(L.n, 40); k++) { const no = idx.items[L.idx[k]].no; const got = P.pickMark(idx, L, L.sx[k], L.sy[k] - L.r[k] * .3, 14); const near = []; for (let j = 0; j < L.n; j++) if (Math.hypot(L.sx[j] - L.sx[k], L.sy[j] - L.sy[k]) < 14) near.push(idx.items[L.idx[j]].no); assert.ok(got === no || near.includes(got), `the tap on mark ${no} found ${got}`); }
  assert.equal(P.pickMark(idx, L, -500, -500), -1);
  // the same camera gives the same layout; off gives nothing; a selected memorial is named first even when it is far
  const L2 = P.newLayout(idx.n); P.layoutMarks(idx, vp, cam, w, h, { on: true, selected: -1 }, L2); assert.equal(L2.n, L.n); assert.deepEqual([...L2.lab.slice(0, L2.nLabels)], [...L.lab.slice(0, L.nLabels)]);
  P.layoutMarks(idx, vp, cam, w, h, { on: false, selected: -1 }, L2); assert.equal(L2.n, 0); assert.equal(L2.nLabels, 0);
  P.layoutMarks(idx, vp, cam, w, h, { on: false, selected: 46 }, L2); assert.equal(L2.n <= 1, true);
});
test('what the ground hides: a mark behind a ridge is left out of the layout and counted, one in the open or near the camera is not, the picked one never is; the memorials marked do not change', () => {
  const ridge = { h: (x, z) => Math.max(0, 50 - Math.abs(x - 120)) };       // a ridge 50 m high with its crest at x = 120, 45 degree slopes, flat ground beyond x = 70 and x = 170
  assert.equal(P.groundHides(ridge, 0, 10, 0, 300, 4, 0), true, 'behind the ridge, seen from 10 m up');
  assert.equal(P.groundHides(ridge, 0, 200, 0, 300, 4, 0), false, 'seen from above the ridge');
  assert.equal(P.groundHides(ridge, 0, 10, 0, 60, 4, 0), false, 'in front of the ridge');
  assert.equal(P.groundHides(ridge, 0, 10, 0, 120, 54, 0), false, 'on the crest, 4 m up, seen from the valley: nothing lies between');
  assert.equal(P.groundHides(ridge, 0, 10, 0, 150, 24, 0), true, 'on the far slope: the crest lies between');
  assert.equal(P.groundHides(ridge, 0, 2, 0, 60, 4, 0), false, 'flat ground, camera 2 m up');
  assert.equal(P.groundHides(ridge, 0, 10, 0, 10, 4, 5), false, 'within 20 m of the camera');
  // the real ground
  const idx = P.buildIndex(mem, T), it = idx.byNo.get(46), vp = new Float32Array(16), w = 1280, h = 720;
  const lay = (pose, state) => { const cam = camAt(pose), L = P.newLayout(idx.n); P.viewProj(cam, w / h, vp); P.layoutMarks(idx, vp, cam, w, h, state, L); return L; };
  const low = P.poseAround(T, it.x, it.z, { dist: 9, height: 1.8 }), flat = lay(low, { on: true, selected: -1 }), ground = lay(low, { on: true, selected: -1, T });
  assert.equal(flat.hidden, 0, 'without terrain in the state nothing is hidden'); assert.ok(ground.hidden >= 30, `${ground.hidden} of ${flat.n} marks in view are behind the ground at soldier\'s eye level`);
  assert.equal(ground.n + ground.hidden, flat.n, 'the ground only removes marks that were in view; it adds none');
  const shown = new Set(); for (let k = 0; k < ground.n; k++) shown.add(idx.items[ground.idx[k]].no);
  const gone = []; for (let k = 0; k < flat.n; k++) { const no = idx.items[flat.idx[k]].no; if (!shown.has(no)) gone.push(no); } assert.equal(gone.length, ground.hidden);
  const cam = camAt(low); for (const no of gone.slice(0, 20)) { const m = idx.byNo.get(no); assert.equal(P.groundHides(T, cam.x, cam.y, cam.z, m.x, m.y + 4, m.z), true, `memorial ${no} left out: the ground lies between`); }
  // a memorial the viewer picked is drawn even where the ground would hide it
  const pickedNo = gone[0], L1 = lay(low, { on: false, selected: pickedNo, T }), L2 = lay(low, { on: true, selected: pickedNo, T });
  assert.equal(L1.n, 1); assert.equal(idx.items[L1.idx[0]].no, pickedNo); assert.equal(L1.hidden, 0); assert.ok([...Array(L2.n).keys()].some(k => idx.items[L2.idx[k]].no === pickedNo), 'the picked memorial is among the marks with the layer on');
  // from a height above the whole field (the shell's overview) the ground hides almost nothing, and the layer says nothing is hidden when it is off
  const SH = [-(T.W - 6159.71124233597) / 2, (T.H - 6123.013528649131) / 2], top = lay({ x: 700 + SH[0], y: 1900, z: 1600 + SH[1], yaw: Math.atan2(-1100, -1900), pitch: Math.atan2(-1900, Math.hypot(-1100, -1900)), fov: 55 }, { on: true, selected: -1, T });
  assert.ok(top.n > 300 && top.hidden <= 5, `overview: ${top.n} marks, ${top.hidden} behind the ground`);
  const off = lay(low, { on: false, selected: -1, T }); assert.equal(off.n, 0); assert.equal(off.hidden, 0);
});
test('names and panels: a name is not put under a panel, a mark may be; the rectangles are those the shell\'s top bar, dock, drawer and left column give', () => {
  const idx = P.buildIndex(mem, T), it = idx.byNo.get(46), cam = camAt(P.poseAround(T, it.x, it.z, { dist: 240, height: 95 })), vp = new Float32Array(16), w = 1280, h = 720; P.viewProj(cam, w / h, vp);
  const lay = state => { const L = P.newLayout(idx.n); P.layoutMarks(idx, vp, cam, w, h, state, L); return L; }, box = (L, k) => { const q = idx.items[L.idx[k]]; return [L.sx[k] + 9, L.sy[k] - 16 - 13, L.sx[k] + 9 + q.lblW, L.sy[k] - 16 + 5]; };
  const free = lay({ on: true, selected: -1 }); assert.ok(free.nLabels >= 3, `${free.nLabels} names without panels`);
  // a panel over the first name: that mark keeps its mark and loses its name; nothing named is under the panel
  const k0 = free.lab[0], b0 = box(free, k0), panel = [b0[0] - 6, b0[1] - 6, b0[2] + 6, b0[3] + 6], no0 = idx.items[free.idx[k0]].no, av = [panel];
  assert.equal(P.underPanel(av, b0[0], b0[1] + 13, b0[2] - b0[0]), true); assert.equal(P.underPanel(av, b0[2] + 200, b0[1] + 13, 120), false); assert.equal(P.underPanel([], b0[0], b0[1] + 13, 100), false);
  const L = lay({ on: true, selected: -1, avoid: av }); assert.equal(L.n, free.n, 'the marks themselves are the same'); assert.ok(L.nLabels >= 1);
  const named = []; for (let i = 0; i < L.nLabels; i++) { const b = box(L, L.lab[i]); named.push(idx.items[L.idx[L.lab[i]]].no); assert.ok(!(b[0] < panel[2] && b[2] > panel[0] && b[1] < panel[3] && b[3] > panel[1]), `the name of memorial ${named[i]} lies under the panel`); }
  assert.ok(!named.includes(no0), 'the memorial under the panel is not named'); let marked = false; for (let k = 0; k < L.n; k++) if (idx.items[L.idx[k]].no === no0) marked = true; assert.ok(marked, 'it is still marked');
  // an empty list, or none, changes nothing
  assert.deepEqual([...lay({ on: true, selected: -1, avoid: [] }).lab], [...free.lab]); assert.deepEqual([...lay({ on: true, selected: -1, avoid: null }).lab], [...free.lab]);
  // the whole picture covered: no name at all, but every mark is still there (and the picked memorial is still named)
  const none = lay({ on: true, selected: -1, avoid: [[-10, -10, w + 10, h + 10]] }); assert.equal(none.nLabels, 0); assert.equal(none.n, free.n);
  const sel = lay({ on: true, selected: no0, avoid: [[-10, -10, w + 10, h + 10]] }); assert.equal(sel.nLabels, 1, 'the picked memorial is named even under a panel'); assert.equal(idx.items[sel.idx[sel.lab[0]]].no, no0);
});
// ---------------------------------------------------------------- where a label stands when panels cover parts of the picture (the picked memorial's name, the tour pin's label)
test('freeBand: the free stretch of a row around a point lies between the panels that reach into the row; a panel over the point itself blocks the row, a panel outside the row counts for nothing', () => {
  const W = 1280, left = [16, 70, 396, 580], drawer = [868, 66, 1268, 590], top = [0, 0, 1280, 56], dock = [0, 600, 1280, 720];
  assert.deepEqual(P.freeBand(632, 300, 326, W, [], 6), [6, 1274, false]); assert.deepEqual(P.freeBand(632, 300, 326, W, null), [6, 1274, false]);
  assert.deepEqual(P.freeBand(632, 300, 326, W, [left, drawer, top, dock]), [402, 862, false], 'the left column and the drawer bound the row; the top bar and the dock are not in it');
  assert.deepEqual(P.freeBand(632, 20, 46, W, [left, drawer, top]), [6, 1274, true], 'the top bar lies over the point in this row: blocked');
  assert.deepEqual(P.freeBand(632, 600, 626, W, [left, drawer, dock]), [6, 1274, true], 'the dock is over the point in the row below the panels');
  assert.deepEqual(P.freeBand(400, 300, 326, W, [left]), [402, 1274, false], 'a point just right of the left column: the stretch starts a margin from it');
  assert.deepEqual(P.freeBand(632, 300, 326, W, [left, drawer], 20), [416, 848, false], 'the margin is the caller\'s');
});
test('placeLabel: on the right of the place; on the left, above or below when a panel covers the right; inside the free stretch above when none of the four stands clear; the side it last stood on first', () => {
  const W = 1280, H = 720, left = [16, 70, 396, 580], drawer = [868, 66, 1268, 590], ax = 638, ay = 352, o = { gap: 12, up: 30, above: 12 };
  const r1 = P.placeLabel(ax, ay, 330, 26, W, H, [], o); assert.deepEqual(r1, { x: 650, y: 322, side: 'right', cut: false, maxW: 330 }, 'nothing covers it: where the pin\'s label always stood');
  const r2 = P.placeLabel(ax, ay, 330, 26, W, H, [drawer], o); assert.equal(r2.side, 'left'); assert.equal(r2.x, 296); assert.equal(r2.y, 322);
  const r3 = P.placeLabel(ax, ay, 330, 26, W, H, [left, drawer], o); assert.equal(r3.side, 'above', 'the drawer on the right and the left column on the left (the case of the 1280 x 720 picture with a tour stop chosen): centred above the place'); assert.equal(r3.x, 473); assert.equal(r3.y, 314); assert.equal(r3.cut, false);
  const r4 = P.placeLabel(ax, ay, 600, 26, W, H, [left, drawer], o); assert.equal(r4.side, 'band'); assert.equal(r4.cut, true, 'a label of 600 px does not fit the 460 px between the two'); assert.equal(r4.maxW, 460); assert.equal(r4.x, 402); assert.equal(r4.y, 314);
  const r5 = P.placeLabel(ax, ay, 460, 52, W, H, [left, drawer], o); assert.equal(r5.cut, false, 'wrapped to the stretch it fits'); assert.equal(r5.side, 'band'); assert.equal(r5.x, 402); assert.equal(r5.y, 288, 'taller, so it stands higher: its foot is where the foot of a one-line label would be');
  assert.equal(P.placeLabel(ax, ay, 330, 26, W, H, [], { ...o, prefer: 'left' }).side, 'left', 'the side it stood on last time while that still fits'); assert.equal(P.placeLabel(ax, ay, 330, 26, W, H, [left], { ...o, prefer: 'left' }).side, 'right', 'and the first side that fits when that no longer does');
  assert.equal(P.placeLabel(ax, ay, 330, 26, W, H, [], { ...o, prefer: 'nonsense' }).side, 'right', 'a side that is none of the four is ignored');
  // near the top of the picture: the row above does not exist, the row below does
  const r6 = P.placeLabel(ax, 40, 330, 26, W, H, [], o); assert.equal(r6.side, 'right'); assert.ok(r6.y >= 6, `${r6.y}`); const top = [0, 0, 1280, 56], r7 = P.placeLabel(ax, 70, 330, 26, W, H, [top, left, drawer], o); assert.ok(r7.y >= 56 + 2 - 1e-9 || r7.side === 'band', JSON.stringify(r7));
  // a point under a panel is nobody's to help: a label is still given, inside the picture
  const r8 = P.placeLabel(ax, ay, 330, 26, W, H, [[-10, -10, W + 10, H + 10]], o); assert.ok(r8.x >= 6 && r8.x + 330 <= W - 6 && r8.y >= 6 && r8.y + 26 <= H - 6, JSON.stringify(r8));
  // a phone: 390 px wide, no panel: a label of 330 px has no side that fits except centred above; one of 549 px is cut to the width of the picture
  assert.equal(P.placeLabel(195, 360, 330, 26, 390, 844, [], o).side, 'above'); const ph = P.placeLabel(195, 360, 549, 26, 390, 844, [], o); assert.equal(ph.cut, true); assert.equal(ph.maxW, 378); assert.equal(ph.x, 6);
});
test('wrapLines and wrapHeight: a label that fits is one line; one that does not takes the lines its text needs (a tenth more than an even fill), never fewer than two, and the box is that many lines tall', () => {
  assert.equal(P.wrapLines(330, 330), 1); assert.equal(P.wrapLines(330, 500), 1); assert.equal(P.wrapLines(600, 460), 2); assert.equal(P.wrapLines(600, 300), 3); assert.equal(P.wrapLines(600, 61), 31, 'a stretch narrower than the label\'s own chrome counts as a room of 20 px: 556 px of text in lines of 20 px, a tenth more');
  assert.equal(P.wrapLines(331, 330), 2); assert.ok(P.wrapLines(2000, 100) >= 20); assert.equal(P.wrapHeight(32, 1), 32); assert.equal(P.wrapHeight(32, 2), 39.2); assert.equal(P.wrapHeight(32, 3), 54.8);
});
test('placeLabel, 4000 pictures: a label that is not cut is on the picture and, when it stands beside the place, under no panel; one that is cut is cut to a stretch narrower than itself; the answer is the same for the same question', () => {
  let seed = 12345; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296, ri = (a, b) => Math.floor(a + rnd() * (b - a + 1));
  const hit = (b, r) => b[0] < r[2] && b[2] > r[0] && b[1] < r[3] && b[3] > r[1]; let sides = { right: 0, left: 0, above: 0, below: 0, band: 0 }, cuts = 0;
  for (let n = 0; n < 4000; n++) {
    const phone = rnd() < .3, W = phone ? 390 : ri(900, 1920), H = phone ? 844 : ri(560, 1080), av = [];
    if (!phone || rnd() < .5) av.push([16, ri(56, 90), ri(330, 420), ri(300, H - 100)]);                                   // the left column
    if (rnd() < .6) av.push(phone ? [0, ri(200, H - 150), W, H] : [W - ri(300, 440), 66, W - 12, ri(300, H - 120)]);      // the drawer (a sheet over the foot of a phone)
    if (rnd() < .5) av.push([0, 0, W, 56]); if (rnd() < .5) av.push([0, H - 90, W, H]);                                     // the top bar, the dock
    let ax, ay, tries = 0; do { ax = ri(10, W - 10); ay = ri(10, H - 10); tries++; } while (tries < 50 && av.some(r => ax >= r[0] && ax <= r[2] && ay >= r[1] && ay <= r[3]));
    if (av.some(r => ax >= r[0] && ax <= r[2] && ay >= r[1] && ay <= r[3])) continue;                                         // only places that are not under a panel
    const bw = ri(60, 700), bh = rnd() < .5 ? 26 : ri(26, 80), o = { gap: 12, up: 30, above: 12, prefer: ['right', 'left', 'above', 'below', null][ri(0, 4)] }, a = P.placeLabel(ax, ay, bw, bh, W, H, av, o), again = P.placeLabel(ax, ay, bw, bh, W, H, av, o);
    assert.deepEqual(a, again); assert.ok(['right', 'left', 'above', 'below', 'band'].includes(a.side)); sides[a.side]++;
    const box = [a.x, a.y, a.x + bw, a.y + bh];
    if (a.cut) { cuts++; assert.ok(a.side === 'band' && a.maxW < bw && a.maxW >= 0, JSON.stringify(a)); continue; }
    assert.ok(box[0] >= 6 - 1e-6 && box[2] <= W - 6 + 1e-6, `case ${n}: ${JSON.stringify(a)} is off the picture sideways (${W} wide)`);
    if (a.side !== 'band') { assert.ok(box[1] >= 6 - 1e-6 && box[3] <= H - 6 + 1e-6, `case ${n}: off the picture`); for (const r of av) assert.ok(!hit(box, r), `case ${n}: ${a.side} label ${JSON.stringify(box)} lies under the panel ${JSON.stringify(r)}`); }
    else { const fb = P.freeBand(ax, a.y, a.y + bh, W, av); if (!fb[2]) for (const r of av) assert.ok(!hit(box, r), `case ${n}: band label ${JSON.stringify(box)} lies under the panel ${JSON.stringify(r)}`); }
  }
  assert.ok(sides.right > 100 && sides.left > 20 && sides.above > 20 && sides.band > 20 && cuts > 20, `all kinds of answer were exercised: ${JSON.stringify(sides)}, ${cuts} cut`);
});
test('the picked memorial is always named and its "later memorial" always read: its name goes to the other side of the mark, above or below it, when a panel covers the place beside it; it is shortened (never the words after it) when no stretch is wide enough', () => {
  const idx = P.buildIndex(mem, T), W = 1280, H = 720, st = tierMark.style('inferred'), vp = new Float32Array(16), left = [16, 70, 396, 580], drawer = [868, 66, 1268, 590], hit = (b, r) => b[0] < r[2] && b[0] + b[2] > r[0] && b[1] < r[3] && b[1] + b[3] > r[1];
  const run = (no, state) => { const it = idx.byNo.get(no), cam = camAt(P.memorialPose(T, it)), L = P.newLayout(idx.n); P.viewProj(cam, W / H, vp); P.layoutMarks(idx, vp, cam, W, H, state, L); const c = recordingContext(); P.drawMarks(c, idx, L, state, st); return { c, L, it, box: c.boxes.at(-1), text: c.texts.at(-1), at: (() => { for (let k = 0; k < L.n; k++) if (idx.items[L.idx[k]].no === no) return [L.sx[k], L.sy[k]]; return null; })() }; };
  const free = run(46, { on: false, selected: 46 }); assert.ok(free.at, 'the mark is in view'); assert.equal(free.box[0], free.at[0] + 9, 'no size or panels given: the label stands where it always stood, on the right of the mark'); assert.equal(free.text, 'Pennsylvania State Memorial · later memorial');
  const shut = run(46, { on: false, selected: 46, w: W, h: H, avoid: [left, drawer] }); assert.ok(shut.at[0] > 500 && shut.at[0] < 780, `the mark is at the middle of the picture: ${shut.at}`);
  assert.equal(shut.text, 'Pennsylvania State Memorial · later memorial'); assert.ok(shut.box[0] >= 6 && shut.box[0] + shut.box[2] <= W - 6, 'on the picture'); assert.ok(!hit(shut.box, left) && !hit(shut.box, drawer), `the name stands under no panel: ${shut.box}`);
  assert.ok(shut.box[1] + shut.box[3] <= shut.at[1] - 5, 'it stands above the mark, not over it');
  const state = { on: false, selected: 46, w: W, h: H, avoid: [left, drawer] }; run(46, state); assert.equal(state.selSide, 'above', 'the side it stands on is kept for the next frame');
  const only = run(46, { on: false, selected: 46, w: W, h: H, avoid: [drawer] }); assert.ok(!hit(only.box, drawer) && only.box[0] + only.box[2] <= drawer[0] - 2, 'with only the drawer open the label goes to the left of the mark');
  // a memorial beyond the ground has the longer label: its name is cut, never "later memorial" or the distance
  const far = run(367, { on: false, selected: 367, w: W, h: H, avoid: [left, drawer] }); assert.ok(far.at, 'the mark is in view'); const it = far.it; assert.equal(it.inside, false);
  assert.match(far.text, / · later memorial · [\d,]+ m beyond the loaded ground$/); assert.ok(far.text.includes('…'), 'the name was shortened'); assert.ok(far.box[2] <= 460 + 1e-6, `the label is no wider than the stretch between the panels: ${far.box[2]}`); assert.ok(!hit(far.box, left) && !hit(far.box, drawer), `${far.box}`);
  const full = `${it.name} · later memorial · ${Math.round(it.beyondM).toLocaleString('en-US')} m beyond the loaded ground`; assert.ok(full.length > far.text.length && far.text.startsWith(it.name.slice(0, 6)));
  // a phone: 390 px wide, a stretch of 378: the name is cut to the room; where the room is smaller than the words after the name, those words stay whole (the name is then one letter)
  const fit = P.fitLabel(recordingContext(), it, 378); assert.match(fit, /^.+… · later memorial · [\d,]+ m beyond the loaded ground$/); assert.ok(fit.length * 6.2 + P.LABEL.pad <= 378 + 1e-6, `${fit.length} characters`); assert.equal(P.fitLabel(recordingContext(), idx.byNo.get(46), 9999), 'Pennsylvania State Memorial · later memorial');
  const tiny = P.fitLabel(recordingContext(), it, 100); assert.match(tiny, /^.… · later memorial · [\d,]+ m beyond the loaded ground$/, 'no room for the words after the name: they are kept, the name is reduced to one letter');
  // the whole picture covered: the picked memorial is still named
  const cover = run(46, { on: false, selected: 46, w: W, h: H, avoid: [[-10, -10, W + 10, H + 10]] }); assert.equal(cover.text, 'Pennsylvania State Memorial · later memorial');
});
test('all 512: flown to and picked, the memorial\'s name stands on the picture, under none of the panels of a desktop with the drawer open or of a phone, and says "later memorial"', () => {
  const idx = P.buildIndex(mem, T), vp = new Float32Array(16), st = tierMark.style('inferred'), hit = (b, r) => b[0] < r[2] && b[0] + b[2] > r[0] && b[1] < r[3] && b[1] + b[3] > r[1];
  const screens = [{ name: 'desktop with the drawer open', W: 1280, H: 720, avoid: [[0, 0, 1280, 56], [0, 600, 1280, 720], [16, 70, 396, 152], [16, 164, 396, 302], [16, 318, 396, 588], [868, 66, 1268, 590]] },
    { name: 'phone', W: 390, H: 844, avoid: [[0, 0, 390, 100], [0, 760, 390, 844]] }];
  for (const sc of screens) {
    let seen = 0, moved = 0, cut = 0; const L = P.newLayout(idx.n), c = recordingContext();
    for (const it of idx.items) {
      const cam = camAt(P.memorialPose(T, it)); P.viewProj(cam, sc.W / sc.H, vp); const state = { on: false, selected: it.no, w: sc.W, h: sc.H, avoid: sc.avoid }; P.layoutMarks(idx, vp, cam, sc.W, sc.H, state, L);
      c.boxes.length = 0; c.texts.length = 0; P.drawMarks(c, idx, L, state, st); if (!c.boxes.length) continue; seen++;                   // the mark is in view (the flight puts it at the middle of the picture)
      const b = c.boxes.at(-1), t = c.texts.at(-1); assert.match(t, / · later memorial/, `${sc.name}: memorial ${it.no}`); if (it.beyondM > 0) assert.match(t, / m beyond the loaded ground$/, `${sc.name}: memorial ${it.no} is beyond the ground`);
      assert.ok(b[0] >= 5.9 && b[0] + b[2] <= sc.W - 5.9 || state.selSide === 'band', `${sc.name}: memorial ${it.no}: the name ${b} is off the picture`);
      if (state.selSide !== 'band') for (const r of sc.avoid) assert.ok(!hit(b, r), `${sc.name}: memorial ${it.no}: the name ${b} (${state.selSide}) lies under the panel ${r}`);
      else { const [l, rr] = P.freeBand(L.sx[0], b[1], b[1] + b[3], sc.W, sc.avoid); assert.ok(b[0] >= l - 1 && b[0] + b[2] <= rr + 1 || /…/.test(t), `${sc.name}: memorial ${it.no}: the name ${b} is out of the free stretch ${l}..${rr}`); }
      if (state.selSide !== 'right') moved++; if (/…/.test(t)) cut++;
    }
    assert.ok(seen >= 500, `${sc.name}: the mark of ${seen} of 512 memorials was in view from its own flight`); assert.ok(moved > 100, `${sc.name}: ${moved} names had to leave the right of the mark`);
    if (sc.W === 390) assert.ok(cut > 0, 'on a phone the longest names are cut');
  }
});
test('drawing: the tier shows as the outline pattern and the shape beside every name; a few canvas calls however many marks; hollow when beyond the ground', () => {
  const idx = P.buildIndex(mem, T), it = idx.byNo.get(46), cam = camAt(P.poseAround(T, it.x, it.z, { dist: 240, height: 95 })), vp = new Float32Array(16), L = P.newLayout(idx.n), w = 1280, h = 720, st = tierMark.style('inferred');
  P.viewProj(cam, w / h, vp); P.layoutMarks(idx, vp, cam, w, h, { on: true, selected: -1 }, L); const c = recordingContext(); const n = P.drawMarks(c, idx, L, { on: true, selected: -1 }, st);
  assert.equal(n, L.n); assert.ok(c.calls.filter(x => x === 'fill').length <= 4 + L.nLabels, 'one fill per group of marks, one per name'); assert.ok(c.calls.filter(x => x === 'stroke').length <= 1 + 2 * L.nLabels);
  assert.deepEqual(c.dashes.find(d => d.length), [3, 2], 'the outline of the marks is dashed for an inferred tier'); assert.equal(c.texts.length, L.nLabels); assert.ok(c.texts.every(t => /later memorial$/.test(t)));
  assert.ok(P.SIDE_COLOR.Union && P.SIDE_COLOR.Confederate && P.SIDE_COLOR.Other);
});

// ---------------------------------------------------------------- the words: card, notice, panel
test('the card of every memorial: well-formed, says later memorial and post-battle, the tier, the open gap of the year, where the position comes from', () => {
  const idx = P.buildIndex(mem, T);
  for (const it of idx.items) {
    const h = P.memorialCardHTML(it, tierMark); assert.deepEqual(markupProblems(h), [], `${it.no} ${it.name}`);
    assert.match(h, /<b>Later memorial\.<\/b>/); assert.match(h, /not part of the 1863 scene/i); assert.match(h, /data-tier="inferred"/); assert.match(h, /data-xm="post-battle"/); assert.match(h, /data-tier="open gap"/); assert.match(h, /The year is not in the site(?:'|&#39;)s data/);
    assert.match(h, /ws-world-EG-MON-01/); assert.match(h, /Park number/); assert.match(h, /data-act="close"/); assert.match(h, /data-act="fly"/); assert.match(h, /<details[^>]*><summary[^>]*>Evidence: /, 'the evidence is a closed section: the card stays short, the label and the year stay in view'); assert.ok(h.indexOf('<details') > h.indexOf('Put up') && h.indexOf('<details') > h.indexOf('data-xm="post-battle"'));
    if (it.inside) assert.doesNotMatch(h, /ws-world-EG-MON-02/); else { assert.match(h, /ws-world-EG-MON-02/); assert.match(h, /beyond the (north|south|east|west)/); }
    if (it.second) assert.match(h, /Second position/);
  }
  const pa = idx.byNo.get(46), h = P.memorialCardHTML(pa, tierMark); assert.match(h, /Pennsylvania State Memorial/); assert.doesNotMatch(h, /data-act="hide"/, 'no button to put the marks away while the layer is off'); assert.match(P.memorialCardHTML(pa, tierMark, { layerOn: true }), /data-act="hide"[^>]*>Hide the marks</); assert.deepEqual(markupProblems(P.memorialCardHTML(pa, tierMark, { layerOn: true })), []); assert.match(h, /Wikipedia: Pennsylvania State Memorial, Gettysburg/);
  const withSrc = idx.items.find(i => i.src); assert.match(P.memorialCardHTML(withSrc, tierMark), new RegExp('its note on the position: ' + P.esc(withSrc.src).slice(0, 20).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
  const sl = P.buildIndex(mem, T, { positions: 'state-list' }).byNo.get(46); assert.match(P.memorialCardHTML(sl, tierMark), /from the site(?:'|&#39;)s second list/);
});
test('everything from the list is escaped: markup in a name, a place line or a source note never reaches the page as markup', () => {
  const d = JSON.parse(JSON.stringify(mem)), m = d.monuments[0]; m.name = 'Alabama <script>alert(1)</script> "State" & \'Monument\''; m.honors = '<img src=x onerror=alert(1)>'; m.loc = '"><b>x</b>'; m.src = '<i>note</i>'; m.mn = '<u>MN</u>'; m.group = '<s>g</s>';
  const idx = P.buildIndex(d, T), it = idx.items[0], h = P.memorialCardHTML(it, tierMark) + P.memorialRowsHTML([it], 0, 1, -1) + P.memorialPanelHTML(idx, { on: false, positions: 'list', integrity: { checked: true }, list: { q: '"><x', side: 'all', group: 'all', where: 'all' } }, tierMark);
  assert.doesNotMatch(h, /<script/i); assert.doesNotMatch(h, /<img src=x/i); assert.doesNotMatch(h, /<b>x<\/b>/); assert.doesNotMatch(h, /<i>note<\/i>/); assert.doesNotMatch(h, /<u>MN<\/u>/); assert.doesNotMatch(h, /<s>g<\/s>/); assert.doesNotMatch(h, /value=""><x/);
  assert.match(h, /&lt;script&gt;/); assert.equal(P.esc(null), ''); assert.equal(P.esc(undefined), ''); assert.equal(P.esc('a&b'), 'a&amp;b');
});
test('the panel and the notice: the words, well-formed, with the layer\'s state and the choice of the nine positions', () => {
  const idx = P.buildIndex(mem, T), o = { on: false, positions: 'list', integrity: { checked: true, ok: true }, list: { q: '', side: 'all', group: 'all', where: 'all' } };
  const h = P.memorialPanelHTML(idx, o, tierMark); assert.deepEqual(markupProblems(h), []);
  for (const re of [/off until you switch them on/, /never objects on the ground/, /512 memorials/, /500 on the loaded ground/, /12 beyond it/, /ws-world-EG-MON-01/, /ws-world-EG-MON-02/, /Post-battle/, /data-tier="inferred"/, /data-tier="open gap"/, /Bachelder/, /id="xm-pos"/, /Search 512 later memorials/, /id="xm-list"/, /id="xm-count"/, /id="xm-key"/, /hollow: beyond the loaded ground/, /The dashed outline is the tier, inferred/]) assert.match(h, re);
  assert.doesNotMatch(h, /id="xm-on" checked/); assert.match(P.memorialPanelHTML(idx, { ...o, on: true }, tierMark), /id="xm-on" checked/);
  assert.match(P.memorialPanelHTML(idx, { ...o, positions: 'state-list' }, tierMark), /<option value="state-list" selected>/); assert.doesNotMatch(h, /no way to check the list against the hash/); assert.match(P.memorialPanelHTML(idx, { ...o, integrity: { checked: false } }, tierMark), /no way to check the list against the hash/);
  assert.match(P.memorialPanelHTML(idx, { ...o, list: { ...o.list, side: 'Union' } }, tierMark), /data-side="Union" aria-pressed="true"/);
  const n = P.noticeHTML(idx.counts, tierMark); assert.deepEqual(markupProblems(n), []); assert.match(n, /Later memorials shown/); assert.match(n, /Put up after the battle: not part of the 1863 scene/); assert.match(n, /512 marks, 12 of them beyond the loaded ground/); assert.match(n, /data-act="hide"/); assert.match(n, /data-act="about"/); assert.match(n, /data-tier="inferred"/);
  assert.match(P.COPY.layer, /none is part of the 1863 scene/); assert.match(P.COPY.what, /put up after the battle/i); assert.match(P.COPY.what, /not part of the 1863 scene/i);
});
test('the card and the notice stay short where the left column is crowded: the year (or its gap) and the ground come before the group and the park number, the pills are one row, the notice has two rows with its button in the first', () => {
  const idx = P.buildIndex(mem, T), pa = idx.byNo.get(46), h = P.memorialCardHTML(pa, tierMark), at = s => h.indexOf(`<dt>${s}</dt>`);
  assert.ok(at('Remembers') > 0 && at('Remembers') < at('Where') && at('Where') < at('Put up') && at('Put up') < at('Ground') && at('Ground') < at('Group') && at('Group') < at('Park number'), 'the order of the rows');
  const pills = h.slice(h.indexOf('<div style="display:flex;gap:6px'), h.indexOf('<dl>')); assert.equal((pills.match(/class="pill"/g) || []).length, 3, 'the tier, post-battle and the side: one row'); assert.doesNotMatch(pills, /No\. 46/);
  assert.match(h, /<dt>Group<\/dt><dd>[^<]*· no\. 46 of the list<\/dd>/, 'the number in the list is a row, not a pill');
  const n = P.noticeHTML(idx.counts, tierMark), say = n.indexOf('Put up after the battle: not part of the 1863 scene');
  assert.ok(n.indexOf('data-tier="inferred"') < n.indexOf('Later memorials shown') && n.indexOf('Later memorials shown') < n.indexOf('data-act="hide"') && n.indexOf('data-act="hide"') < say && say < n.indexOf('data-act="about"'), 'row one: tier, name, Hide; row two: the sentence and the link to the panel');
  assert.equal((n.match(/class="xm-h"/g) || []).length, 1); assert.equal((n.match(/class="xm-t"/g) || []).length, 1);
});
test('what the "later" label rests on is in the library text of Bachelder\'s guide of 1889, word for word, on the printed pages named', { skip: !fs.existsSync(path.join(REPO, 'tmp/library/ws9')) && 'NOT RUN: tmp/library/ws9 is not in this checkout (the library is local scratch)' }, () => {
  const f = fs.readdirSync(path.join(REPO, 'tmp/library/ws9')).find(x => x.startsWith(P.BASIS.library + '__')); assert.ok(f, 'the text of the guide is in the library');
  const text = fs.readFileSync(path.join(REPO, 'tmp/library/ws9', f), 'utf8').replace(/-\n/g, '').replace(/\s+/g, ' ').toLowerCase();
  // the running heads of the book: "22 gettysburg." on an even page, "how to see the field properly. 23" on an odd one; a quote is on the page of the last head before it
  const heads = [...text.matchAll(/(?:(\d{1,3}) gettysburg\.|how to see the field properly\. (\d{1,3}))/g)].map(m => ({ at: m.index, page: +(m[1] || m[2]) }));
  for (const q of P.BASIS.quotes) { const at = text.indexOf(q.text.toLowerCase()); assert.ok(at >= 0, `not found in the text: "${q.text}"`); const h = heads.filter(x => x.at < at).pop(); assert.ok(h, 'a running head before the quote'); assert.equal(h.page, q.page, `"${q.text}" stands after the head of printed page ${h.page}, the label says ${q.page}`); }
  assert.match(P.COPY.basis, /Gettysburg: What to See, and How to See It, 1889, pages 21 and 22/);
});

// ---------------------------------------------------------------- the years some reports print
test('the years file is fit against the list: 75 memorials (34 by the list\'s own name, 41 by the park number the list gives them), each with the report, the page and the quotation; one hedged year is inferred, the rest documented', () => {
  assert.deepEqual(P.validateYears(years, mem), []); assert.equal(years.years.length, 75); assert.equal(years.years.filter(y => y.tier === 'inferred').length, 1); assert.equal(years.years.filter(y => y.tier === 'documented').length, 74); assert.equal(years.years.filter(y => y.via === 'name').length, 34); assert.equal(years.years.filter(y => y.via === 'park number').length, 41);
  for (const y of years.years) { const m = byNo(y.no); assert.equal(y.name, m.name); assert.ok(y.year > 1863 && y.year < 2030); assert.ok(years.sources[y.source].url.startsWith('https://www.npshistory.com/publications/gett/')); assert.ok(y.quote.includes(String(y.year)));
    if (y.via === 'name') { assert.ok((y.quote + ' ' + (y.says || '')).includes(y.name)); assert.match(y.printedPage, /^Page \d+ of \d+$/); assert.ok(y.pdfPage >= 20 && y.pdfPage <= 64); } else { assert.equal(y.source, 'NPS-CLR-1STDAY'); assert.equal(P.normMN(y.mnPrinted), m.mn, 'the report\'s park number is the one the list gives'); assert.match(y.printedPage, /^Page \d{3}$/); assert.ok(y.pdfPage >= 396 && y.pdfPage <= 440); } }
  const nc = years.years.find(y => y.no === 8); assert.equal(nc.year, 1929); assert.equal(nc.tier, 'documented'); assert.equal(nc.quote, 'CE 1929 Memorialized Monument/marker is erected: North Carolina State Monument');
  const pa26 = years.years.find(y => y.no === 379); assert.deepEqual([pa26.year, pa26.yearTo, pa26.approx, pa26.tier], [1888, 1900, true, 'inferred']); assert.equal(P.yearText(pa26), 'about 1888 to 1900'); assert.equal(P.yearText(years.years.find(y => y.no === 103)), '1883 to 1889'); assert.equal(P.yearText(nc), '1929');
  // the names of the list that two entries share, and the ones a report continues with a position marker, are not in it
  for (const no of [174, 175, 444, 445, 458, 460, 132, 140, 485, 394, 327, 434]) assert.ok(!years.years.some(y => y.no === no), `no year is entered for ${no} ${byNo(no).name}`);
});
test('a years file that is not fit is refused with the reason: another name, a memorial twice, a year before the battle, a quotation without the name, a hedged year called documented, an unknown report', () => {
  const clone = () => JSON.parse(JSON.stringify(years)); let d = clone(); d.years[0].name = 'Alabama State Monument'; assert.match(P.validateYears(d, mem).join(' | '), /is not the list's name/);
  d = clone(); d.years[1].no = d.years[0].no; assert.match(P.validateYears(d, mem).join(' | '), /given twice/); d = clone(); d.years[0].year = 1862; assert.match(P.validateYears(d, mem).join(' | '), /is not a year after the battle/);
  d = clone(); d.years[0].quote = 'CE 1929 Memorialized'; assert.match(P.validateYears(d, mem).join(' | '), /quotation does not hold the name and the year/); d = clone(); const h = d.years.find(y => y.no === 379); h.tier = 'documented'; assert.match(P.validateYears(d, mem).join(' | '), /hedges \(ca\.\) is not documented/);
  d = clone(); d.years[0].source = 'NPS-NOWHERE'; assert.match(P.validateYears(d, mem).join(' | '), /is not described/); d = clone(); d.years[0].no = 99999; assert.match(P.validateYears(d, mem).join(' | '), /not a memorial of the list/); d = clone(); d.years.find(y => y.no === 103).yearTo = 1880; assert.match(P.validateYears(d, mem).join(' | '), /end of the range/);
  const dup = JSON.parse(JSON.stringify(mem)); dup.monuments[8].name = dup.monuments[7].name; d = clone(); assert.match(P.validateYears({ ...d, years: [{ ...d.years[0], no: dup.monuments[7].no, name: dup.monuments[7].name, quote: dup.monuments[7].name + ' 1929' }], sources: d.sources }, dup).join(' | '), /two memorials of that name/);
  assert.match(P.validateYears({}, mem).join(), /no years or no sources/); assert.match(P.checkLaterMemorials(mem, T, { ...years, years: [{ ...years.years[0], year: 1700 }] }).problems.join(' | '), /not a year after the battle/);
});
test('a memorial with a year says so on its card with the report, the page and the quotation, and has no gap for it; one without keeps the open gap; the rows and the panel say how many', () => {
  const idx = P.buildIndex(mem, T, { years }), nc = idx.byNo.get(8), h = P.memorialCardHTML(nc, tierMark);
  assert.deepEqual(markupProblems(h), []); assert.match(h, /<b>1929<\/b>/); assert.match(h, /National Park Service, Cultural Landscapes Inventory: Pickett(?:'|&#39;)s Charge Battlefield, Gettysburg National Military Park \(2024\), PDF page 44 \(Page 39 of 131\)/); assert.match(h, /“CE 1929 Memorialized Monument\/marker is erected: North Carolina State Monument”/);
  assert.match(h, /data-tier="documented"/); assert.doesNotMatch(h, /The year is not in the site(?:'|&#39;)s data/); assert.doesNotMatch(h, /ws-world-EG-MON-01/); assert.match(h, /None for this memorial: a report prints its year\./);
  const h26 = P.memorialCardHTML(idx.byNo.get(379), tierMark); assert.match(h26, /about 1888 to 1900/); assert.match(h26, /data-tier="inferred"/); assert.match(h26, /The report says "ca\.": the year is about, not exact/);
  const none = idx.byNo.get(1), hn = P.memorialCardHTML(none, tierMark); assert.match(hn, /The year is not in the site(?:'|&#39;)s data/); assert.match(hn, /ws-world-EG-MON-01/); assert.match(hn, /data-tier="open gap"/);
  const far = idx.items.find(i => i.year && !i.inside), hf = far ? P.memorialCardHTML(far, tierMark) : ''; if (far) { assert.match(hf, /ws-world-EG-MON-02/); assert.doesNotMatch(hf, /ws-world-EG-MON-01/); }
  assert.deepEqual(idx.counts.years, { documented: 74, inferred: 1, openGap: 437 }); assert.match(P.memorialRowsHTML([nc], 0, 1, -1), /put up 1929/); assert.doesNotMatch(P.memorialRowsHTML([none], 0, 1, -1), /put up/);
  const panel = P.memorialPanelHTML(idx, { on: false, positions: 'list', integrity: { checked: true }, list: { q: '', side: 'all', group: 'all', where: 'all' } }, tierMark); assert.match(panel, /For 75 of the 512 a National Park Service report prints the year for the same memorial \(by its name, or by the park number the site gives it\)/); assert.match(panel, /74 documented, 1 inferred/); assert.match(panel, /For the other 437 the year is an open gap/);
  const noYears = P.memorialPanelHTML(P.buildIndex(mem, T), { on: false, positions: 'list', integrity: { checked: true }, list: { q: '', side: 'all', group: 'all', where: 'all' } }, tierMark); assert.doesNotMatch(noYears, /National Park Service report prints the year/);
  for (const m of idx.items) assert.deepEqual(markupProblems(P.memorialCardHTML(m, tierMark)), [], m.name);
});
test('a memorial whose year comes by its park number: the card says dedicated, gives the report, the page and the quotation, and says in the evidence how the entry was matched; no other memorial has it', () => {
  const idx = P.buildIndex(mem, T, { years }), it = idx.byNo.get(450), h = P.memorialCardHTML(it, tierMark);
  assert.deepEqual(markupProblems(h), []); assert.match(h, /<b>1895<\/b> <span class="mini">\(dedicated\)<\/span>/); assert.match(h, /Cultural Landscape Report for First Day - Union 1st Corps Battlefield, Gettysburg National Military Park \(2021\), PDF page 396 \(Page 368\)/);
  assert.match(h, /“In 1895, the 143rd Pennsylvania Infantry” and, in the same entry, “dedicated its monument at the southwest corner of Chambersburg Road”/);
  assert.match(h, /<th>The year<\/th>/); assert.match(h, /under the park number MN038-E, the number the site gives it \("MN 38-E"; no other memorial of the site has it\), under the heading “Infantry Monument Group - 143rd Pennsylvania \(3\.4\) MN038-E”, which shares the words "143rd", "Pennsylvania" with the site's name/);
  assert.doesNotMatch(h, /The year is not in the site(?:'|&#39;)s data/); assert.doesNotMatch(h, /ws-world-EG-MON-01/); assert.match(P.memorialRowsHTML([it], 0, 1, -1), /put up 1895/);
  const hn = P.memorialCardHTML(idx.byNo.get(8), tierMark); assert.doesNotMatch(hn, /<th>The year<\/th>/, 'a memorial matched by its own name has no such row'); assert.match(P.memorialCardHTML(idx.byNo.get(37), tierMark), /<b>1985<\/b> <span class="mini">\(installed\)<\/span>/); assert.match(P.memorialCardHTML(idx.byNo.get(195), tierMark), /<b>1885<\/b> <span class="mini">\(the year in the tag of its entry\)<\/span>/);
  for (const no of [450, 51, 83, 52, 490]) assert.ok(idx.byNo.get(no).year, `${no} has its year`); for (const no of [458, 460, 442, 443, 143, 144, 492]) assert.equal(idx.byNo.get(no).year, null, `${no} keeps the open gap`);
  const none = idx.byNo.get(458), hg = P.memorialCardHTML(none, tierMark); assert.match(hg, /ws-world-EG-MON-01/); assert.match(hg, /data-tier="open gap"/);
});
test('a years file whose park-number rows are not fit is refused with the reason (negative controls of the page\'s own check)', () => {
  const clone = () => JSON.parse(JSON.stringify(years)), row = d => d.years.find(y => y.no === 450), bad = (f, re) => { const d = clone(); f(d, row(d)); assert.match(P.validateYears(d, mem).join(' | '), re); };
  bad((d, r) => { r.mnPrinted = 'MN039-E'; r.printed = r.printed.replace('MN038-E', 'MN039-E'); }, /is not the number the list gives it/); bad((d, r) => { r.mnPrinted = 'MN38'; }, /is not the number the list gives it|printed heading does not hold the park number/);
  bad((d, r) => { r.printed = r.printed.replace('MN038-E', ''); }, /printed heading does not hold the park number/); bad((d, r) => { r.agree = ['143rd']; }, /fewer than two words/); bad((d, r) => { r.agree = ['143rd', 'Maine']; }, /"Maine" is not in both the report's heading and the list's name/);
  bad((d, r) => { r.year = 1896; }, /quotation does not hold the year/); bad((d, r) => { r.what = 'erected'; }, /is not one of dedicated, installed, dated/); bad((d, r) => { r.what = 'installed'; }, /does not say it was installed/); bad((d, r) => { delete r.what; }, /does not say what the report says was done/);
  bad((d, r) => { r.via = 'guess'; }, /neither "name" nor "park number"/); bad((d, r) => { r.tier = 'plausible-procedural'; }, /the tier is plausible-procedural/); bad((d, r) => { r.pdfPage = 0; }, /no page/); bad((d, r) => { r.source = 'NPS-NOWHERE'; }, /is not described/);
  const two = JSON.parse(JSON.stringify(mem)); two.monuments.find(m => m.no === 451 || (m.no !== 450 && m.name === byNo(450).name)).mn = byNo(450).mn; assert.match(P.validateYears(years, two).join(' | '), /is the list's for 2 memorials, not one/);
  const q = clone(); q.years.find(y => y.no === 8).what = 'dedicated'; assert.match(P.validateYears(q, mem).join(' | '), /does not say it was dedicated/, 'a name row that says what was done must show it in its quotation');
  bad((d, r) => { r.quote = r.quote + ' which held the right flank of the brigade in the fight of that day'; }, /quotation is \d+ words; a quotation is a short phrase of at most 14/); bad((d, r) => { r.says = r.says + ' and Reynolds Avenue and more words of the entry that go on'; }, /second phrase is \d+ words/); bad((d, r) => { r.says = '  '; }, /second phrase is empty/);
  bad((d, r) => { r.printed = r.printed + ' CRIS- HS:009761 NR Resource (Object) FMSS Location: 236273 Contributing'; }, /printed heading is \d+ words/); bad((d, r) => { delete r.says; }, /does not say it was dedicated/);
  const nm = clone(), r8 = nm.years.find(y => y.no === 8); r8.quote = 'CE 1929 Memorialized Monument/marker is erected:'; r8.says = 'North Carolina State Monument'; assert.deepEqual(P.validateYears(nm, mem), [], 'the name may be in the second phrase'); r8.says = 'Alabama State Monument'; assert.match(P.validateYears(nm, mem).join(' | '), /quotation does not hold the name and the year/);
  const cardL = P.memorialCardHTML(P.buildIndex(mem, T, { years: nm }).byNo.get(8), tierMark); assert.match(cardL, /an|and, in the same entry/);
  assert.deepEqual(P.validateYears({ ...years, years: years.years.filter(y => y.via !== 'park number'), sources: years.sources }, mem), [], 'the first 34 alone are fit too (a file without park-number rows is the file of before)');
  const old = clone(); for (const y of old.years) { delete y.via; delete y.what; } old.years = old.years.filter(y => y.source !== 'NPS-CLR-1STDAY'); delete old.sources['NPS-CLR-1STDAY']; assert.deepEqual(P.validateYears(old, mem), [], 'a row without "via" is read as a row by name (the file of 2026-11-13)');
});

test('the words a visitor reads (every card, row, panel, notice, label and announcement, and the tour\'s) hold none of the words the page copy checks of the browser specs forbid', () => {
  const FORBIDDEN = /\b(AI|A\.I\.|Claude|Anthropic|LLM|language model|generated|automated|subagent|agent|prompt)\b/i, strip = h => String(h).replace(/<[^>]*>/g, ' '), idx = P.buildIndex(mem, T, { years }), tour = readJSON('site-tour-stops.json'), B = P.tourBookmarks(tour, T), texts = [];
  texts.push(...Object.values(P.COPY), P.LAYER.title, P.TOUR.title, P.noticeHTML(idx.counts, tierMark), P.memorialPanelHTML(idx, { on: true, positions: 'list', integrity: { checked: false }, list: { q: '', side: 'all', group: 'all', where: 'all' } }, tierMark), P.tourPanelHTML(B, 3, tierMark), P.tourRowsHTML(B, 3));
  for (const it of idx.items) texts.push(P.memorialCardHTML(it, tierMark), P.memorialRowsHTML([it], 0, 1, -1), it.lbl, P.memorialSay(it), P.groundLine(it));
  for (const m of P.marksFor(idx, { on: true, selected: -1 })) texts.push(m.label); for (const b of B) texts.push(P.tourSay(b), P.tourPinText(b));
  for (const t of texts) assert.doesNotMatch(strip(t), FORBIDDEN, strip(t).slice(0, 120));
  assert.ok(texts.length > 1500);
});

// ---------------------------------------------------------------- the module in a stand-in page
async function visit(fn, o = {}) {
  const doc = installFakeDocument(), env = await standIn(o); overrideData(o.override); try { return await fn(env, doc); } finally { overrideData(null); doc.restore(); }
}
test('module: at entry the layer is OFF, nothing is drawn, no canvas exists, no scene hook is asked for; the switch, the panel and the notice carry the post-battle label', () => visit(async ({ th, ctx, log, left, stage }, doc) => {
  await M.init(ctx);
  assert.equal(log.toggles.length, 1); const sw = log.toggles[0]; assert.equal(sw.id, 'later-memorials'); assert.match(sw.title, /post-battle/); assert.match(sw.title, /not part of the 1863 scene/); assert.equal(sw.get(), false);
  assert.equal(log.panels.length, 1); assert.equal(log.panels[0].id, 'later-memorials'); assert.equal(log.panels[0].title, 'Later memorials');
  assert.equal(doc.made.filter(n => n.tagName === 'CANVAS').length, 0, 'no canvas is made while the layer is off'); assert.equal(log.hooks, 0); assert.equal(log.timeCalls.length, 0);
  const chip = left.querySelector('#xm-chip'), card = left.querySelector('#xm-card'); assert.ok(chip && card); assert.equal(chip.hidden, true); assert.equal(card.hidden, true); assert.equal(chip.innerHTML, '');
  assert.equal(chip.getAttribute('role'), 'note'); assert.equal(left.children[1], chip, 'the notice stands right under the clock face'); assert.equal(left.children[3], card, 'the card stands after the shell\'s own card'); assert.ok(th.root.querySelector('#xm-style'), 'its own style element');
  M.update(frameOf(th.cam)); M.update(frameOf(th.cam)); assert.equal(doc.made.filter(n => n.tagName === 'CANVAS').length, 0, 'update does nothing while off'); assert.equal(th.sitePlaces.memorials.isOn(), false); assert.equal(th.sitePlaces.memorials.drawn(), 0);
  assert.deepEqual(th.sitePlaces.memorials.counts().total, 512); assert.equal(th.sitePlaces.memorials.integrity().ok, true); assert.equal(th.sitePlaces.memorials.positions(), 'list');
  M.dispose();
}));
test('module: switched on it draws the marks on its own canvas under the shell\'s overlay, the notice appears; the same camera draws nothing again; a moved camera draws again; off removes it all', () => visit(async ({ th, ctx, log, left, stage, overlay }, doc) => {
  await M.init(ctx); const sw = log.toggles[0], it = th.sitePlaces.memorials;
  await sw.set(true); assert.equal(sw.get(), true); assert.equal(it.isOn(), true);
  const chip = left.querySelector('#xm-chip'); assert.equal(chip.hidden, false); assert.match(chip.innerHTML, /Later memorials shown/); assert.match(chip.innerHTML, /not part of the 1863 scene/);
  const cam = camAt(P.poseAround(th.T, ...th.T.xz(-77.2352, 39.8081), { dist: 240, height: 95 })); Object.assign(th.cam, cam);
  M.update(frameOf(th.cam)); const cv = doc.made.find(n => n.tagName === 'CANVAS'); assert.ok(cv, 'the canvas is made when there is something to mark'); assert.equal(cv.id, 'xm-marks'); assert.equal(cv.getAttribute('aria-hidden'), 'true'); assert.equal(cv.style.cssText, 'pointer-events:none');
  assert.equal(stage.children.indexOf(cv), stage.children.indexOf(overlay) - 1, 'right under the shell\'s own overlay'); assert.equal(cv.width, 1280); assert.equal(cv.height, 720);
  const c = cv.getContext(); assert.ok(it.drawn() > 5 && it.marksInView() > 5, `${it.drawn()} marks drawn`); const n1 = c.calls.length, paints = c.calls.filter(x => x === 'fill' || x === 'stroke').length; assert.ok(n1 > 10 && paints > 0 && paints <= 5 + 2 * P.LABEL.max + 2, `${paints} fills and strokes for ${it.drawn()} marks (${n1} path calls)`);
  M.update(frameOf(th.cam)); assert.equal(c.calls.length, n1, 'the same camera: the same marks, nothing is drawn again');
  th.cam.yaw += .2; M.update(frameOf(th.cam)); assert.ok(c.calls.length > n1, 'a moved camera draws again');
  assert.equal(log.hooks, 0, 'never a scene hook'); assert.equal(log.timeCalls.length, 0);
  await sw.set(false); assert.equal(it.isOn(), false); assert.equal(chip.hidden, true); assert.equal(chip.innerHTML, ''); assert.equal(cv.removed, true); assert.equal(cv.width, 0, 'the canvas gave its memory back'); assert.equal(it.drawn(), 0); assert.equal(it.marksInView(), 0);
  M.update(frameOf(th.cam)); assert.equal(doc.made.filter(n => n.tagName === 'CANVAS').length, 1, 'off again: no second canvas is made');
  M.dispose();
}));
test('module: a memorial picked from the list opens its card, flies the camera, marks just that one while the layer is off, and putting it away takes the canvas down', () => visit(async ({ th, ctx, log, left }, doc) => {
  await M.init(ctx); const it = th.sitePlaces.memorials, card = left.querySelector('#xm-card');
  assert.equal(it.counts().years.documented, 74); assert.equal(it.select(8), true); assert.match(card.innerHTML, /<b>1929<\/b>/); assert.match(card.innerHTML, /North Carolina State Monument/); it.select(-1);
  assert.equal(it.select(46, { say: true }), true); assert.equal(it.selected(), 46); assert.equal(card.hidden, false); assert.match(card.innerHTML, /Pennsylvania State Memorial/); assert.match(card.innerHTML, /Later memorial\./); assert.match(log.said.at(-1), /^Selected Pennsylvania State Memorial, a later memorial\.$/);
  M.update(frameOf(th.cam)); const cv = doc.made.find(n => n.tagName === 'CANVAS'); assert.ok(cv, 'one picked while the layer is off: its mark is on the picture'); assert.ok(it.drawn() <= 1);
  assert.equal(it.flyTo(46), true); assert.equal(log.flights.length, 1); const f = log.flights[0].pose; assert.ok([f.x, f.y, f.z, f.yaw, f.pitch, f.fov].every(Number.isFinite)); assert.equal(f.fov, 62); assert.match(log.said.at(-1), /^Flying to Pennsylvania State Memorial, a later memorial\.$/);
  assert.equal(it.select(99999), false); assert.equal(it.selected(), 46, 'a number that is not in the list changes nothing'); assert.equal(it.flyTo(99999), false);
  th.select(3); assert.equal(it.selected(), -1, 'a unit picked in the shell takes the place of the memorial'); assert.equal(card.hidden, true);
  it.select(46); th.selectObject(5); assert.equal(it.selected(), -1, 'so does a structure');
  it.select(46); const fly = card.children.find(c => c.dataset.act === 'fly'), close = card.children.find(c => c.dataset.act === 'close'); assert.ok(fly && close, 'the card has its two buttons'); const flights = log.flights.length; fly.fire('click'); assert.equal(log.flights.length, flights + 1, 'the Fly to button flies to the picked memorial');
  close.fire('click'); assert.equal(it.selected(), -1, 'the close button puts it away'); assert.equal(card.hidden, true);
  M.update(frameOf(th.cam)); assert.equal(cv.removed, true, 'nothing marked and nothing picked: the canvas is taken down');
  M.dispose();
}));
test('module: the picked memorial\'s name stands clear of the panels the shell shows (the drawer, the left column), is read through th.sitePlaces.memorials.label(), and goes back beside the mark when the panels go', () => visit(async ({ th, ctx, left, root, clock, shellCard }, doc) => {
  await M.init(ctx); const it = th.sitePlaces.memorials, chip = left.querySelector('#xm-chip'), card = left.querySelector('#xm-card'), idx = P.buildIndex(readJSON('site-memorials.json'), th.T);
  clock.rect = { left: 16, top: 70, width: 380, height: 82 }; shellCard.hidden = true; chip.rect = { left: 16, top: 160, width: 380, height: 80 }; card.rect = { left: 16, top: 318, width: 380, height: 270 };
  const drawer = new FakeEl('aside'); drawer.id = 'bt-drawer'; drawer.rect = { left: 868, top: 66, width: 400, height: 524 }; root.append(drawer);
  const panels = () => [clock, chip, card, drawer].filter(n => !n.hidden).map(n => [n.rect.left, n.rect.top, n.rect.left + n.rect.width, n.rect.top + n.rect.height]), hit = (b, r) => b.x < r[2] && b.x + b.w > r[0] && b.y < r[3] && b.y + b.h > r[1];
  assert.equal(it.label(), null, 'nothing picked: no label'); it.select(46); Object.assign(th.cam, camAt(P.memorialPose(th.T, idx.byNo.get(46)))); M.update(frameOf(th.cam)); const l1 = it.label(); assert.ok(l1, 'the picked memorial has a label on the picture');
  assert.equal(l1.text, 'Pennsylvania State Memorial · later memorial'); assert.equal(card.hidden, false); assert.deepEqual(panels().filter(r => hit(l1, r)), [], `no panel covers the name: ${JSON.stringify(l1)}`); assert.ok(l1.x >= 6 && l1.x + l1.w <= 1274, 'on the picture');
  // the beyond-the-ground memorial: the longer label is cut to the stretch between the panels, its words after the name are whole
  it.select(367); Object.assign(th.cam, camAt(P.memorialPose(th.T, idx.byNo.get(367)))); M.update(frameOf(th.cam)); const l2 = it.label(); assert.ok(l2); assert.match(l2.text, / · later memorial · [\d,]+ m beyond the loaded ground$/); assert.deepEqual(panels().filter(r => hit(l2, r)), [], `no panel covers the name: ${JSON.stringify(l2)}`);
  // the panels go: the name is beside the mark again (the first place), and putting the pick away leaves no label
  drawer.hidden = true; card.hidden = true; chip.hidden = true; clock.hidden = true; th.bus.emit('resize'); M.update(frameOf({ ...th.cam, yaw: th.cam.yaw + .001 })); await new Promise(r => setTimeout(r, 450));       // the panels are read again at most every 400 ms
  M.update(frameOf({ ...th.cam, yaw: th.cam.yaw + .002 })); const l3 = it.label(); assert.ok(l3); assert.equal(l3.side, 'right', 'with nothing over the picture the name is on the right of the mark, as it always was');
  it.select(-1); assert.equal(it.label(), null); M.dispose();
}));
test('module: a memorial card makes room as the shell\'s own cards do (the root says data-card on), the notice gives way to it, the card carries the button that puts the marks away, and none of it is taken from a unit or structure card', () => visit(async ({ th, ctx, left, root, log }) => {
  await M.init(ctx); const it = th.sitePlaces.memorials, chip = left.querySelector('#xm-chip'), card = left.querySelector('#xm-card'); await it.setOn(true); assert.equal(chip.dataset.compact, undefined, 'with no card the notice is shown');
  assert.notEqual(root.dataset.card, 'on'); it.select(46); assert.equal(root.dataset.card, 'on'); assert.equal(chip.dataset.compact, '1', 'the card says the same as the notice, so the notice gives way (display none by the layer\'s own style)'); it.select(8); assert.equal(root.dataset.card, 'on'); it.select(-1); assert.equal(root.dataset.card, 'off'); assert.equal(chip.dataset.compact, undefined, 'the notice is back');
  const css = th.root.querySelector('#xm-style').textContent; assert.match(css, /#xm-chip\[data-compact\]\{display:none\}/);
  // the button on the card: present while the layer is on, puts the marks away and closes the card
  it.select(46); const hide = card.children.find(c => c.dataset.act === 'hide'); assert.ok(hide, 'Hide the marks is on the card of a layer that is on'); assert.match(card.innerHTML, />Hide the marks</); hide.fire('click'); await new Promise(r => setTimeout(r, 10)); assert.equal(it.isOn(), false); assert.equal(it.selected(), -1); assert.equal(card.hidden, true); assert.equal(chip.dataset.compact, undefined);
  // a memorial picked while the layer is off has no such button; it gains it when the layer is switched on
  it.select(46); assert.ok(!card.children.find(c => c.dataset.act === 'hide'), 'no button while the layer is off'); await it.setOn(true); assert.ok(card.children.find(c => c.dataset.act === 'hide'), 'the button appears when the layer comes on'); assert.equal(it.selected(), 46); it.select(-1);
  // the shell picks a unit: its card has the mark (the shell sets it), the memorial gives way and leaves it alone
  it.select(46); th.select(3); root.dataset.card = 'on'; assert.equal(it.selected(), -1); assert.equal(root.dataset.card, 'on', 'the unit card keeps the mark'); th.state.selected = -1; root.dataset.card = 'off';
  it.select(46); th.selectObject(5); root.dataset.card = 'on'; assert.equal(root.dataset.card, 'on'); th.state.selectedObj = -1; root.dataset.card = 'off';
  it.select(46); assert.equal(root.dataset.card, 'on'); M.dispose(); assert.equal(root.dataset.card, 'off', 'Back gives the mark back');
}));
test('module: a memorial beyond the loaded ground is flown to from the edge and says so; the camera never leaves the loaded ground', () => visit(async ({ th, ctx, log }) => {
  await M.init(ctx); const it = th.sitePlaces.memorials, idx = P.buildIndex(mem, T), beyond = idx.items.filter(i => !i.inside);
  for (const b of beyond) { it.select(b.no); assert.equal(it.flyTo(b.no), true); const f = log.flights.at(-1).pose; assert.ok(Math.abs(f.x) < T.W / 2 && Math.abs(f.z) < T.H / 2, `${b.no} ${b.name}`); assert.match(log.said.at(-1), /beyond the (north|south|east|west)[a-z-]* edge of the loaded ground/); }
  assert.equal(log.flights.length, 12); M.dispose();
}));
test('module: the choice of the nine state memorials\' position is announced, rebuilds the marks and survives a picked card', () => visit(async ({ th, ctx, log, left }) => {
  await M.init(ctx); const it = th.sitePlaces.memorials; it.select(46); const card = left.querySelector('#xm-card'), before = card.innerHTML;
  assert.equal(it.setPositions('state-list'), true); assert.equal(it.positions(), 'state-list'); assert.match(log.said.at(-1), /second list/); assert.notEqual(card.innerHTML, before); assert.match(card.innerHTML, /from the site(?:'|&#39;)s second list/);
  assert.equal(it.setPositions('state-list'), false, 'no change'); assert.equal(it.setPositions('nowhere'), false); assert.equal(it.positions(), 'state-list'); assert.equal(it.setPositions('list'), true); assert.match(log.said.at(-1), /Monuments list/);
  M.dispose();
}));
test('module: the panel draws all 512 rows, searches, filters by side, group and ground, shows more, switches the layer, picks a row and flies to it', () => visit(async ({ th, ctx, log }) => {
  await M.init(ctx); const it = th.sitePlaces.memorials, panel = log.panels[0], box = new FakeEl('div'), sc = new Scope('panel-test'), sleep = ms => new Promise(r => setTimeout(r, ms));
  try {
    panel.render(box, th, sc); const list = box.querySelector('#xm-list'), count = box.querySelector('#xm-count'), rows = () => list.children.filter(c => c.tagName === 'BUTTON' && c.dataset.no);
    assert.deepEqual(markupProblems(box.innerHTML), []); assert.equal(rows().length, 60); assert.match(count.textContent, /^512 of 512 memorials\./); assert.ok(box.querySelector('#xm-more'), 'a button for the rest of the list');
    box.querySelector('#xm-more').fire('click'); assert.equal(rows().length, 180, 'show more adds 120');
    const q = box.querySelector('#xm-q'); q.value = 'pennsylvania state'; q.fire('input'); await sleep(260); assert.ok(rows().some(r => r.dataset.no === '46'), 'the search finds no. 46'); assert.match(count.textContent, /^[1-9]\d* of 512 memorials/); assert.ok(rows().length < 20);
    q.value = 'zzzz no such memorial'; q.fire('input'); await sleep(260); assert.equal(rows().length, 0); assert.match(list.innerHTML, /No memorial matches\./); assert.match(count.textContent, /^0 of 512/);
    q.value = ''; q.fire('input'); await sleep(260); assert.match(count.textContent, /^512 of 512/);
    box.querySelector('[data-side="Confederate"]').fire('click'); assert.match(count.textContent, /^40 of 512/); box.querySelector('[data-side="all"]').fire('click'); assert.match(count.textContent, /^512 of 512/);
    box.querySelector('[data-where="beyond"]').fire('click'); assert.match(count.textContent, /^12 of 512/); box.querySelector('[data-where="on"]').fire('click'); assert.match(count.textContent, /^500 of 512/); box.querySelector('[data-where="all"]').fire('click');
    const g = box.querySelector('#xm-group'), name = th.sitePlaces.memorials.counts().groups[1]; g.value = name.name; g.fire('change'); assert.match(count.textContent, new RegExp('^' + name.n + ' of 512'));  g.value = 'all'; g.fire('change');
    const sw = box.querySelector('#xm-on'); assert.equal(sw.checked, false); sw.checked = true; sw.fire('change'); await sleep(10); assert.equal(it.isOn(), true, 'the panel\'s own switch turns the layer on'); sw.checked = false; sw.fire('change'); await sleep(10); assert.equal(it.isOn(), false);
    const pos = box.querySelector('#xm-pos'); pos.value = 'state-list'; pos.fire('change'); assert.equal(it.positions(), 'state-list'); pos.value = 'list'; pos.fire('change'); assert.equal(it.positions(), 'list');
    q.value = 'pennsylvania state'; q.fire('input'); await sleep(260); const flights = log.flights.length; rows().find(r => r.dataset.no === '46').fire('click'); assert.equal(it.selected(), 46); assert.equal(log.flights.length, flights + 1); assert.match(log.said.at(-1), /Flying to Pennsylvania State Memorial/);
    sc.dispose(); assert.equal(box.live('click').length, 0, 'the panel\'s listeners end with its scope');
  } finally { sc.dispose(); M.dispose(); }
}));
test('module: the notice has the two buttons: About opens the panel, Hide switches the layer off', () => visit(async ({ th, ctx, log, left }) => {
  await M.init(ctx); const it = th.sitePlaces.memorials, chip = left.querySelector('#xm-chip'); await it.setOn(true);
  const about = chip.children.find(c => c.dataset.act === 'about'), hide = chip.children.find(c => c.dataset.act === 'hide'); assert.ok(about && hide && markupProblems(chip.innerHTML).length === 0);
  about.fire('click'); assert.deepEqual(log.panelsOpened, ['later-memorials']); assert.equal(it.isOn(), true);
  hide.fire('click'); await new Promise(r => setTimeout(r, 10)); assert.equal(it.isOn(), false); assert.equal(chip.hidden, true);
  M.dispose();
}));
test('module: a tap on a mark picks it, a tap on empty picture puts the pick away, a drag or a long press is not a tap, a tap on a control over the picture is ignored', () => visit(async ({ th, ctx, stage, glCanvas, left }, doc) => {
  await M.init(ctx); const it = th.sitePlaces.memorials; await it.setOn(true);
  const idx = P.buildIndex(mem, T), m = idx.byNo.get(46); Object.assign(th.cam, camAt(P.poseAround(T, m.x, m.z, { dist: 160, height: 60 }))); M.update(frameOf(th.cam));
  const vp = new Float32Array(16), o = [0, 0, 0]; P.viewProj(th.cam, 1280 / 720, vp); assert.equal(P.project(vp, idx.X[m.i], idx.Y[m.i], idx.Z[m.i], 1280, 720, o), true);
  const tap = (x, y, extra = {}, up = {}) => { glCanvas.fire('pointerdown', { clientX: x, clientY: y, ...extra }); return glCanvas.fire('pointerup', { clientX: x, clientY: y, ...extra, ...up }); };
  tap(o[0], o[1] - 3); assert.equal(it.selected(), 46, 'the tap on the mark of the Pennsylvania State Memorial picked it');
  tap(40, 600); assert.equal(it.selected(), -1, 'a tap on empty picture puts it away');
  glCanvas.fire('pointerdown', { clientX: o[0], clientY: o[1] - 3 }); glCanvas.fire('pointerup', { clientX: o[0] + 60, clientY: o[1] - 3 }); assert.equal(it.selected(), -1, 'a drag is not a tap');
  const realNow = performance.now.bind(performance); let t = 1000; performance.now = () => t; try { glCanvas.fire('pointerdown', { clientX: o[0], clientY: o[1] - 3 }); t = 2000; glCanvas.fire('pointerup', { clientX: o[0], clientY: o[1] - 3 }); } finally { performance.now = realNow; } assert.equal(it.selected(), -1, 'a long press is not a tap');
  const btn = new (stage.constructor)('button'); stage.append(btn); btn.fire('pointerdown', { clientX: o[0], clientY: o[1] - 3 }); btn.fire('pointerup', { clientX: o[0], clientY: o[1] - 3 }); assert.equal(it.selected(), -1, 'a tap that lands on a control over the picture is ignored');
  th.state.selected = 3; tap(o[0], o[1] - 3); assert.equal(it.selected(), -1, 'when a unit is picked in the shell the shell\'s pick comes first'); th.state.selected = -1;
  M.dispose();
}));
test('module: Escape puts the card away when no drawer is open; the layer\'s keyboard has no listener on the document', () => visit(async ({ th, ctx, stage, left }) => {
  await M.init(ctx); const it = th.sitePlaces.memorials; it.select(46); stage.fire('keydown', { key: 'Escape' }); assert.equal(it.selected(), -1);
  it.select(46); th.state.panel = 'views'; stage.fire('keydown', { key: 'Escape' }); assert.equal(it.selected(), 46, 'with a drawer open Escape belongs to the drawer'); th.state.panel = null;
  M.dispose();
}));
test('module: Back leaves nothing: every element, listener and registration of the visit is gone, and a second visit starts fresh with the layer off', () => visit(async ({ th, ctx, log, left, stage, glCanvas, overlay }, doc) => {
  await M.init(ctx); const it = th.sitePlaces.memorials; await log.toggles[0].set(true); it.select(46); M.update(frameOf(th.cam));
  const card0 = doc.made.find(n => n.id === 'xm-card'); assert.ok(doc.made.find(n => n.id === 'xm-marks') && card0);
  M.dispose();
  for (const n of doc.made) assert.equal(n.removed || n.parentNode === null, true, `${n.tagName}#${n.id} is out of the page`); assert.equal(th.sitePlaces, undefined, 'the theatre carries no trace of the layer');
  assert.equal(left.querySelector('#xm-chip'), null); assert.equal(left.querySelector('#xm-card'), null); assert.equal(th.root.querySelector('#xm-style'), null); assert.equal(stage.querySelector('#xm-marks'), null);
  for (const [name, el] of [['stage', stage], ['card', card0]]) for (const type of ['pointerdown', 'pointerup', 'keydown', 'click']) assert.equal(el.live(type).length, 0, `${name}: no live ${type} listener after dispose`);
  for (const name of ['select', 'select-obj', 'resize']) assert.equal((th.bus.m.get(name) || new Set()).size, 0, `no bus subscription to ${name} after dispose`);
  assert.equal(M.update(frameOf(th.cam)), undefined, 'a call after dispose does nothing'); M.dispose();
  // a second visit on the same module object: init again, everything fresh, the layer off, nothing remembered
  const second = await standIn(); await M.init(second.ctx); const it2 = second.th.sitePlaces.memorials; assert.equal(it2.isOn(), false); assert.equal(it2.selected(), -1); assert.equal(it2.positions(), 'list'); assert.equal(second.log.toggles.length, 1); assert.equal(second.log.toggles[0].get(), false);
  assert.equal(second.left.children.filter(c => c.id === 'xm-chip').length, 1); M.dispose();
}));
test('module: data that fails its checks is not shown and says why; a visit that ended while the list was read starts nothing', async () => {
  const bad = JSON.parse(fs.readFileSync(path.join(APP, 'data/site-memorials.json'), 'utf8')); bad.monuments[10].lat += 0.0001;
  await visit(async ({ ctx, log }, doc) => { overrideData({ 'site-memorials.json': JSON.stringify(bad) }); await assert.rejects(M.init(ctx), /no longer matches the hash recorded with it \(monuments\); it is not shown/); assert.equal(log.toggles.length, 0, 'nothing is registered'); assert.equal(doc.made.length, 0, 'nothing is made'); });
  const unfit = JSON.parse(JSON.stringify(mem)); unfit.monuments[2].name = 'Boundary Stone';
  await visit(async ({ ctx, log }) => { overrideData({ 'site-memorials.json': JSON.stringify(unfit) }); await assert.rejects(M.init(ctx), /not fit to show: .*does not name a monument/); assert.equal(log.toggles.length, 0); });
  await visit(async ({ ctx, log }) => { overrideData({ 'site-memorials.json': 'not json' }); await assert.rejects(M.init(ctx)); });
  await visit(async ({ ctx, log }) => { overrideData({}); const orig = globalThis.fetch; globalThis.fetch = async () => new Response('nope', { status: 503 }); try { await assert.rejects(M.init(ctx), /could not be read \(HTTP 503\)/); } finally { globalThis.fetch = orig; } });
  await visit(async ({ th, ctx, log }, doc) => { th.dead = true; await M.init(ctx); assert.equal(log.toggles.length, 0); assert.equal(doc.made.length, 0); assert.equal(th.sitePlaces, undefined); M.dispose(); });
});
test('module: the module file asks for nothing it must not: no scene hook, no clock, no document or window listener, no random numbers, no wall clock in what is drawn', () => {
  for (const f of ['monuments.mjs', 'site-places.mjs']) { const src = fs.readFileSync(path.join(APP, 'src/ext', f), 'utf8').replace(/\/\/.*$/gm, '');
    assert.doesNotMatch(src, /addSceneHook|\.R\.ext\s*=|setTime\(|setPlaying\(|setSpeed\(/, f); assert.doesNotMatch(src, /document\.addEventListener|window\.addEventListener|globalThis\.addEventListener/, f); assert.doesNotMatch(src, /Math\.random|Date\.now|new Date\(/, f);
    assert.doesNotMatch(src, /\b(localStorage|sessionStorage|indexedDB)\b/, `${f}: nothing is remembered between visits`); }
});
