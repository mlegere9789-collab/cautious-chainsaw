// Round 12 (DEC-CIN12-2): the armies' colours in the film view. The palette table of the figure pass has a second version, the gap colour (violet #8a6fa8, the kit's open gap) replaced by the army's generic colour in the slots that hold it; the crowd
// swaps the table when the film view is on (and the key M is not), in both backends; nothing else of the table changes.
//   node --test docs/battle-theatre/app/tests/cinema12-colours.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { filmPalette } from '../src/crowd/data.mjs'; import { ROW_SLOT_ORDER } from '../src/figures3d/catalog.mjs'; import { MAT, COLOUR } from '../src/figures3d/palette.mjs'; import { Crowd } from '../src/crowd/crowd.mjs';
const ns = ROW_SLOT_ORDER.length, GAP = [0x8a, 0x6f, 0xa8], slot = m => ROW_SLOT_ORDER.indexOf(m);
function table(variants) { const pal = new Uint8Array(variants.length * ns * 4), info = new Uint16Array(variants.length * 4); variants.forEach((v, i) => { info[i * 4 + 3] = v.army; for (let s = 0; s < ns; s++) { const q = (i * ns + s) * 4, c = v.slots[ROW_SLOT_ORDER[s]] || [10 + s, 20 + s, 30 + s]; pal[q] = c[0]; pal[q + 1] = c[1]; pal[q + 2] = c[2]; pal[q + 3] = 255; } }); return { pal, info }; }
test('a slot that holds the gap colour is drawn in the army\'s generic colour; every other slot, and the alpha, is untouched; the analysis table is not modified', () => {
  const { pal, info } = table([{ army: 1, slots: { [MAT.COAT]: GAP, [MAT.SHIRT]: GAP, [MAT.TROUSERS]: [125, 127, 119] } }, { army: 0, slots: { [MAT.COAT]: GAP, [MAT.TROUSERS]: GAP, [MAT.HEADGEAR]: GAP } }, { army: 0, slots: {} }]); const before = Uint8Array.from(pal), film = filmPalette(pal, info);
  assert.deepEqual(pal, before, 'the analysis table is not touched'); assert.equal(film.changed, 5, 'five slots held the gap colour');
  const at = (v, m) => [...film.slice((v * ns + slot(m)) * 4, (v * ns + slot(m)) * 4 + 3)];
  assert.deepEqual(at(0, MAT.COAT), COLOUR.cs_gray, 'a Confederate coat: the grey jacket'); assert.deepEqual(at(0, MAT.SHIRT), COLOUR.shirt_gray_wool); assert.deepEqual(at(0, MAT.TROUSERS), [125, 127, 119], 'a colour that is not the gap is kept');
  assert.deepEqual(at(1, MAT.COAT), COLOUR.union_dark_blue, 'a Union coat: the dark blue'); assert.deepEqual(at(1, MAT.TROUSERS), COLOUR.sky_blue); assert.deepEqual(at(1, MAT.HEADGEAR), COLOUR.union_dark_blue);
  for (let q = 3; q < film.length; q += 4) assert.equal(film[q], 255); let diff = 0; for (let i = 0; i < film.length; i++) if (film[i] !== before[i]) diff++; assert.ok(diff <= 5 * 3, 'only the five slots differ');
});
test('the crowd swaps the table once per change, only when a backend can, and the theatre asks for it in the film view without the key M', () => {
  const c = Object.create(Crowd.prototype), calls = []; c.S = { varPal: 'analysis', varPalFilm: 'film' }; c.be = { setPalette: a => calls.push(a) };
  c.setFilmColours(true); c.setFilmColours(true); c.setFilmColours(false); c.setFilmColours(false); c.setFilmColours(true); assert.deepEqual(calls, ['film', 'analysis', 'film']); const d = Object.create(Crowd.prototype); d.S = null; d.setFilmColours(true);
  const th = fs.readFileSync(new URL('../src/theatre.mjs', import.meta.url), 'utf8'); assert.match(th, /this\.host\.crowd\.setFilmColours\(!!st\.cinema && !st\.markFull\)/);
  for (const f of ['gl', 'gpu']) assert.match(fs.readFileSync(new URL(`../src/crowd/${f}.mjs`, import.meta.url), 'utf8'), /this\.setPalette = a =>/, f + ' backend swaps the table');
});
