// The holding strip (DEC-Q23-UNPLACED, register EG-UI-0001): the units with no documented position are marks in a labelled band at the margin of the map, never at a coordinate. These tests hold the
// negative as well as the positive: a mark of the strip has no world coordinate, is not on the stage, is not in the soldier instancing, is not in the placement the layer offers, and does not change a total.
//   node --test docs/battle-theatre/app/tests/holding-strip.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import './node-world.mjs';
import { BT } from './node-world.mjs';
import { holdingUnits, holdingHtml, isUnplaced, HOLDING_LABEL, HOLDING_NOT_FIELD, HOLD_H } from '../src/ui/holding-strip.mjs';
import { gapUnitsHtml } from '../src/ui/panels.mjs';
import { Overlay } from '../src/overlay.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const units = [
  { id: 'u1', short: '1/1', name: 'First regiment', side: 'union', tier: 'open gap', drawn: false, register: 'EG-0005' },
  { id: 'u2', short: '2/1', name: 'Second "regiment" <b>', side: 'confederate', tier: 'open gap', drawn: false, register: null },
  { id: 'u3', short: '3/1', name: 'Third regiment', side: 'union', tier: 'inferred', drawn: true, register: 'EG-0001' },
  { id: 'u4', short: '4/1', name: 'Fourth regiment', side: 'union', tier: 'open gap', drawn: true, register: 'EG-0007' },
];

