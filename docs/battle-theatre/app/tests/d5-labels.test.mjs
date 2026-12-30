// Software-GL review 2026-12-24, defect D5 (staged patch visual-d4-d7): map labels crossed by dashed structure outlines and cut before their own number ("Wall on Oak Ridge (Baxter's brigade, about 14..." for "about 14:00-15:00 Jul 1"),
// and an "H" hospital badge over the label of the later memorial "15th & 50th New York Engineers Monument".
//   node --test docs/battle-theatre/app/tests/d5-labels.test.mjs
// What is pinned: (1) fitLabel never cuts a number (every word with a digit of the name is in the drawn lines, on a real corpus of the structures' long names and on random names), and the old cut (name.slice(0, 44) and the 260 px ellipsis)
// loses the number on the very names the review lists (the negative control); (2) the overlay claims the whole wrapped box and, while deferLabels is on, paints its words only when flushLabels() runs, i.e. after the structure outlines;
// (3) drawStructureMarks paints the outlines, then the held labels, then the badges, with the later-memorial label boxes cut out of the outlines and a badge moved off any label (with a leader line to its building), never skipped.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { fitLabel, wrapWords, hasDigit, ellipsize, LabelPlacer } from '../src/label-placer.mjs';
import { Overlay, LABEL_MAX_W, WORKS_LABEL } from '../src/overlay.mjs';
import { drawStructureMarks, badgeSpot, BADGE_R, BADGE_STEPS, overlaps } from '../src/structures/overlay.mjs';
import { drawMarks } from '../src/ext/site-places.mjs';

const measure = t => t.length * 5.8;
// the long names of structures/structures.json (copied as the structures file prints them), the ones that hold a number marked
const NAMES = [
  "Wall on Oak Ridge (Baxter's brigade, about 14:00-15:00 Jul 1)",
  'Low stone wall at the foot of Cemetery Ridge (the wall the 71st Pennsylvania held, about 100 yd long)',
  "Latimer's battalion, about 20 guns in five batteries (Chesapeake, Alleghany, 1st Md, Lee, Rockbridge loaned from Dance)",
  "Upper Culp's Hill (60th NY upper crest, 102nd and 149th in the saddle, 137th lower crest, 78th reserve)",
  'Stone wall (Chamberlain\'s sharpshooters, about 150 yd east of Little Round Top) and the wall used by 20th Maine Company B',
  'Wiedrich (1st NY I), Ricketts (Pa. F&G); Stewart (Battery B, 4th US) in a lunette; Battery L, 1st NY',
  'Stone wall near the Trostle house (Bigelow\'s second position, about 18:00-18:30)',
  'Stone wall in Pardee Field (attacked about Jul 3 by the 1st Maryland PHB)',
  '"Heavy stone wall" about 10 rods behind the 123rd NY\'s breastwork',
  'East Cemetery Hill, lunettes near the gatehouse (Stewart\'s Battery B, 4th US occupied a lunette; Battery L, 1st NY also marked)',
  'Low stone wall at the Leister farm (Gardner photographed it July 6, 1863)',
  "Right-hand end of Greene's line, running back along a ridge crest toward the Baltimore Pike; where the line dropped into the swale",
];
const digitWords = s => s.split(/\s+/).filter(hasDigit);
const drawn = r => r.lines.join(' ');

