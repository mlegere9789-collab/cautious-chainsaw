// Marks of the evidence overlay beyond the unit outline (gate Q23.3, Q23.5, Q23.8): the plausible-procedural mark on every individual soldier (EG-0001), the gap tray for what has no place,
// and works whose tier shows in the outline pattern and glyph, never in colour alone.
//   node --test docs/battle-theatre/app/tests/overlay-marks.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { Overlay, INDIVIDUAL_MARK_DIST, FILM_INDIVIDUAL_MARK_DIST, FILM_PLATE_ARMY, filmPlateFill, FILM_MARK, FILM_MARK_FAR, FILM_MARK_FADE, FILM_PLATE, FILM_PLATE_FAR, FILM_PLATE_FADE, filmPlateAt, filmMarkAt } from '../src/overlay.mjs';
import { TIER_STYLE } from '../src/config.mjs';

function recorder() {
  const log = []; const state = {};
  const c = new Proxy({}, { get(_, k) { if (k === 'measureText') return s => ({ width: String(s).length * 6 }); if (k === 'setLineDash') return a => log.push(['dash', Array.from(a)]); if (k in state) return state[k]; return (...a) => log.push([String(k), a]); }, set(_, k, v) { state[k] = v; log.push(['set:' + String(k), v]); return true; } });
  return { c, log };
}
// orthographic-like camera: screen x = world x, screen y = H - world z; w (distance) = cw
function mk({ n = 1, men = 6, cw = 80, present = 1, tiers = ['documented'], withPlace = true, W = 800, H = 800, side = undefined } = {}) {
  const { c, log } = recorder(), k = 2 / W * cw, vp = new Float32Array(16); vp[0] = k; vp[9] = k; vp[10] = 1; vp[15] = cw; vp[12] = -cw; vp[13] = -cw;
  const st = { n, present: new Uint8Array(n).fill(present), cx: new Float32Array(n).fill(400), cz: new Float32Array(n).fill(400), sig: new Float32Array(n), footprint(i, o) { o.x = this.cx[i]; o.z = this.cz[i]; o.c = 1; o.s = 0; o.b = [-30, 30, -30, 30]; return o; } };
  if (withPlace) { st.w = { units: Array.from({ length: n }, (_, i) => ({ first: i * men, count: men })) }; st.individualPlace = (g, out) => { out[0] = 100 + (g % 40) * 10; out[1] = 100 + Math.floor(g / 40) * 10; out[2] = 0; return out; }; }
  const units = Array.from({ length: n }, (_, i) => ({ id: 'u' + i, short: 'u' + i, tier: tiers[i % tiers.length], side }));
  const ov = new Overlay({ canvas: { getContext: () => c, width: W, height: H }, stage: st, layer: { units }, cam: { vp }, T: { h: () => 0 }, scope: { add() {} } }); ov.resize(W, H, 1); ov.show = true;
  return { ov, log, st };
}
const count = (log, op) => log.filter(e => e[0] === op).length;

