// R22 phase C (DEC-R22-EPILOGUE-DRESS-1): the epilogue crowd is dressed from the kit manifest of each person, through the battle figures' outfit resolution (variants.mjs, visuals.mjs).
// The baked file is what the tool writes now; person k of a kit unit has the row of manifest `${unit}:${k}`; the crowd of every drawable figure has a row for every person and no person is dropped;
// the platform figures are the generic civilian stand-in (clothing not established); every item of the kit is tiered, marked and shown in the panel.
//   node --test docs/battle-theatre/app/tests/epilogue-dress.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { buildDress } from '../tools/build-epilogue-dress.mjs'; import { epilogueMost } from '../tools/export-figures.mjs';
import { EpilogueDress, dressRowOf, personId, DRESS_SEED, DRESS_DATE, DRESS_RANK, DRESS_ROW_BYTES, DRAPE, HAND } from '../src/figures3d/epilogue-dress.mjs';
import { manifestFor } from '../src/history/manifest.mjs'; import { variantFromManifest } from '../src/figures3d/variants.mjs'; import { ITEM_VISUALS, EPILOGUE_ITEM_VISUALS } from '../src/figures3d/visuals.mjs';
import * as E from '../src/epilogue-scene.mjs'; import { panelHTML } from '../src/ext/epilogue/panel.mjs';
const APP = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), FILE = path.join(APP, 'data', 'epilogue-dress.json'), data = JSON.parse(fs.readFileSync(FILE, 'utf8')), D = new EpilogueDress(data);
const M = epilogueMost(), S = M.S, FRAME = { x: 0, z: 0, yaw: 0.4 };