test('fitLabel: the name of the review (Baxter) is drawn whole on two lines, its hour and date are there', () => {
  const r = fitLabel(NAMES[0], LABEL_MAX_W, measure, 3); assert.equal(r.cut, false); assert.equal(r.lines.length, 2); assert.ok(r.lines.every(l => measure(l) <= LABEL_MAX_W)); assert.equal(r.lines.join(' '), NAMES[0]); assert.ok(drawn(r).includes('14:00-15:00 Jul 1)'));
});
test('fitLabel: on the corpus of long structure names no number is ever cut (every word with a digit is drawn), every line fits, at most three lines unless the digits need more', () => {
  for (const n of NAMES) for (const maxLines of [2, 3]) {
    const r = fitLabel(n, LABEL_MAX_W, measure, maxLines), words = r.lines.join(' ').split(/\s+/).map(w => w.replace(/…$/, ''));
    for (const w of digitWords(n)) assert.ok(words.includes(w.replace(/[,;:]+$/, '')) || words.includes(w), `"${w}" of "${n}" is drawn (maxLines ${maxLines}): ${JSON.stringify(r.lines)}`);
    for (const l of r.lines) assert.ok(measure(l) <= LABEL_MAX_W || !l.includes(' '), `a line fits: "${l}"`);
    assert.ok(r.lines.length <= Math.max(maxLines + 1, 4) || r.cut === false, 'lines ' + r.lines.length);
  }
});
test('fitLabel: when words must be left out they are digit-free words from the END of the name, marked with an ellipsis, and nothing before a digit is left out (random names)', () => {
  let s = 20261224; const rnd = () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296, pick = a => a[Math.floor(rnd() * a.length)];
  const W = ['wall', 'ridge', 'about', 'battery', 'guns', 'near', 'the', 'house', 'on', 'of', 'Culp\'s', 'Hill', 'lane', 'orchard', 'works', 'brigade', 'regiment', 'Pike', 'Road'], D = ['14:00-15:00', '20', '1st', '123rd', '6', '3-inch', '150', 'Jul', '1863'];
  let cuts = 0, kept = 0;
  for (let t = 0; t < 400; t++) {
    const n = Array.from({ length: 4 + Math.floor(rnd() * 26) }, () => (rnd() < 0.22 ? pick(D) : pick(W))).join(' '), r = fitLabel(n, 200, measure, 2), out = r.lines.join(' ').split(/\s+/).map(w => w.replace(/…$/, ''));
    if (r.cut) { cuts++; assert.ok(r.lines.at(-1).endsWith('…'), 'the cut says so'); } else kept++;
    const need = digitWords(n).map(w => w.replace(/[,;:]+$/, '')); for (const w of need) assert.ok(out.includes(w), `"${w}" kept in "${n}" -> ${JSON.stringify(r.lines)}`);
    // the drawn words are the name's own words in the same order (a subsequence), nothing is invented
    const src = n.split(/\s+/).map(w => w.replace(/[,;:]+$/, '')); let i = 0; for (const w of out) { while (i < src.length && src[i] !== w) i++; assert.ok(i < src.length, `"${w}" is a word of the name, in order`); i++; }
  }
  assert.ok(cuts > 20 && kept > 20, `both paths ran (cut ${cuts}, whole ${kept})`);
});
test('negative control: the old cut (a fixed 44 characters, or the 260 px ellipsis on one line) loses the number of the names the review lists, so the test above would have failed on it', () => {
  const old44 = n => (n.length > 46 ? n.slice(0, 44) + '…' : n), oldW = n => ellipsize(n, LABEL_MAX_W, measure);
  assert.ok(!old44(NAMES[0]).includes('14:00'), old44(NAMES[0])); assert.ok(!oldW(NAMES[0]).includes('14:00-15:00'), oldW(NAMES[0]));
  let lost = 0; for (const n of NAMES) if (digitWords(n).some(w => !old44(n).includes(w))) lost++; assert.ok(lost >= 8, 'the old cut loses a number in ' + lost + ' of the ' + NAMES.length + ' names');
  let kept = 0; for (const n of NAMES) { const r = fitLabel(n, LABEL_MAX_W, measure, 3); if (digitWords(n).every(w => drawn(r).includes(w.replace(/[,;:]+$/, '')))) kept++; } assert.equal(kept, NAMES.length);
});
test('wrapWords and fitLabel: a word wider than the line stays whole on its own line; an empty name has no lines; a short name is one line unchanged', () => {
  assert.deepEqual(wrapWords(['aaaaaaaaaaaaaaaaaaaa', 'b'], 30, measure), ['aaaaaaaaaaaaaaaaaaaa', 'b']); assert.deepEqual(fitLabel('', 100, measure), { lines: [], cut: false }); assert.deepEqual(fitLabel('16 VT', 100, measure), { lines: ['16 VT'], cut: false });
});