test('Q23.5: every individual soldier of a unit in close view carries the plausible-procedural mark (triangle glyph, its outline pattern and colour)', () => {
  const { ov, log } = mk({ men: 6 }); ov.draw(0, { objects: false });
  const P = TIER_STYLE['plausible-procedural'], i0 = log.findIndex(e => e[0] === 'set:data-individuals'); void i0;
  const tri = log.filter(e => e[0] === 'closePath').length; assert.ok(tri >= 6, 'one triangle per man, counted ' + tri);
  assert.ok(log.some(e => e[0] === 'set:strokeStyle' && e[1] === P.color), 'the individual mark has the colour of the tier'); assert.ok(log.some(e => e[0] === 'dash' && JSON.stringify(e[1]) === JSON.stringify(P.dash)), 'and its outline pattern');
  assert.equal(ov.individualsDrawn, 6, 'the overlay reports how many individuals it marked');
});
test('Q23.5: the individual mark is not thinned: all men of every near unit are marked (no cap), men off screen are culled and counted as culled', () => {
  const a = mk({ n: 3, men: 120 }); a.ov.draw(0, { objects: false }); assert.equal(a.ov.individualsDrawn, 360);
  const far = mk({ n: 1, men: 50, cw: 3000 }); far.ov.draw(0, { objects: false }); assert.equal(far.ov.individualsDrawn, 0, 'beyond the close-view distance the unit mark stands for them');
  assert.ok(INDIVIDUAL_MARK_DIST > 0);
});
test('Q23.5: the unit that is not present has no individual marks; an overlay that is off draws nothing', () => {
  const a = mk({ present: 0 }); a.ov.draw(0, { objects: false }); assert.equal(a.ov.individualsDrawn, 0);
  const b = mk(); b.ov.show = false; b.ov.draw(0, { objects: false }); assert.equal(b.ov.individualsDrawn, 0);
});
test('Q23.8: with open-gap items that have no place, the overlay draws the gap tray (square glyph, gap outline pattern) and says how many', () => {
  const { ov, log } = mk({ present: 0, withPlace: false }); ov.draw(0, { objects: false, gaps: { units: 108, works: 3 } });
  const G = TIER_STYLE['open gap']; assert.ok(log.some(e => e[0] === 'rect'), 'the square glyph of the gap tier'); assert.ok(log.some(e => e[0] === 'dash' && JSON.stringify(e[1]) === JSON.stringify(G.dash)));
  const txt = log.filter(e => e[0] === 'fillText').map(e => e[1][0]).join(' | '); assert.match(txt, /108 units/); assert.match(txt, /3 works/); assert.match(txt, /open gap/i); assert.match(txt, /not drawn/);
  assert.deepEqual(ov.gapTray, { units: 108, works: 3 });
  const none = mk({ present: 0, withPlace: false }); none.ov.draw(0, { objects: false, gaps: { units: 0, works: 0 } }); assert.equal(count(none.log, 'fillText'), 0); assert.equal(none.ov.gapTray, null);
});
test('Q23.8 grammar: the gap tray says "1 work" and "1 unit" in the singular, with "has" and "it", and "works", "units", "have", "they" otherwise', () => {
  const say = g => { const { ov, log } = mk({ present: 0, withPlace: false }); ov.draw(0, { objects: false, gaps: g }); return log.filter(e => e[0] === 'fillText').map(e => e[1][0]).join(' ').replace(/\s+/g, ' '); };
  assert.match(say({ units: 0, works: 1 }), /Open gap: 1 work on the record has no place, so it is not drawn\./);
  assert.match(say({ units: 1, works: 0 }), /Open gap: 1 unit on the record has no place, so it is not drawn\./);
  assert.match(say({ units: 108, works: 1 }), /Open gap: 108 units and 1 work on the record have no place, so they are not drawn\./);
  assert.match(say({ units: 1, works: 2 }), /Open gap: 1 unit and 2 works on the record have no place, so they are not drawn\./);
  assert.match(say({ units: 0, works: 3 }), /Open gap: 3 works on the record have no place, so they are not drawn\./);
  assert.doesNotMatch(say({ units: 108, works: 1 }), /1 works|1 units/);
});
test('Q23.3 works: documented and inferred works differ in outline pattern and glyph, not only in colour', () => {
  const objs = ['documented', 'inferred', 'plausible-procedural', 'open gap'].map((tier, i) => ({ id: 'W' + i, name: 'w' + i, tier, pre_existing: true, line: [{ lng: 0, lat: 0 }, { lng: 1, lat: 1 }] }));
  const sig = {};
  for (const o of objs) { const { ov, log } = mk({ n: 0, withPlace: false }); ov.draw(0, { objects: [o], progress: () => 1, geo: { xz: (lng, lat) => [100 + lng * 200, 100 + lat * 200] } }); const dashes = log.filter(e => e[0] === 'dash').map(e => JSON.stringify(e[1])); const glyphs = count(log, 'arc') + count(log, 'rect') * 10 + count(log, 'closePath') * 100; sig[o.tier] = dashes.join('') + '/' + glyphs; }
  assert.equal(new Set(Object.values(sig)).size, 4, JSON.stringify(sig));
});