test('which units: the open-gap units the layer does not draw, in layer order, with the layer index to open the card and nothing else about where they are', () => {
  const h = holdingUnits({ units }); assert.deepEqual(h.map(u => u.id), ['u1', 'u2']); assert.deepEqual(h.map(u => u.index), [0, 1]);
  for (const u of h) assert.deepEqual(Object.keys(u).sort(), ['id', 'index', 'name', 'register', 'short', 'side'], 'no coordinate, no time, no strength in a mark');
  assert.ok(isUnplaced(units[0]) && !isUnplaced(units[2]) && !isUnplaced(units[3]) && !isUnplaced(null), 'a drawn open-gap unit and a placed unit are not in the strip');
  assert.deepEqual(holdingUnits({ units: [units[2]] }), []); assert.equal(holdingHtml([]), '');
});
test('the strip says what it is: its label, the count, the register entry link of each mark (never inside the button), the open-gap glyph, and that it is not the field', () => {
  const html = holdingHtml(holdingUnits({ units }));
  assert.match(html, new RegExp(`<b>${HOLDING_LABEL}</b> · 2 units`)); assert.ok(html.includes(HOLDING_NOT_FIELD)); assert.match(HOLDING_NOT_FIELD, /not the field/);
  assert.equal((html.match(/class="holding-mark"/g) || []).length, 2); assert.equal((html.match(/<svg viewBox/g) || []).length, 2, 'one open-gap glyph per mark');
  assert.match(html, /data-gap-unit="u1"/); assert.match(html, /EG-0005\.md/); assert.match(html, /no entry/); assert.match(html, /title="No register entry names this gap yet"/);
  assert.match(html, /aria-label="First regiment, Union: position not documented, not on the field\. Open its card\."/);
  for (const m of html.matchAll(/<button[^>]*>([\s\S]*?)<\/button>/g)) assert.doesNotMatch(m[1], /<a /, 'a link is not inside a button');
  assert.match(html, /Second &quot;regiment&quot; &lt;b&gt;/, 'the name of a unit is escaped');
  assert.equal(holdingHtml(holdingUnits({ units: [units[0]] })).includes('1 unit <span'), true, 'the singular');
});
test('the markup has no coordinate: no x, z, longitude, latitude, position or placement style on a mark', () => {
  const html = holdingHtml(holdingUnits({ units }));
  assert.doesNotMatch(html, /data-(x|z|lng|lat|pos|place)/); assert.doesNotMatch(html, /style="/); assert.doesNotMatch(html, /\b(left|top|transform|translate)\b/);
  assert.deepEqual([...new Set([...html.matchAll(/ (data-[a-z-]+)=/g)].map(m => m[1]))].sort(), ['data-gap-unit', 'data-unit-index']);
});
test('the module reads no position, no stage, no terrain and no geography (its code, comments removed)', () => {
  const src = fs.readFileSync(path.join(HERE, '../src/ui/holding-strip.mjs'), 'utf8').split('\n').map(l => l.replace(/\/\/.*$/, '')).join('\n');
  for (const w of ['stage', 'cx', 'cz', 'ch', 'footprint', 'individualPlace', 'slotOf', 'geo', 'xz', 'lnglat', 'lng', 'lat', 'T.h', 'present', 'cam', 'project', 'flyTo', 'flyToUnit', 'tMin', 'setTime']) assert.doesNotMatch(src, new RegExp(`(^|[^A-Za-z_])${w.replace('.', '\\.')}([^A-Za-z_]|$)`), `the strip's code does not use ${w}`);
  assert.doesNotMatch(src, /\bgetBoundingClientRect|requestAnimationFrame|setInterval|setTimeout|'frame'|'tick'|'time'/, 'nothing moves it, and nothing time-driven runs in it');
});

// ---- the real layer: the 45 units (round 17, DEC-RECON-ARRIVALS-1: 75 before the Eleventh Corps' Third Division, Devin's and Gamble's brigades and the Third Corps' Second Division took roads of their own; 30 units)
const { loadRawFromDisk, terrainMeta } = await import('../tools/history-report.mjs'), { createRealHistory } = await import('../src/history/real.mjs'), { worldFromUnits } = await import('../src/world-from-units.mjs');
const L = createRealHistory({ raw: loadRawFromDisk(), T: terrainMeta(), helpers: { civilDawn: m => m + 4 * 60 + 3 } });
const strip = holdingUnits(L), placed = L.units.map((u, i) => [u, i]).filter(([u]) => u.drawn);
test('real layer: no unit is in the strip (7 before DEC-RECON-Q20-2), every one an open-gap unit that is not drawn; none is a placed unit; the strip, the Units list and the tray agree', () => {
  assert.equal(strip.length, 0); assert.equal(new Set(strip.map(u => u.id)).size, 0);      // DEC-RECON-Q20-2: 0 (7 before): the seven headquarters escort companies of the cavalry lane are placed (a place read from the words of the report of the headquarters each guards, a road, a figure: EG-RECON-Q20-16, -17), so no unit of the roster is an open gap and the strip is empty; the negative controls above (the unit predicates on units that are not placed) and below (vacuous on the empty strip) keep the rule; DEC-RECON-ROSTER-3: DEC-RECON-ROSTER-3: 7 (13 before): the eight units that were open gaps before DEC-RECON-ROSTER-2's residuals (the four of DEC-GROUND-EXTEND-1, Jackson's battery, the 8th New York company, Companies D and E of the 12th New York, the Signal Corps, Hancock; the provost command is a formation) have a figure, a place and a road (EG-RECON-ROSTER-7, -8); the seven headquarters escort companies of the cavalry lane stay (no figure, no road); DEC-RECON-Q20-1: 13 (8 before): Jackson's battery is drawn and the Provost Marshal General's command is a formation of two companies (-2), seven headquarters escort companies of the Official Records table are in the roster and not drawn (+7, EG-RECON-Q20-14); DEC-RECON-ROSTER-2: 8 (4 before): the Army headquarters is a formation now and five units with no kit record and no figure join (EG-RECON-ROSTER-6: Jackson's battery, a company of the 8th New York, Companies D and E of the 12th New York, the Provost Marshal General's command, the Signal Corps); round 17 (DEC-RECON-ARRIVALS-2): 45 before; the four left have no strength figure (two headquarters, a person, an artillery group)
  for (const s of strip) { const u = L.units[s.index]; assert.equal(u.id, s.id); assert.equal(u.tier, 'open gap'); assert.ok(!u.drawn); }
  const list = gapUnitsHtml({ layer: L }); assert.equal((list.match(/class="gap-unit"/g) || []).length, 0); for (const s of strip) assert.ok(list.includes(`data-gap-unit="${s.id}"`), s.id + ' is also in the Units list');
  assert.equal(L.units.filter(isUnplaced).length, 0, 'the count the tray and the clock panel print');
});
test('real layer, negative: no unit of the strip has a place in the layer (no slot, no position claim used), at any hour', () => {
  for (const s of strip) {
    assert.ok(!L.slotOf(s.id), s.id + ' has a slot');
    for (const t of [26 * 1440, 43200 + 1440 * 0.5, 43200 + 1440 * 1.6, 43200 + 1440 * 2.6, 43200 + 1440 * 3.6, 43200 + 1440 * 4.6]) { const a = L.activity ? L.activity(s.id, t) : null; assert.ok(!a || a.present === false || a.drawn === false || a.state == null, s.id + ' acts at ' + t); }
  }
});
test('real layer, negative: the soldier instancing and the placement code leave the strip out (zero figures, no slot, no gun) and the totals are the placed units\' alone', () => {
  const geo = { xz: (lng, lat) => [lng * 1000, lat * 1000] }, W = worldFromUnits({}, geo, L), inStrip = new Set(strip.map(s => s.index));
  for (const i of inStrip) { const w = W.units[i]; assert.equal(w.count, 0, L.units[i].id + ' has figures'); assert.equal(w.figures, 0); assert.equal(w.guns, 0); assert.equal(w.x0, 0); assert.equal(w.z0, 0); assert.equal(w.kind, 'none'); }
  const own = placed.reduce((n, [u]) => n + (W.units[L.units.indexOf(u)].figures), 0), figures = W.units.slice(0, L.units.length).reduce((n, w) => n + w.figures, 0);
  assert.equal(figures, own, 'every figure of the world belongs to a drawn unit'); assert.equal(W.units.slice(0, L.units.length).filter(w => w.figures > 0).length, placed.filter(([u]) => u.strength.drawn > 0).length);
  const stripStrength = strip.reduce((n, s) => n + ((L.units[s.index].strength && L.units[s.index].strength.drawn) || 0), 0); assert.ok(stripStrength >= 0);
  assert.ok(W.count >= figures - W.units.filter(w => w.crew).reduce((n, w) => n + w.count, 0), 'the instance count is built from the placed units only');
});

// ---- the overlay: a unit that is not present is never picked, drawn or ringed, even with a stale coordinate in the table
function recorder() { const log = []; const state = {}; const c = new Proxy({}, { get(_, k) { if (k === 'measureText') return s => ({ width: String(s).length * 6 }); if (k === 'setLineDash') return a => log.push(['dash', Array.from(a)]); if (k in state) return state[k]; return (...a) => log.push([String(k), a]); }, set(_, k, v) { state[k] = v; log.push(['set:' + String(k), v]); return true; } }); return { c, log }; }
test('overlay, negative: a unit that is not present has no mark, no pick and no selection ring on the map even if the table holds a coordinate for it', () => {
  const { c, log } = recorder(), W = 800, H = 800, cw = 100, k = 2 / W * cw, vp = new Float32Array(16); vp[0] = k; vp[9] = k; vp[10] = 1; vp[15] = cw; vp[12] = -cw; vp[13] = -cw;
  const st = { n: 1, present: new Uint8Array(1), cx: new Float32Array(1).fill(400), cz: new Float32Array(1).fill(400), sig: new Float32Array(1).fill(50), footprint(i, o) { o.x = 400; o.z = 400; o.c = 1; o.s = 0; o.b = [-30, 30, -30, 30]; return o; } };
  const ov = new Overlay({ canvas: { getContext: () => c, width: W, height: H }, stage: st, layer: { units: [{ id: 'u', short: 'u', tier: 'open gap' }] }, cam: { vp }, T: { h: () => 0 }, scope: { add() {} } }); ov.resize(W, H, 1); ov.show = true; ov.selected = 0; ov.hover = 0;
  ov.draw(0, { objects: false, gaps: { units: 1, works: 0 } }); assert.equal(log.filter(e => e[0] === 'moveTo' || e[0] === 'arc').length, 0, 'no outline, no glyph on the map'); assert.equal(ov.pick(400, 400), -1, 'a click there picks nothing'); assert.equal(ov.pick(400, 399), -1);
  st.present[0] = 1; assert.equal(ov.pick(400, 400), 0, 'and the same table with the unit present does pick it (the test can fail)');
});
test('the overlay keeps drawing only the present units: the line that excludes the strip from the map is still in the draw loop and in the pick', () => {
  const src = fs.readFileSync(path.join(HERE, '../src/overlay.mjs'), 'utf8'); assert.equal((src.match(/if \(!st\.present\[i\]\) continue;/g) || []).length, 2, 'draw and pick');
  assert.match(src, /this\.dockExtra > 0 \? 'Each is a mark in the strip above the time controls/);
});
test('the dock grows by the strip, with one number in the page and in the style sheet', () => {
  const css = fs.readFileSync(path.join(HERE, '../styles.css'), 'utf8'); assert.match(css, new RegExp(`--hold-h: ${HOLD_H}px`)); assert.match(css, /\.theatre\[data-hold="on"\] \{ --dock-h: calc\(118px \+ var\(--hold-h\)\); \}/);
  const theatre = fs.readFileSync(path.join(HERE, '../src/theatre.mjs'), 'utf8'); assert.match(theatre, /mountHoldingStrip\(this\)/); assert.match(theatre, /this\.overlay\.dockExtra = this\.root && this\.root\.dataset\.hold === 'on' \? HOLD_H : 0/);
});
test('the card offers no Fly to and no Follow for a unit with no place (there is no place to go to)', () => {
  const src = fs.readFileSync(path.join(HERE, '../src/ui/card.mjs'), 'utf8'); assert.match(src, /id="cd-fly"\$\{isUnplaced\(u\)/); assert.match(src, /id="cd-follow" aria-pressed="false"\$\{isUnplaced\(u\)/);
});