// ---- the overlay: claims the wrapped box, holds the words back while deferLabels is on
function recorder() {
  const log = [], state = {};
  const c = new Proxy({}, { get(_, k) { if (k === 'measureText') return s => ({ width: String(s).length * 6 }); if (k === 'setLineDash') return a => log.push(['dash', Array.from(a)]); if (k in state) return state[k]; return (...a) => log.push([String(k), a]); }, set(_, k, v) { state[k] = v; log.push(['set:' + String(k), v]); return true; } });
  return { c, log };
}
function mkOverlay(W = 800, H = 800) {
  const { c, log } = recorder(), cw = 80, k = 2 / W * cw, vp = new Float32Array(16); vp[0] = k; vp[9] = k; vp[10] = 1; vp[15] = cw; vp[12] = -cw; vp[13] = -cw;     // screen x = world x, screen y = H - world z
  const st = { n: 0, present: new Uint8Array(0), cx: new Float32Array(0), cz: new Float32Array(0), sig: new Float32Array(0), footprint(i, o) { return o; } };
  const ov = new Overlay({ canvas: { getContext: () => c, width: W, height: H }, stage: st, layer: { units: [] }, cam: { vp }, T: { h: () => 0 }, scope: { add() {} } }); ov.resize(W, H, 1); ov.show = true; ov.placer.reset(W, H);
  return { ov, log, c };
}
const fills = log => log.filter(e => e[0] === 'fillText').map(e => String(e[1][0]));
test('Overlay.label with WORKS_LABEL wraps the name, claims the whole box (not one line), draws it on a backing, and skips it (counted) when the box is taken', () => {
  const a = mkOverlay(); assert.equal(a.ov.label(a.c, NAMES[0], 100, 300, '#ffd27a', 11.5, 1, LABEL_MAX_W, WORKS_LABEL), true);
  assert.equal(a.ov.placer.boxes.length, 1); const [x, y, w, h] = a.ov.placer.boxes[0]; assert.ok(h > 2 * 11.5, 'a two-line box, height ' + h);
  assert.deepEqual(fills(a.log).join(' '), NAMES[0], 'both lines are painted: the number is there'); assert.ok(a.log.some(e => e[0] === 'fillRect'), 'on a backing'); assert.ok(w <= LABEL_MAX_W + 6);
  assert.equal(a.ov.label(a.c, 'second', 110, 300 + 3, '#fff', 11.5, 1), false, 'a label over the claimed box is refused'); assert.equal(a.ov.labelsSkipped, 1);
  const old = mkOverlay(); old.ov.label(old.c, NAMES[0], 100, 300, '#ffd27a', 11.5, 1); assert.ok(!fills(old.log).join(' ').includes('14:00-15:00'), 'control: without the option the one-line ellipsis cuts the number');
});
test('a wrapped name is taller than a line and may not fit where one line did: WORKS_LABEL tries one box above before it is skipped (counted once) and a thin line then joins it to the mark it names; a label that stays has no line; a unit label has the one place it always had', () => {
  const a = mkOverlay(); a.ov.placer.claim(90, 295, 300, 20);                                         // another label where the name would stand (a unit's "45 NC" under the line of a wall)
  assert.equal(a.ov.label(a.c, NAMES[0], 100, 300, '#ffd27a', 11.5, 1, LABEL_MAX_W, WORKS_LABEL), true, 'placed at the next place');
  const box = a.ov.placer.boxes.at(-1); assert.ok(box[1] + box[3] <= 295 + 1e-6, 'above the taken box, not over it: ' + JSON.stringify(box)); assert.ok(fills(a.log).join(' ').includes('14:00-15:00 Jul 1)'), 'and whole');
  const ln = a.log.findIndex(e => e[0] === 'lineTo'); assert.ok(ln > 0, 'a leader line joins it to its mark'); assert.ok(Math.abs(a.log[ln - 1][1][0] - (100 + WORKS_LABEL.lead[0])) < 1e-6 && Math.abs(a.log[ln - 1][1][1] - (300 + WORKS_LABEL.lead[1])) < 1e-6, 'it starts at the mark (6 px left of and 6 px under the label\'s anchor)'); assert.ok(a.log[ln][1][1] <= box[1] + box[3] + 1e-6 && a.log[ln][1][1] >= box[1] - 1e-6, 'and ends at the box');
  const stay = mkOverlay(); stay.ov.label(stay.c, NAMES[0], 100, 300, '#ffd27a', 11.5, 1, LABEL_MAX_W, WORKS_LABEL); assert.ok(!stay.log.some(e => e[0] === 'lineTo'), 'control: a label at its own place has no leader');
  assert.equal(WORKS_LABEL.spots.length, 2, 'two places only: its own and one box above (a label far from its mark names nothing)');
  const b = mkOverlay(); b.ov.placer.claim(0, 0, 800, 800); assert.equal(b.ov.label(b.c, NAMES[0], 100, 300, '#ffd27a', 11.5, 1, LABEL_MAX_W, WORKS_LABEL), false, 'nothing free: skipped'); assert.equal(b.ov.labelsSkipped, 1); assert.equal(b.ov.labelsPlaced, 0);
  const c2 = mkOverlay(); c2.ov.placer.claim(90, 295, 300, 20); assert.equal(c2.ov.label(c2.c, 'unit label', 100, 300, '#fff', 12, 1), false, 'control: a label without spots keeps its one place (refused when it is taken)'); assert.equal(c2.ov.placer.skipped, 1, 'and the placer counts it, as before');
  const f = new LabelPlacer(100, 100); f.claim(10, 10, 20, 20); assert.equal(f.free(5, 5, 20, 20), false); assert.equal(f.free(50, 50, 20, 20), true); assert.equal(f.free(95, 50, 20, 20), false, 'outside the picture'); assert.equal(f.skipped, 0, 'free() counts nothing'); assert.equal(f.boxes.length, 1, 'and claims nothing');
});
test('with deferLabels on, label() claims at once but paints nothing until flushLabels(); the claims keep the call order; a second flush paints nothing; with it off the label paints at once (all earlier callers)', () => {
  const a = mkOverlay(); a.ov.deferLabels = true; assert.ok(a.ov.label(a.c, 'first label', 50, 100, '#fff', 12, 1)); assert.ok(a.ov.label(a.c, 'second label', 50, 130, '#fff', 12, 1));
  assert.equal(fills(a.log).length, 0, 'nothing painted yet'); assert.equal(a.ov.placer.boxes.length, 2, 'both claimed'); assert.equal(a.ov.flushLabels(), 2); assert.deepEqual(fills(a.log), ['first label', 'second label']); assert.equal(a.ov.flushLabels(), 0);
  const b = mkOverlay(); b.ov.label(b.c, 'now', 50, 100, '#fff', 12, 1); assert.deepEqual(fills(b.log), ['now']);
  const d = mkOverlay(); d.ov.deferLabels = true; d.ov.label(d.c, 'held', 50, 100, '#fff', 12, 1); d.ov.draw(0, { objects: false }); assert.equal(d.ov._deferred.length, 0, 'a new frame drops the labels of the last one');
});