test('cinema view: the gap tray stays (moved to the top of the picture, clear of the legend), and the marks of the units are drawn exactly as outside it', () => {
  const a = mk({ men: 6 }), b = mk({ men: 6 }); b.ov.cinema = true; b.ov.insetTop = 100;
  a.ov.draw(0, { objects: false, gaps: { units: 3, works: 1 } }); b.ov.draw(0, { objects: false, gaps: { units: 3, works: 1 } });
  assert.deepEqual(b.ov.gapTray, { units: 3, works: 1 }); assert.deepEqual(a.ov.gapTray, { units: 3, works: 1 });
  const rect = L => L.filter(e => e[0] === 'fillRect').map(e => e[1]).find(r => r[2] > 300), ra = rect(a.log), rb = rect(b.log);
  assert.ok(rb[1] === 114, `tray at the inset: ${rb[1]}`); assert.ok(ra[1] === 610, `tray at the bottom outside cinema: ${ra[1]}`);
  assert.equal(b.ov.individualsDrawn, a.ov.individualsDrawn); assert.equal(b.log.filter(e => e[0] === 'closePath').length, a.log.filter(e => e[0] === 'closePath').length, 'the same marks');
});
test('labels: a crowd of units gets no two overlapping words, but every unit keeps its mark', () => {
  const { ov, log } = mk({ n: 12, men: 0, cw: 100, withPlace: false }); ov.draw(0, { objects: false });
  assert.equal(ov.labelsPlaced + ov.labelsSkipped >= 1, true); assert.ok(ov.labelsPlaced <= 1 + ov.labelsSkipped + ov.labelsPlaced); const B = ov.placer.boxes;
  for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) assert.ok(!(B[i][0] < B[j][0] + B[j][2] && B[i][0] + B[i][2] > B[j][0] && B[i][1] < B[j][1] + B[j][3] && B[i][1] + B[i][3] > B[j][1]));
  assert.ok(log.filter(e => e[0] === 'closePath').length >= 12, 'all 12 units are marked even where their words were left out');
});

test('narrow window (a tablet): the gap tray stands on top of the evidence legend when it would overlap it, never over its text; with no legend rectangle, or room beside it, the place is unchanged', () => {
  const run = avoid => { const m = mk({ men: 6 }); m.ov.avoid = avoid; m.ov.draw(0, { objects: false, gaps: { units: 3, works: 1 } }); const r = m.log.filter(e => e[0] === 'fillRect').map(e => e[1]).find(r => r[2] > 300); return { x: r[0], y: r[1], w: r[2], h: r[3] }; };
  const base = run(null), cl = run({ right: 300, top: 560 });
  assert.equal(base.y, 610, 'the old place without a legend rectangle'); assert.ok(cl.y + cl.h <= 560 - 8 + 0.5, `the tray ends above the legend: ${cl.y + cl.h}`); assert.equal(cl.x, base.x); assert.equal(cl.w, base.w);
  assert.equal(run({ right: base.x - 20, top: 560 }).y, 610, 'room beside the legend: unchanged');
});

test('cinema view with the film chapter list at the top: the gap tray stands below the list (it is at the top right and the list is centred, so on a desktop they met); without a list it stays at the inset', () => {
  const run = below => { const m = mk({ men: 6 }); m.ov.cinema = true; m.ov.insetTop = 100; m.ov.cineBelow = below; m.ov.draw(0, { objects: false, gaps: { units: 3, works: 1 } }); return m.log.filter(e => e[0] === 'fillRect').map(e => e[1]).find(r => r[2] > 300)[1]; };
  assert.equal(run(0), 114); assert.equal(run(undefined), 114); assert.equal(run(160), 160); assert.equal(run(90), 114, 'never above the inset');
});