test('the baked file is exactly what the tool writes now (kit, visuals and generators unchanged), twice the same', () => {
  const a = JSON.stringify(buildDress()) + '\n', b = JSON.stringify(buildDress()) + '\n'; assert.equal(a, b); assert.equal(fs.readFileSync(FILE, 'utf8'), a, 'run node docs/battle-theatre/app/tools/build-epilogue-dress.mjs');
  assert.equal(data.seed, DRESS_SEED); assert.equal(data.date, DRESS_DATE); assert.match(data.marker, /RECONSTRUCTED, not documented/); assert.equal(data.tier, 'plausible-procedural'); assert.equal(data.kit_items, 27); assert.equal(data.visual_items, 27);
});
test('every kit unit has its persons baked: the most of the largest crowd, the marshals none (no count in any held source); the rows are whole and distinct', () => {
  for (const ku of Object.keys(M.ek.units)) assert.equal(D.figures(ku), M.most[ku] || 0, ku);
  assert.equal(D.figures('EPI.MARSHAL'), 0); assert.ok(D.nRows > 100 && D.nRows < 5000); assert.equal(D.rows.length, D.nRows * DRESS_ROW_BYTES);
  const seen = new Set(); for (let r = 0; r < D.nRows; r++) seen.add(Array.from(D.rows.subarray(r * DRESS_ROW_BYTES, (r + 1) * DRESS_ROW_BYTES)).join(',')); assert.equal(seen.size, D.nRows, 'a row repeats');
});
test('person k of a unit is the row of its own manifest (sampled over every unit: the first, the last and every 397th), through variantFromManifest', () => {
  for (const ku of Object.keys(M.ek.units)) { const n = D.figures(ku); for (let k = 0; k < n; k += (k === 0 ? 1 : 397)) for (const kk of new Set([k, n - 1])) {
    const m = manifestFor(M.kit, { soldierId: personId(ku, kk), unitId: ku, seed: DRESS_SEED, date: DRESS_DATE, rank: DRESS_RANK, role: 'rifleman' }), { row } = dressRowOf(m, variantFromManifest(m)), r = D.rowOf(ku, kk);
    assert.deepEqual(Array.from(D.rows.subarray(r * DRESS_ROW_BYTES, (r + 1) * DRESS_ROW_BYTES)), row, `${ku} ${kk}`); } }
  assert.throws(() => D.rowOf('EPI.CIV.MAN', D.figures('EPI.CIV.MAN')), RangeError); assert.throws(() => D.rowOf('EPI.MARSHAL', 0), RangeError);
});
for (const N of [15000, 20000, 40000]) test(`layoutCrowd(${N}) with the dress: every one of the ${N} persons has its own row, the first indices of each unit in order, none dropped or wrapped`, () => {
  const a = E.layoutCrowd(S, N, FRAME, E.DAY + 720, { dress: D }), b = E.layoutCrowd(S, N, FRAME, E.DAY + 720, { dress: D }); assert.equal(a.n, N); assert.deepEqual(Array.from(a.data), Array.from(b.data));
  const kitOf = Object.fromEntries(S.dress_classes.map(d => [d.id, d.kit_unit])), rowsOf = Object.fromEntries(a.rows.map(r => [r.id, r])), per = {}, seen = {};
  for (let i = 0; i < a.n; i++) { const code = a.data[i * 8 + 3], ku = kitOf[rowsOf[a.groups[a.groupOf[i]]].dress_class], k = per[ku] = (per[ku] ?? -1) + 1; assert.ok(code < 2 ** 24); assert.equal(E.rowOfCode(code), D.rowOf(ku, k)); assert.equal(code & 15, E.kindCode(rowsOf[a.groups[a.groupOf[i]]].kind)); (seen[ku] ??= new Set()).add(k); }
  for (const [ku, c] of Object.entries(a.dressCount)) { assert.equal(c, per[ku] + 1); assert.equal(seen[ku].size, c); assert.ok(c <= D.figures(ku)); }
  const base = E.layoutCrowd(S, N, FRAME, E.DAY + 720); for (let i = 0; i < a.n * 8; i++) if (i % 8 !== 3) assert.equal(a.data[i], base.data[i], 'the dress moves nobody');
});
test('pack and unpack of the figure code: kind, row, sitting and deck never collide; the rows of the table fit', () => {
  for (const kind of E.KINDS) for (const row of [0, 1, 31, 32, 680, 4095]) for (const fl of [0, E.SIT, E.ON_DECK, E.SIT | E.ON_DECK]) { const c = E.packCode(kind, row, fl); assert.equal(c & 15, E.kindCode(kind)); assert.equal(E.rowOfCode(c), row); assert.equal(c & (E.SIT | E.ON_DECK), fl); assert.ok(c < 2 ** 24); }
});
test('the platform figures: the generic civilian stand-in, clothing not established; no stovepipe, no commonly cited costume; one manifest each, the five persons of EPI.CIV.GENERIC', () => {
  const gk = S.dress_classes.find(d => d.id === 'dc-generic-civilian').kit_unit; assert.equal(gk, 'EPI.CIV.GENERIC'); assert.equal(D.figures(gk), S.actors.length + (M.byN[40000]?.[gk] ? 0 : 0));
  for (const a of S.actors) { assert.equal(a.dress_class, 'dc-generic-civilian'); assert.equal(a.appearance, null); }
  assert.match(S.actors.find(a => a.id === 'A-LINCOLN').note, /NOT ESTABLISHED/); assert.equal(S.lincoln.clothing, 'not established');
  for (let k = 0; k < D.figures(gk); k++) { const m = manifestFor(M.kit, { soldierId: personId(gk, k), unitId: gk, seed: DRESS_SEED, date: DRESS_DATE, rank: DRESS_RANK, role: 'rifleman' }); assert.deepEqual(m.fields.headgear.items, ['civ_hat_felt_black']); assert.deepEqual(m.fields.coat.items, ['civ_frock_coat_dark']); assert.equal(ITEM_VISUALS.civ_hat_felt_black.shape, 0, 'a round felt hat, not a tall silk hat'); }
  assert.equal(M.ek.units[gk].army, 'civilian'); assert.ok(!Object.keys(M.ek.items).some(i => /stovepipe|top_hat|silk_hat/.test(i)));
});
test('the classes are dressed as their kit items say: widows in black with a veil bonnet, women in bonnets and dresses with shawls or cloaks, boys in caps and jackets, wounded with a sling or a crutch', () => {
  const rows = (ku, f) => { const o = []; for (let k = 0; k < D.figures(ku); k++) { const r = D.rowOf(ku, k); o.push(f(D.rows.subarray(r * DRESS_ROW_BYTES, (r + 1) * DRESS_ROW_BYTES))); } return o; };
  assert.ok(rows('EPI.CIV.WIDOW', r => r[2 * 4 + 3] === 2 && r[0] < 40 && (r[0 * 4 + 3] & 4) !== 0).every(Boolean), 'widows: a black dress with a long skirt and a bonnet with a veil');
  assert.ok(rows('EPI.CIV.WOMAN', r => r[2 * 4 + 3] === 1 && (r[0 * 4 + 3] & 4) !== 0 && (r[3 * 4 + 3] & (DRAPE.shawl | DRAPE.cloak)) !== 0).every(Boolean), 'women: bonnet, long skirt, a shawl or a cloak');
  assert.ok(rows('EPI.CIV.BOY', r => r[2 * 4 + 3] === 3 && (r[0 * 4 + 3] & 3) === 0).every(Boolean), 'boys: a cap and a short jacket');
  const w = rows('EPI.WOUNDED', r => r[3 * 4 + 3]); assert.ok(w.some(b => b & DRAPE.sling) && w.some(b => b & DRAPE.crutch)); assert.ok(rows('EPI.SOLDIER', r => r[4 * 4 + 3] & HAND.belt).every(Boolean));
  const men = rows('EPI.CIV.MAN', r => r[2 * 4 + 3]); assert.ok(men.every(x => x === 0)); const colours = new Set(rows('EPI.CIV.WOMAN', r => r.slice(0, 3).join())); assert.ok(colours.size >= 4, 'women are not in one colour');
});
test('every item of the epilogue kit is tiered and marked in the baked file and shown in the panel with its tier; an item that is a stand-in says so; the marker is on everything not documented', () => {
  const html = panelHTML({ S, st: E.effectiveChoices(S, {}), tm: t => `<span class="tier">${t}</span>`, N: 15000, rows: E.composition(S, 15000), layout: null, pw: { drawable: false, reason: 'x', windows: [] }, now: null, api: 'webgl2', problems: [], placed: true, dist: null, addr: E.addressFor(S, E.effectiveChoices(S, {}).eff), dress: data });
  const named = new Set(); for (const [ku, u] of Object.entries(data.units)) for (const it of u.items) { named.add(it.id); assert.ok(it.item_tier, it.id); assert.ok(it.marker || it.item_tier === 'documented', it.id + ' unmarked'); assert.ok(html.includes(`data-epi-dress-item="${it.id}"`), it.id + ' not in the panel'); if (ITEM_VISUALS[it.id].stand_in) assert.ok(it.stand_in, it.id); }
  for (const id of Object.keys(M.ek.items)) if (!['civ_gloves_white_marshal', 'civ_hat_black_marshal', 'civ_frock_coat_black_marshal', 'civ_suit_black_plain_marshal', 'civ_trousers_black_marshal', 'civ_scarf_white_satin_marshal', 'civ_rosette_national_marshal'].includes(id)) assert.ok(named.has(id), id + ' is worn by no drawn person');
  assert.match(html, /EPI\.MARSHAL[^<]*no count in any held source: not drawn/); assert.match(html, /RECONSTRUCTED, not documented/); assert.match(html, /data-epi-dress-note/);
  for (const [id, v] of Object.entries(EPILOGUE_ITEM_VISUALS)) assert.ok(M.ek.items[id] && v.colour_tier === 'plausible-procedural', id);
});
test('no non-determinism in the dress sources', () => { const src = ['figures3d/epilogue-dress.mjs', 'epilogue-scene.mjs'].map(f => fs.readFileSync(path.join(APP, 'src', f), 'utf8')).join('\n'); assert.ok(!/Math\.random|Date\.now|performance\.now/.test(src.replace(/\/\/.*$/gm, ''))); });
