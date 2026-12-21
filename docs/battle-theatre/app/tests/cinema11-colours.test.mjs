// Round 11 (DEC-CIN11-1): the colour guard. Exactly two colour bearers in a Union regiment, one in a Confederate regiment, one guidon in a Union cavalry regiment; nobody else draws a colour; the bearers
// stand in the centre files of the front rank; the Irish Brigade carries the green flag and the national colour (the marked case).
//   node --test docs/battle-theatre/app/tests/cinema11-colours.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { bearerSlots, bearerCount, roleOfFigure, COLOUR_COUNT } from '../src/history/colours.mjs';
import { layout } from '../../sim/formation.mjs';
const L = createRealHistory({ raw: loadRawFromDisk(), T: terrainMeta(), helpers: { civilDawn: m => m + 4 * 60 + 3 } }), F = L.figures;
const COLOUR = new Set(['national_color_us', 'regimental_color_union', 'flag_green_irish', 'cs_anv_battle_flag', 'guidon_swallowtail_cav']);
const colourOf = m => { const f = m.fields.flag_or_instrument; return f ? f.items.filter(i => COLOUR.has(i)) : []; };

test('the slot function: c adjacent files centred on the middle of the front rank, never beyond the line, never more than the men', () => {
  assert.deepEqual(bearerSlots(300, 2), [74, 75]); assert.deepEqual(bearerSlots(301, 2), [74, 75]); assert.deepEqual(bearerSlots(300, 1), [74]); assert.deepEqual(bearerSlots(300, 0), []);
  assert.deepEqual(bearerSlots(1, 2), [0]); assert.deepEqual(bearerSlots(2, 2), [0]); assert.deepEqual(bearerSlots(0, 2), []);
  for (const n of [3, 4, 7, 50, 123, 600]) { const s = bearerSlots(n, 2), cols = Math.ceil(n / 2); for (const k of s) assert.ok(k >= 0 && k < cols, `n=${n}: ${k} is in the front rank`); assert.equal(new Set(s).size, s.length); }
  assert.equal(bearerCount('union', 'infantry'), 2); assert.equal(bearerCount('confederate', 'infantry'), 1); assert.equal(bearerCount('union', 'cavalry'), 1); assert.equal(bearerCount('confederate', 'cavalry'), 0); assert.equal(bearerCount('union', 'artillery'), 0);
  assert.equal(roleOfFigure('union', 'infantry', 300, 74), 'colour_bearer:0'); assert.equal(roleOfFigure('union', 'infantry', 300, 75), 'colour_bearer:1'); assert.equal(roleOfFigure('union', 'infantry', 300, 76), 'rifleman');
  assert.ok(Object.isFrozen(COLOUR_COUNT));
});
test('the bearers of a unit are the men of the centre files in the formation of the unit (sim/formation.mjs: file of rank 0)', () => {
  const lay = layout({ unitId: 'x', n: 300, cx: 0, cz: 0, facingDeg: 0, formation: 'line', ranks: 2 }), s = bearerSlots(300, 2);
  for (const k of s) { assert.equal(lay.rank[k], 0); assert.ok(Math.abs(lay.file[k] - (lay.cols - 1) / 2) <= 1, 'file ' + lay.file[k] + ' of ' + lay.cols); }
});
test('every drawn infantry and cavalry unit: the colours are exactly the colour guard, and nobody else draws one', () => {
  const tally = { union: { units: 0, bad: [] }, confederate: { units: 0, bad: [] }, cav: { units: 0, bad: [] } }; let colours = 0, figures = 0, irish = 0;
  for (const u of L.units.filter(x => x.drawn && (x.arm === 'infantry' || x.arm === 'cavalry'))) {
    const e = L.enterOf(u.id), n = u.strength.drawn, ku = F.kitUnitOf(u.id); if (F.kit.units[ku.kit_unit].variants) continue;      // a disputed unit's variants: its own test below
    const got = []; for (let k = 0; k < n; k++) { const m = F.manifest(u.id, k, e); figures++; const c = colourOf(m); if (c.length) got.push([k, ...c]); }
    colours += got.length; const want = bearerSlots(n, bearerCount(u.side, u.arm)).length, t = u.arm === 'cavalry' ? tally.cav : tally[u.side];
    if (u.arm === 'cavalry' && u.side === 'confederate') { if (got.length) t.bad.push(u.id + ' ' + got.length); continue; }      // the kit has no Confederate guidon: no colour, a marked gap
    t.units++; if (got.length !== want) t.bad.push(`${u.id}: ${got.length} colours, ${want} wanted`);
    for (const [k] of got) if (!bearerSlots(n, bearerCount(u.side, u.arm)).includes(k)) t.bad.push(`${u.id}: a colour on figure ${k}`);
    if (ku.kit_unit.startsWith('US.') && /63NY|69NY|88NY|28MA|116PA/.test(ku.kit_unit)) { irish++; assert.deepEqual(got.map(g => g[1]), ['flag_green_irish', 'national_color_us'], u.id); }
  }
  assert.ok(tally.union.units > 100 && tally.confederate.units > 80 && tally.cav.units > 5, JSON.stringify([tally.union.units, tally.confederate.units, tally.cav.units]));
  assert.deepEqual([tally.union.bad, tally.confederate.bad, tally.cav.bad], [[], [], []]); assert.ok(irish >= 4, 'Irish Brigade regiments seen: ' + irish);
  assert.ok(colours / figures < 0.006, `${colours} colours of ${figures} figures`);
});
test('a Union regiment carries a national and a regimental colour, a Confederate regiment the battle flag, a Union cavalry regiment a guidon', () => {
  const u = L.units.find(x => x.drawn && x.arm === 'infantry' && x.side === 'union' && !/63NY|69NY|88NY|28MA|116PA/.test(F.kitUnitOf(x.id).kit_unit)), cs = L.units.find(x => x.drawn && x.arm === 'infantry' && x.side === 'confederate'), cav = L.units.find(x => x.drawn && x.arm === 'cavalry' && x.side === 'union');
  const got = (v) => { const e = L.enterOf(v.id), r = []; for (let k = 0; k < v.strength.drawn; k++) r.push(...colourOf(F.manifest(v.id, k, e))); return r.sort(); };
  assert.deepEqual(got(u), ['national_color_us', 'regimental_color_union']); assert.deepEqual(got(cs), ['cs_anv_battle_flag']); assert.deepEqual(got(cav), ['guidon_swallowtail_cav']);
});
test('the disputed unit (the 140th New York) keeps its bearers: the colour guard is drawn in the army\'s generic dress, never a draw', () => {
  const u = L.units.find(x => x.drawn && /140NY/.test(x.id) || /140NY/.test(F.kitUnitOf(x.id).kit_unit)); assert.ok(u, 'the 140th NY is drawn');
  assert.deepEqual(['colour_bearer:0', 'colour_bearer:1'], bearerSlots(u.strength.drawn, 2).map((k, i) => F.roleOf(u.id, k)));
});