// ---- round 6 (cinema): the film's own words claim their place first; the gap tray is one quiet line in the film view ----
const texts = log => log.filter(e => e[0] === 'fillText').map(e => String(e[1][0]));
test('film view: a label never prints over the caption, the legend or the notice (their boxes are claimed first), and the mark itself is still drawn', () => {
  const open = mk({ n: 1 }); open.ov.cinema = true; open.ov.draw(0, { objects: false }); assert.ok(texts(open.log).some(t => t.includes('u0')), 'the label is placed when nothing is in the way');
  const shut = mk({ n: 1 }); shut.ov.cinema = true; shut.ov.claims = [[0, 0, 800, 800]]; shut.ov.draw(0, { objects: false });
  assert.ok(!texts(shut.log).some(t => t.includes('u0')), 'the label is skipped where the caption stands'); assert.ok(shut.ov.labelsSkipped >= 1);
  assert.ok(count(shut.log, 'closePath') >= 6, 'the marks (one triangle per man) are all there'); assert.equal(shut.ov.individualsDrawn, 6);
  const off = mk({ n: 1 }); off.ov.cinema = false; off.ov.claims = [[0, 0, 800, 800]]; off.ov.draw(0, { objects: false }); assert.ok(texts(off.log).some(t => t.includes('u0')), 'outside the film view the claims are not used');
});
test('film view: the gap tray says the same first sentence in one short box, keeps the gap glyph, outline pattern and counts, and the other view keeps its two paragraphs', () => {
  const run = (cinema, g) => { const a = mk({ present: 0, withPlace: false }); a.ov.cinema = cinema; a.ov.dockExtra = 0; a.ov.draw(0, { objects: false, gaps: g }); return a; };
  const film = run(true, { units: 108, works: 1 }), norm = run(false, { units: 108, works: 1 }), G = TIER_STYLE['open gap'];
  assert.match(texts(film.log).join(' ').replace(/\s+/g, ' '), /Open gap: 108 units and 1 work on the record have no place, so they are not drawn\. Listed in Views, Units\./);
  assert.ok(film.log.some(e => e[0] === 'dash' && JSON.stringify(e[1]) === JSON.stringify(G.dash)) && film.log.some(e => e[0] === 'rect'), 'gap pattern and square glyph');
  assert.deepEqual({ units: film.ov.gapTray.units, works: film.ov.gapTray.works }, { units: 108, works: 1 }); assert.equal(film.ov.gapTrayCompact, true);
  assert.ok(texts(film.log).length < texts(norm.log).length || texts(film.log).length === texts(norm.log).length, 'never more lines than the full tray');
  assert.match(texts(norm.log).join(' '), /Views, Units lists each one as “position not documented”/); assert.ok(!norm.ov.gapTrayCompact);
  const one = run(true, { units: 1, works: 0 }); assert.match(texts(one.log).join(' ').replace(/\s+/g, ' '), /Open gap: 1 unit on the record has no place, so it is not drawn\./);
});
test('film view: the gap banner is opaque enough that a map line behind it cannot strike through its words (software-GL review 2026-12-24: effective fill alpha was .64)', () => {
  const a = mk({ present: 0, withPlace: false }); a.ov.cinema = true; a.ov.dockExtra = 0; a.ov.draw(0, { objects: false, gaps: { units: 93, works: 1 } });
  let ga = 1, fill = null, eff = null; for (const e of a.log) { if (e[0] === 'set:globalAlpha') ga = e[1]; else if (e[0] === 'set:fillStyle') fill = e[1]; else if (e[0] === 'fillRect' && eff == null) { const m = /rgba\(\s*\d+,\s*\d+,\s*\d+,\s*([\d.]+)\)/.exec(String(fill)); eff = ga * (m ? +m[1] : 1); } }
  assert.ok(eff != null, 'the banner fill was drawn'); assert.ok(eff >= 0.85, 'effective fill alpha of the film banner ' + eff.toFixed(2) + ' >= 0.85');
  assert.ok(texts(a.log).join(' ').includes('Open gap: 93 units and 1 work'), 'and the words, the glyph and the outline are unchanged'); assert.equal(a.ov.gapTrayCompact, true);
});
test('the gap tray is painted last: repaintGapTray() covers whatever was drawn on the canvas after draw() (the structure marks), makes no second claim, and does nothing without a tray', () => {
  for (const cinema of [false, true]) {
    const a = mk({ present: 0, withPlace: false }); a.ov.cinema = cinema; a.ov.dockExtra = 0; a.ov.draw(0, { objects: false, gaps: { units: 93, works: 1 } });
    const boxes = a.ov.placer.boxes.length, before = a.log.length; a.log.push(['stroke-after-draw', []]);                          // (stands for a structure outline painted by drawStructureMarks)
    assert.equal(a.ov.repaintGapTray(), true); assert.equal(a.ov.placer.boxes.length, boxes, 'the box is claimed once');
    const after = a.log.slice(before + 1), words = texts(after).join(' ');
    assert.match(words, /Open gap: 93 units and 1 work/, 'the tray words come after the structure mark, so they are on top'); assert.ok(after.some(e => e[0] === 'fillRect'), 'with its own fill, painted again');
    assert.deepEqual(after.filter(e => e[0] === 'save').length, after.filter(e => e[0] === 'restore').length, 'canvas state is saved and restored');
  }
  const none = mk({ present: 0, withPlace: false }); none.ov.draw(0, { objects: false, gaps: { units: 0, works: 0 } }); assert.equal(none.ov.repaintGapTray(), false, 'no open gap, no tray, nothing repainted');
  const off = mk({ present: 0, withPlace: false }); off.ov.show = false; off.ov.draw(0, { objects: false, gaps: { units: 3, works: 0 } }); assert.equal(off.ov.repaintGapTray(), false, 'overlay off: nothing');
});
test('theatre.mjs paints the gap tray after the structure marks (source order)', async () => {
  const fs = await import('node:fs'), src = fs.readFileSync(new URL('../src/theatre.mjs', import.meta.url), 'utf8'), a = src.indexOf('drawStructureMarks(this, this.overlay)'), b = src.indexOf('this.overlay.repaintGapTray()');
  assert.ok(a > 0 && b > a, 'repaintGapTray() is called after drawStructureMarks()');
});
test('film view (DEC-CIN7-1): the per-man mark is on every man exactly as in the normal view (one triangle per man, the tier colour, the tier outline pattern, none thinned) and only its weight is lighter; the normal view and the M key give the full mark', () => {
  const P = TIER_STYLE['plausible-procedural'], run = (cinema, filmMark) => { const a = mk({ n: 3, men: 120 }); a.ov.cinema = cinema; a.ov.filmMarkStyle = FILM_MARK; if (filmMark !== undefined) a.ov.filmMark = filmMark; a.ov.draw(0, { objects: false }); return a; };
  const norm = run(false), film = run(true), full = run(true, false);
  for (const [k, a] of [['normal', norm], ['film', film], ['film, M', full]]) {
    assert.equal(a.ov.individualsDrawn, 360, k + ': every man is marked'); assert.ok(a.log.some(e => e[0] === 'set:strokeStyle' && e[1] === P.color), k + ': the colour of the tier'); assert.ok(a.log.some(e => e[0] === 'dash' && JSON.stringify(e[1]) === JSON.stringify(P.dash)), k + ': the outline pattern of the tier');
  }
  const widths = a => a.log.filter(e => e[0] === 'set:lineWidth').map(e => e[1]), alphas = a => a.log.filter(e => e[0] === 'set:globalAlpha').map(e => e[1]);
  assert.ok(alphas(film).includes(FILM_MARK.alpha) && FILM_MARK.alpha < 1, 'the film mark is drawn at a reduced opacity'); assert.ok(!alphas(norm).includes(FILM_MARK.alpha) && !alphas(full).includes(FILM_MARK.alpha), 'the normal and the full-strength marks are not');
  assert.ok(widths(film).includes(FILM_MARK.lineW) && widths(film).includes(FILM_MARK.haloW) && FILM_MARK.haloW < 2.4 && FILM_MARK.fill < 0x66 && FILM_MARK.alpha < 1, 'a narrower underlay, a fainter fill and a lighter whole: the weight of the mark is less than the normal view\'s');
  assert.deepEqual(full.log, norm.log, 'M puts back exactly the normal mark');
  assert.ok(FILM_MARK.alpha >= 0.8 && FILM_MARK.r >= 2.6 && FILM_MARK.lineW >= 0.8 && FILM_MARK.haloW >= 1.8 && FILM_MARK.haloA >= 0.5, 'the floor of the measured contrast (round7/mark): the night frames keep 3:1 for the faintest tenth of the marks only down to this weight');
});