// ---- the structure marks: order, badge offset, memorial boxes
const objB = (id, x, z, extra = {}) => ({ id, cls: 'buildings', name: 'Building ' + id, tier: 'documented', c: [x, z], ring: [[x - 5, z - 5], [x + 5, z - 5], [x + 5, z + 5], [x - 5, z + 5]], rec: {}, ...extra });
function mkMarks(objects, { boxes = [], W = 800, H = 800 } = {}) {
  const { ov, log, c } = mkOverlay(W, H), model = { objects, hospitalsOf: o => (o.hospital ? [{ phase: 'open' }] : []) };
  const th = { structs: { model }, state: { layers: { buildings: true, masses: true, fences: true, markers: true, roads: true }, t: 0, selectedObj: -1 }, cam: { x: 400, z: 400 }, T: { h: () => 0 }, sitePlaces: { memorials: { labelBoxes: () => boxes } } };
  return { ov, log, c, th, model };
}
test('badgeSpot: a free place keeps the badge where the building is; a label box on it moves it to the nearest free step; boxes of badges already placed count; the badge is never skipped (all steps taken: it stays, flagged crowded)', () => {
  const free = badgeSpot(400, 300, [], 800, 800); assert.deepEqual([free.x, free.y, free.moved], [400, 300, false]);
  const over = [[380, 290, 80, 17]], m1 = badgeSpot(400, 300, over, 800, 800); assert.equal(m1.moved, true); assert.ok(!overlaps([m1.x - BADGE_R, m1.y - BADGE_R, 2 * BADGE_R, 2 * BADGE_R], over[0])); assert.ok(Math.hypot(m1.dx, m1.dy) <= 22 * 1.5, 'the nearest step, ' + [m1.dx, m1.dy]);
  const b1 = badgeSpot(400, 300, [], 800, 800), twoBadges = badgeSpot(400, 300, [[b1.x - BADGE_R, b1.y - BADGE_R, 2 * BADGE_R, 2 * BADGE_R]], 800, 800); assert.ok(twoBadges.moved, 'a second badge on the same spot moves');
  const all = [[0, 0, 800, 800]], none = badgeSpot(400, 300, all, 800, 800); assert.equal(none.crowded, true); assert.deepEqual([none.x, none.y], [400, 300]);
  const edge = badgeSpot(4, 300, [], 800, 800); assert.ok(edge.x - BADGE_R >= 0 && edge.moved, 'a badge at the edge of the picture is moved inside it'); assert.ok(BADGE_STEPS.length >= 9);
});
test('drawStructureMarks: the outlines are painted first, then the labels the overlay held, then the badges; a hospital badge over the memorial label moves off it with a leader line, and is still drawn', () => {
  // the building stands at screen (400, 400); the memorial layer's label box lies over it
  const memorial = [380, 392, 150, 18], A = mkMarks([objB('b1', 400, 400, { hospital: true }), { id: 'f1', cls: 'fences', name: 'Wall', tier: 'inferred', runs: [[[200, 405], [600, 405]]], c: [400, 405] }], { boxes: [memorial] });
  A.ov.deferLabels = true; A.ov.label(A.c, 'a unit', 100, 100, '#fff', 12, 1); drawStructureMarks(A.th, A.ov);
  const ops = A.log.map(e => e[0]), iStroke = ops.indexOf('stroke'), iLabel = A.log.findIndex(e => e[0] === 'fillText' && e[1][0] === 'a unit'), iBadge = A.log.findIndex(e => e[0] === 'fillText' && e[1][0] === 'H');
  assert.ok(iStroke >= 0 && iLabel > iStroke, 'the held label is painted after the outlines'); assert.ok(iBadge > iLabel, 'the badge after the labels');
  assert.ok(A.log.some(e => e[0] === 'clip' && e[1][0] === 'evenodd'), 'the outlines are clipped round the memorial label'); assert.ok(A.log.some(e => e[0] === 'rect' && e[1][0] === memorial[0] - 2), 'the memorial box (padded) is cut out');
  const H = A.log[iBadge][1], hx = H[1], hy = H[2]; assert.ok(!overlaps([hx - BADGE_R, hy - BADGE_R, 2 * BADGE_R, 2 * BADGE_R], memorial), 'the badge is off the memorial label: ' + [hx, hy]); assert.ok(Math.hypot(hx - 400, hy - 400) > 0, 'and moved');
  assert.ok(A.log.some(e => e[0] === 'lineTo' && Math.abs(e[1][0] - hx) < 1e-3 && Math.abs(e[1][1] - (hy - 0.5)) < 1e-3), 'a leader line runs from the building to the badge');
  // control: with no label under it the badge stays on its building and no leader is drawn
  const B = mkMarks([objB('b1', 400, 400, { hospital: true })]); drawStructureMarks(B.th, B.ov); const h2 = B.log.find(e => e[0] === 'fillText' && e[1][0] === 'H'); assert.ok(h2, 'badge drawn'); assert.ok(Math.abs(h2[1][1] - 400) < 0.01 && Math.abs(h2[1][2] - 0.5 - 400) < 0.01, 'on its building'); assert.ok(!B.log.some(e => e[0] === 'lineTo' && Math.abs(e[1][0] - 400) < 0.01 && Math.abs(e[1][1] - 400) < 0.01), 'no leader line');
  // control: the unfixed behaviour (a badge at the building, ignoring labels) would sit inside the memorial box
  assert.ok(overlaps([400 - BADGE_R, 400 - BADGE_R, 2 * BADGE_R, 2 * BADGE_R], memorial), 'the unmoved badge lies over the label');
});
test('drawStructureMarks: a marker name is wrapped (never cut inside a number) and claims its whole box; a badge moves off a label of the overlay (the placer boxes), too', () => {
  const mk = { id: 'm1', cls: 'markers', name: NAMES[0], tier: 'inferred', c: [300, 500] }, A = mkMarks([mk, objB('b2', 330, 330, { hospital: true })]);
  A.ov.placer.boxes.push([320, 322, 100, 16]);                                        // a label of the overlay over the badge
  drawStructureMarks(A.th, A.ov); const words = fills(A.log).join(' '); assert.ok(words.includes('14:00-15:00 Jul 1)'), 'the marker name keeps its hour and date: ' + words);
  const box = A.ov.placer.boxes.at(-1); const cl = A.ov.placer.boxes.find(b => Math.abs(b[0] - (300 + 8)) < 1e-2); assert.ok(cl && cl[3] > 17, 'the claim is taller than one line: ' + JSON.stringify(cl)); void box;
  const H = A.log.find(e => e[0] === 'fillText' && e[1][0] === 'H'); assert.ok(H, 'badge drawn'); assert.ok(!overlaps([H[1][1] - BADGE_R, H[1][2] - BADGE_R, 17, 17], [320, 322, 100, 16]), 'off the overlay label');
});
test('drawStructureMarks without a structures model still paints the labels the overlay held back (nothing is lost)', () => {
  const a = mkOverlay(); a.ov.deferLabels = true; a.ov.label(a.c, 'kept', 50, 100, '#fff', 12, 1); drawStructureMarks({ structs: null }, a.ov); assert.deepEqual(fills(a.log), ['kept']);
});
test('the later-memorial layer reports the boxes of the names it draws (drawMarks records state.labelBoxes) and the layer exposes them as sitePlaces.memorials.labelBoxes()', () => {
  const { c, log } = recorder(), items = [{ no: 1, lbl: '15th & 50th New York Engineers Monument', name: '15th & 50th New York Engineers Monument' }], L = { n: 1, nLabels: 1, idx: [0], lab: [0], sx: [300], sy: [400], r: [6] }, state = { selected: -1 }, tier = { color: '#9a8cf0', dash: [3, 2], glyph: 'triangle' };
  drawMarks(c, { items, flag: [1] }, L, state, tier); assert.equal(state.labelBoxes.length, 1); const [x, y, w, h] = state.labelBoxes[0]; assert.ok(x >= 300 && w > 100 && h > 10 && y < 400, JSON.stringify(state.labelBoxes[0])); void log;
  const src = fs.readFileSync(new URL('../src/ext/monuments.mjs', import.meta.url), 'utf8'); assert.match(src, /labelBoxes: \(\) =>/);
});
test('the theatre turns deferLabels on when the structure marks follow, and drawStructureMarks flushes the held words before the badges (source order)', () => {
  const t = fs.readFileSync(new URL('../src/theatre.mjs', import.meta.url), 'utf8'), s = fs.readFileSync(new URL('../src/structures/overlay.mjs', import.meta.url), 'utf8');
  assert.match(t, /this\.overlay\.deferLabels = !!this\.structs;/); assert.ok(t.indexOf('this.overlay.deferLabels') < t.indexOf('this.overlay.draw(st.t'), 'set before the overlay draws');
  const f = s.lastIndexOf('ov.flushLabels()'); assert.ok(f > s.indexOf('c.restore(); c.save();') && f < s.indexOf('// hospital badges'), 'flushed after the outlines and before the badges'); void LabelPlacer;
});
