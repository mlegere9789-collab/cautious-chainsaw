// DEC-RECON-Q20-1 (register EG-CAV-09): the officer and the trumpeter of a cavalry unit are marked reconstructions; nothing else about a figure changes.
//   node --test docs/battle-theatre/app/tests/ranks-q20.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { rankOfPrinted, staffSlots, staffOfFigure } from '../src/history/ranks.mjs';
import { bearerSlots, bearerCount } from '../src/history/colours.mjs';
import { OFFICERS } from '../src/history/manifest.mjs';

const L = createRealHistory({ raw: loadRawFromDisk(), T: terrainMeta(), helpers: { civilDawn: m => m + 4 * 60 + 3 } });

test('rankOfPrinted: only the first printed rank word counts; no word gives null (nothing is invented); a Lt Col is a field officer, not a lieutenant', () => {
  const E = { 'Col Davis, wounded/captured': 'field officer', 'Lt Col Smith': 'field officer', 'Maj Gilmor / Maj R. Brown': 'field officer', 'Capt Winfield': 'captain', 'Lts Carpenter': 'lieutenant', 'Maj Starr, wounded; Lts Carpenter, Nolan; Capt Claflin wounded': 'field officer' };
  for (const [t, r] of Object.entries(E)) assert.equal(rankOfPrinted(t), r, t);
  for (const t of ['commander not printed', '', null, undefined, 'Gen. Stuart']) assert.equal(rankOfPrinted(t), null, String(t));       // negative controls
});
test('staff slots: an officer and a trumpeter on two distinct front-rank files that are not colour bearers, for every unit size; none for a unit under 4 figures; none for the other arms', () => {
  for (const [side, n] of [['union', 6], ['union', 40], ['confederate', 100], ['union', 299], ['confederate', 271], ['union', 840]]) {
    const s = staffSlots(side, 'cavalry', n), b = new Set(bearerSlots(n, bearerCount(side, 'cavalry')));
    assert.equal(s.length, 2, `${side} ${n}`); assert.notEqual(s[0], s[1]); for (const k of s) { assert.ok(k >= 0 && k < n); assert.ok(!b.has(k), `bearer ${k}`); }
  }
  assert.deepEqual(staffSlots('union', 'cavalry', 3), []); assert.equal(staffOfFigure('union', 'infantry', 400, 100, 'captain'), null); assert.equal(staffOfFigure('union', 'artillery', 100, 50, 'captain'), null);
  const s = staffSlots('union', 'cavalry', 300);
  assert.deepEqual(staffOfFigure('union', 'cavalry', 300, s[0], 'field officer'), { rank: 'field officer', role: 'commander' });
  assert.equal(staffOfFigure('union', 'cavalry', 300, s[0], null), null);                          // no printed rank: no officer figure
  assert.deepEqual(staffOfFigure('union', 'cavalry', 300, s[1], null), { rank: 'private', role: 'trumpeter' });
});
test('the real layer: every drawn cavalry unit with a printed commander has one officer (no long arm item, marked) and one trumpeter with a bugle (marked); every other figure is unchanged (private, no staff flag)', () => {
  let checked = 0;
  for (const u of L.units) {
    if (!u.drawn || u.arm !== 'cavalry' || !u.strength.drawn) continue;
    const t = L.enterOf(u.id) + 10, off = [], trp = [];
    for (let k = 0; k < u.strength.drawn; k++) {
      const m = L.figureManifest(u.id, k, t, {}); if (!m) continue;
      if (OFFICERS.includes(m.rank)) off.push(m); else if (m.role === 'trumpeter') trp.push(m);
      else { assert.equal(m.rank, 'private'); assert.ok(!m.flags.some(f => f.startsWith('RECONSTRUCTED_not_documented')), 'staff mark on a rifleman'); }
    }
    assert.equal(trp.length, 1, u.id); assert.deepEqual(trp[0].fields.flag_or_instrument.items, ['bugle']); assert.equal(trp[0].fields.flag_or_instrument.tier, 'plausible-procedural');
    assert.equal(trp[0].fields.flag_or_instrument.captured.length, u.side === 'confederate' ? 1 : 0);
    assert.ok(off.length <= 1, u.id);
    for (const m of off) { assert.deepEqual(m.fields.weapon.items, ['weapon_none_officer_no_long_arm']); assert.equal(m.fields.weapon.tier, 'inferred'); assert.ok(m.flags.includes('RECONSTRUCTED_not_documented:officer_figure_is_the_printed_commander(EG-CAV-09)')); assert.ok(m.fields.sidearm_sword, 'an officer keeps the sword and sidearm fields'); assert.ok(!/carbine|rifle/.test(JSON.stringify(m.fields.weapon.items))); }
    checked++;
  }
  assert.ok(checked >= 56, 'drawn cavalry units checked: ' + checked);
});
test('negative control: infantry and artillery figures never carry a staff mark; a unit with no printed commander rank (a card with none) has no officer', () => {
  let inf = 0;
  for (const u of L.units) { if (!u.drawn || u.arm === 'cavalry' || !u.strength.drawn || inf > 40) continue; const t = L.enterOf(u.id) + 10; for (const k of [0, 1, 5, u.strength.drawn - 1]) { const m = L.figureManifest(u.id, k, t, {}); if (!m || m.disputed) continue; assert.equal(m.rank, 'private'); assert.ok(!m.flags.some(f => f.startsWith('RECONSTRUCTED_not_documented'))); } inf++; }
  const noRank = L.units.filter(u => u.drawn && u.arm === 'cavalry' && /^(cs-cav-imboden-mcneill|cs-cav-jones-12va|cs-cav-robertson-5nc)$/.test(u.id));
  for (const u of noRank) for (let k = 0; k < Math.min(u.strength.drawn, 400); k++) { const m = L.figureManifest(u.id, k, L.enterOf(u.id) + 10, {}); assert.ok(!m || !OFFICERS.includes(m.rank), u.id); }
});