// Round 9 (DEC-CIN9-4): where the canopy is thinned so that the men under it show, the men carry the full mark; every man is still marked once
test('round 9: in the film view, the men inside the reveal disc carry the full-strength mark and the rest the light one; the count of marks is the number of men either way', () => {
  const run = disc => { const a = mk({ n: 3, men: 120 }); a.ov.cinema = true; a.ov.filmMarkStyle = FILM_MARK; a.ov.revealDisc = disc; a.ov.draw(0, { objects: false }); return a; };
  const none = run(null), all = run({ x: 400, z: 400, r: 1e6, w: 1 }), off = run({ x: 1e6, z: 1e6, r: 10, w: 1 }), weak = run({ x: 400, z: 400, r: 1e6, w: 0.1 });
  const alphas = a => a.log.filter(e => e[0] === 'set:globalAlpha').map(e => e[1]);
  for (const [k, a] of [['no disc', none], ['all inside', all], ['all outside', off], ['a weak disc', weak]]) assert.equal(a.ov.individualsDrawn, 360, k + ': every man is marked');
  assert.equal(none.ov.individualsFull, 0); assert.equal(off.ov.individualsFull, 0); assert.equal(weak.ov.individualsFull, 0, 'a disc at no strength gives no full marks'); assert.equal(all.ov.individualsFull, 360);
  assert.ok(alphas(none).includes(FILM_MARK.alpha)); assert.ok(!alphas(all).includes(FILM_MARK.alpha), 'every man inside: no light mark is drawn'); assert.deepEqual(off.log, none.log, 'a disc elsewhere changes nothing');
  const half = (() => { const a = mk({ n: 1, men: 120 }); a.ov.cinema = true; a.ov.filmMarkStyle = FILM_MARK; a.ov.revealDisc = { x: 100, z: 100, r: 62, w: 1 }; a.ov.draw(0, { objects: false }); return a; })();
  assert.equal(half.ov.individualsDrawn, 120); assert.ok(half.ov.individualsFull > 0 && half.ov.individualsFull < 120, 'some inside, some not: ' + half.ov.individualsFull); assert.ok(alphas(half).includes(FILM_MARK.alpha), 'and the light mark for the others');
  const normal = (() => { const a = mk({ n: 1, men: 120 }); a.ov.cinema = false; a.ov.revealDisc = { x: 100, z: 100, r: 62, w: 1 }; a.ov.draw(0, { objects: false }); return a; })(); assert.equal(normal.ov.individualsFull, 0, 'the normal view draws the full mark everywhere already: nothing is counted as the disc’s');
});

