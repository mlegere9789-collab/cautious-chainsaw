// DEC-OOB-INFERRED-1: an inferred strength or commander figure of the verified table enters the layer marked inferred end to end (data, layer, notes, card); never documented;
// a documented figure wins; a conflict set keeps every alternative and no figure. Negative controls included.
//   node --test docs/battle-theatre/app/tests/oob-inferred.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { BT } from './node-world.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';

const raw = loadRawFromDisk(), TM = terrainMeta();
const L = createRealHistory({ raw, T: TM, helpers: { civilDawn: m => m + 4 * 60 + 3 } });
const sv = id => (raw.units.units.find(u => u.id === id) || {}).strength_verified;
const U = id => L.units.find(u => u.id === id);
const inferredAdopted = raw.units.units.filter(u => u.strength_verified && u.strength_verified.status === 'adopted' && u.strength_verified.tier === 'inferred');

test('inferred strength: every adopted inferred record is drawn at the top of its range, tier inferred, never documented, with the mark in the basis and the notes', () => {
  assert.ok(inferredAdopted.length > 50);
  let drawn = 0;
  for (const r of inferredAdopted) {
    const u = U(r.id); if (!u || u.render.status === 'not_on_field') continue;
    const s = u.strength, v = r.strength_verified;
    if (v.shared_with) continue;                                          // a shared entry: its member's share is plausible-procedural, the entry's tier is carried in shared_entry
    assert.notEqual(s.tier, 'documented', r.id); assert.equal(s.tier, 'inferred', r.id);
    assert.equal(s.max, v.max, r.id); assert.equal(s.min, v.min, r.id);   // the range is the table's, no number added
    assert.match(s.basis, /^INFERRED, not documented/, r.id); assert.match(u.notes, /INFERRED, not documented/, r.id);
    if (u.drawn) { assert.equal(s.drawn, v.max, r.id); drawn++; }
  }
  assert.ok(drawn > 40);
});

test('negative control: no documented record carries the inferred mark, and no inferred record is documented', () => {
  for (const u of raw.units.units) {
    const v = u.strength_verified; if (!v) continue;
    if (v.tier === 'documented') assert.doesNotMatch(v.basis || '', /INFERRED/, u.id);
    if (v.tier === 'inferred') assert.ok((v.inferred_lines || []).length > 0, u.id);
  }
  for (const u of L.units) if (u.strength.basis_key && u.strength.tier === 'documented') assert.doesNotMatch(u.strength.basis, /^INFERRED/, u.id);
});

test('documented wins: a unit whose table holds a documented figure keeps the documented tier (the 8th Virginia, 200 on 3 July)', () => {
  const u = U('cs-1c-pickett-garnett-8va'); assert.equal(u.strength.tier, 'documented'); assert.equal(u.strength.max, 200); assert.doesNotMatch(u.strength.basis, /INFERRED/);
});

test('conflict sets: no figure, every alternative carried, no default', () => {
  const conflicts = raw.units.units.filter(u => u.strength_verified && u.strength_verified.status === 'conflict'); assert.ok(conflicts.length > 20);
  for (const c of conflicts) { const v = c.strength_verified; assert.equal(v.default, null, c.id); assert.equal(v.min, undefined, c.id); assert.ok(v.alternatives.length >= 1, c.id); const u = U(c.id); if (u) { assert.equal(u.strength.min, null, c.id); assert.equal(u.strength.selection_status, 'conflict', c.id); } }
});

test('inferred commanders: marked inferred in the record and the notes; a commander conflict set is left with the printed commanders', () => {
  const inferredOnly = raw.units.units.filter(u => u.commanders_verified && !u.commanders_verified.some(c => c.tier === 'documented')); assert.ok(inferredOnly.length > 50);
  for (const u of inferredOnly) { assert.ok(u.commanders_verified.every(c => c.tier === 'inferred'), u.id); const l = U(u.id); if (l) { assert.match(l.notes, /\(inferred\)/, u.id); assert.match(l.notes, /INFERRED, not documented/, u.id); } }
  for (const id of ['us-1c-2d-paul', 'us-1c-3d-stannard', 'us-2c-1d-zook-140pa']) assert.equal(raw.units.units.find(u => u.id === id).commanders_verified, undefined, id);   // table field `conflict` (alternatives with alt letters): untouched
});

test('the card marks an inferred strength: the strength basis line carries the inferred pill', () => {
  const src = fs.readFileSync(path.join(BT, 'app/src/ui/card.mjs'), 'utf8');
  assert.match(src, /Strength basis: \$\{u\.strength\.tier === 'inferred' \? pill\('inferred'\)/);
});