// Round 12 (DEC-CIN12-2): the armies' colours at film distance. The mark of the film view is the same mark (one per man, the tier's colour, glyph and outline pattern, none thinned) but lighter and smaller with the distance of the unit; the near style holds to
// FILM_MARK_FADE.near, the far style from FILM_MARK_FADE.far; the plate of a unit is lighter in the film view; the normal view and the M key are untouched.
test('round 12: the film mark fades with distance (near style to 25 m, far style from 80 m, monotone between), one per man either way; the plate of the film view is lighter; the analysis view is unchanged', () => {
  assert.deepEqual(filmMarkAt(FILM_MARK_FADE.near - 1), { ...FILM_MARK, fill: FILM_MARK.fill }); const far = filmMarkAt(FILM_MARK_FADE.far); for (const k of Object.keys(FILM_MARK_FAR)) assert.ok(Math.abs(far[k] - FILM_MARK_FAR[k]) < 1e-9 || (k === 'fill' && far.fill === FILM_MARK_FAR.fill), k);
  let prev = filmMarkAt(0); for (let d = 5; d <= 200; d += 5) { const m = filmMarkAt(d); assert.ok(m.alpha <= prev.alpha + 1e-9 && m.r <= prev.r + 1e-9 && m.lineW <= prev.lineW + 1e-9, `monotone at ${d} m`); prev = m; }
  assert.equal(FILM_MARK.lift, 2.1, 'the near mark is at the head, as before'); assert.ok(FILM_MARK_FAR.lift > FILM_MARK.lift + 1, 'the far mark floats over the head: the body reads in the army\'s colour'); assert.ok(FILM_MARK_FAR.r >= 1.4 && FILM_MARK_FAR.alpha >= 0.5, 'a mark stays on every man at distance: lighter, never gone');
  const run = cinema => { const a = mk({ n: 3, men: 120, cw: 60 }); a.ov.cinema = cinema; a.ov.draw(0, { objects: false }); return a; };
  const film = run(true), norm = run(false), alphas = a => a.log.filter(e => e[0] === 'set:globalAlpha').map(e => e[1]);
  assert.equal(film.ov.individualsDrawn, 360); assert.equal(norm.ov.individualsDrawn, 360); assert.ok(FILM_PLATE.fill < 1 && FILM_PLATE.haloW < 3.6 && FILM_PLATE.lineW <= 1.4, 'the plate is lighter in the film view');
  assert.ok(!alphas(norm).includes(FILM_MARK.alpha) && !alphas(norm).includes(FILM_MARK_FAR.alpha), 'the normal view draws the full mark, never a film weight'); assert.ok(alphas(film).some(a => a < 1 && a >= FILM_MARK_FAR.alpha), 'the film view draws a lighter one');
});

// Round 14 (DEC-CIN14-5): in the film view the per-man mark is cut at FILM_INDIVIDUAL_MARK_DIST (it faded out toward it); the analysis view keeps the 160 m of INDIVIDUAL_MARK_DIST
test('round 14: the film view marks every man inside 100 m and none beyond (the unit plate carries the tier there); the analysis view still marks to 160 m; the fade is monotone to zero at the cut', () => {
  assert.equal(FILM_INDIVIDUAL_MARK_DIST, 100); assert.ok(FILM_INDIVIDUAL_MARK_DIST < INDIVIDUAL_MARK_DIST && FILM_INDIVIDUAL_MARK_DIST > FILM_MARK_FADE.far);
  const at = (cw, cinema) => { const a = mk({ n: 3, men: 120, cw }); a.ov.cinema = cinema; a.ov.draw(0, { objects: false }); return a; };
  assert.equal(at(90, true).ov.individualsDrawn, 360, 'inside 100 m: all 360 men, none thinned'); assert.equal(at(130, true).ov.individualsDrawn, 0, 'film view: no per-man mark from 100 m');
  assert.equal(at(130, false).ov.individualsDrawn, 360, 'analysis view: the mark of every man to 160 m'); assert.equal(at(170, false).ov.individualsDrawn, 0);
  assert.ok(at(130, true).log.some(e => e[0] === 'dash'), 'the unit plate (outline pattern of its tier) is still drawn');
  assert.ok(filmMarkAt(FILM_MARK_FADE.far + 1).alpha < FILM_MARK_FAR.alpha && filmMarkAt(FILM_INDIVIDUAL_MARK_DIST).alpha < 1e-9, 'the far mark fades out as the cut-off nears');
});

// Round 14 (DEC-CIN14-6): the fill of the plate goes over to the army's colour with the distance in the film view; the outline keeps the tier's colour and pattern
test('round 14: the film plate\'s fill is the army\'s colour from 600 m (the tier colour to 300 m, a blend between); no side keeps the tier colour; the outline is the tier\'s', () => {
  const T = '#8a6fa8', near = filmPlateFill(FILM_PLATE_ARMY.from - 10, T, 0.2, 'union'), far = filmPlateFill(FILM_PLATE_ARMY.to + 50, T, 0.1, 'union'), mid = filmPlateFill((FILM_PLATE_ARMY.from + FILM_PLATE_ARMY.to) / 2, T, 0.2, 'confederate');
  assert.deepEqual(near, { color: T, alpha: 0.2 }); assert.equal(far.color, FILM_PLATE_ARMY.union); assert.ok(Math.abs(far.alpha - FILM_PLATE_ARMY.alpha) < 1e-9);
  assert.notEqual(mid.color, T); assert.notEqual(mid.color, FILM_PLATE_ARMY.confederate); assert.deepEqual(filmPlateFill(900, T, 0.1, undefined), { color: T, alpha: 0.1 }, 'a unit with no side keeps the tier colour');
  const draw = (cw, side) => { const a = mk({ n: 1, men: 20, cw, side }); a.ov.cinema = true; a.ov.draw(0, { objects: false }); return a; }, fills = a => a.log.filter(e => e[0] === 'set:fillStyle').map(e => String(e[1]));
  const f = fills(draw(700, 'union')); assert.ok(f.some(x => x.startsWith(FILM_PLATE_ARMY.union)), 'the plate is filled in the Union colour at 700 m: ' + f.slice(0, 6));
  const P = TIER_STYLE.documented; const d = draw(700, 'union'); assert.ok(d.log.some(e => e[0] === 'set:strokeStyle' && e[1] === P.color), 'and its outline is the tier colour'); assert.ok(d.log.some(e => e[0] === 'dash' && JSON.stringify(e[1]) === JSON.stringify(P.dash)), 'in the tier\'s pattern');
});

// Round 13 (DEC-CIN13-2): the plate of a unit in the film view falls lighter with the unit's distance and never to nothing (the tier stays marked on the plate: outline in the tier's pattern, glyph, label)
test('film plate: full film style up to FILM_PLATE_FADE.near, the far style from FILM_PLATE_FADE.far, in between a monotone blend, never zero', () => {
  const a = filmPlateAt(FILM_PLATE_FADE.near - 50), b = filmPlateAt(FILM_PLATE_FADE.far + 500);
  for (const k of ['fill', 'haloW', 'lineW']) { assert.equal(a[k], FILM_PLATE[k]); assert.equal(b[k], FILM_PLATE_FAR[k]); assert.ok(FILM_PLATE_FAR[k] > 0, k + ' stays above zero: the tier is still marked'); assert.ok(FILM_PLATE_FAR[k] <= FILM_PLATE[k], k); }
  let prev = Infinity; for (let d = 0; d <= 1200; d += 50) { const f = filmPlateAt(d).fill; assert.ok(f <= prev + 1e-12, 'monotone at ' + d); prev = f; }
});

// Round 15 (DEC-CIN15-1): the army fill of a far plate is light (alpha at most 0.16) and gives way with the share of the picture the plate takes
test('round 15: the army fill of a plate at 700 m is at most 0.16 and is scaled by the plate-share factor', () => {
  const T = '#8a6fa8', full = filmPlateFill(700, T, 0.02, 'union'), big = filmPlateFill(700, T, 0.02, 'union', 0.12);
  assert.ok(FILM_PLATE_ARMY.alpha <= 0.16 && full.alpha <= 0.16, 'army alpha ' + FILM_PLATE_ARMY.alpha); assert.ok(Math.abs(big.alpha - (0.02 + (FILM_PLATE_ARMY.alpha * 0.12 - 0.02))) < 1e-9 && big.alpha < full.alpha, 'a plate that takes much of the picture is lighter: ' + big.alpha);
  assert.deepEqual(filmPlateFill(250, T, 0.2, 'union', 0.12), { color: T, alpha: 0.2 }, 'inside 300 m nothing changes');
});
