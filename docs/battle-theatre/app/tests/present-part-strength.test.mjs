// DEC-GROUND-EXTEND-1 (EG-RECON-ARRIVALS-2-08): the PRESENT PART of a unit partly on the field is a leaf of the strength pool. Node tests, no browser.
//   - a unit on the field or partly on it whose sub-units are all off the field takes one pool share, marked; nothing is subtracted for the absent part (no figure is printed for it);
//   - negative controls: a sub-unit that IS on the field keeps the unit an aggregate; a unit wholly off the field stays at zero; a childless unit is unchanged;
//   - on the real units only the two pools that hold the 32d Massachusetts and Taft's 1st Connecticut Heavy change, and there each sibling's share is exactly pool / (n + 1) where it was pool / n.
import test from 'node:test'; import assert from 'node:assert/strict';
import { allocateStrengths, presentPart } from '../src/history/strength.mjs';
import { loadRawFromDisk } from '../tools/history-report.mjs';

const mk = (over = {}) => [
  { id: 'c', level: 'corps', parent: null, children: ['a', 'b', 'p'], status: 'on_field', strength: { strength: 900, label: 'C', lost: 90, basis_printed: 'x' } },
  { id: 'a', level: 'regiment', arm: 'infantry', parent: 'c', children: [], status: 'on_field', strength: null },
  { id: 'b', level: 'regiment', arm: 'infantry', parent: 'c', children: [], status: 'on_field', strength: null },
  { id: 'p', level: 'regiment', arm: 'infantry', parent: 'c', children: ['p-co'], status: 'partly_on_field', strength: null, ...over },
  { id: 'p-co', level: 'company', arm: 'infantry', parent: 'p', children: [], status: 'never_on_field', strength: null },
];

test('the present part of a partly-on-field regiment is a leaf: one pool share, marked, nothing subtracted', () => {
  const U = mk(), by = new Map(U.map(u => [u.id, u])), s = allocateStrengths(U).strengths;
  assert.equal(presentPart(by.get('p'), by), true);
  assert.deepEqual(['a', 'b', 'p'].map(id => s.get(id).drawn), [300, 300, 300], 'the pool 900 is shared by three leaves');
  assert.equal(s.get('p').kind, 'procedural'); assert.equal(s.get('p').present_part.register, 'EG-RECON-ARRIVALS-2-08'); assert.deepEqual(s.get('p').present_part.absent_children, ['p-co']);
  assert.match(s.get('p').basis, /PRESENT PART/); assert.equal(s.get('a').present_part, undefined, 'a sibling carries no present-part marking');
  assert.equal(s.get('p-co').drawn, 0, 'the absent company draws nothing');
});

test('without the rule (the unit wholly off the field) the siblings share 450 each: the shares move only by the one added leaf', () => {
  const s = allocateStrengths(mk({ status: 'never_on_field' })).strengths;
  assert.deepEqual(['a', 'b', 'p'].map(id => s.get(id).drawn), [450, 450, 0]);
});

test('negative controls: a sub-unit on the field keeps the unit an aggregate; a childless unit and an aggregate are unchanged', () => {
  const U = mk(); U[4] = { ...U[4], status: 'on_field' }; const by = new Map(U.map(u => [u.id, u])), s = allocateStrengths(U).strengths;
  assert.equal(presentPart(by.get('p'), by), false, 'a company on the field carries the men itself');
  assert.equal(s.get('p').kind, 'none'); assert.equal(s.get('p').drawn, 0); 
  assert.deepEqual(['a', 'b', 'p-co'].map(id => s.get(id).drawn), [300, 300, 300]);
  const U2 = mk(); assert.equal(presentPart(new Map(U2.map(u => [u.id, u])).get('a'), new Map(U2.map(u => [u.id, u]))), false, 'a childless unit is not a present part');
  const corps = new Map(U2.map(u => [u.id, u])); assert.equal(presentPart(corps.get('c'), corps), false, 'a corps is not leaf level');
});

test('real units: only the pools of the 32d Massachusetts and Taft change; each sibling share goes from pool/n to pool/(n+1); every other unit is identical', () => {
  const raw = loadRawFromDisk(), U = raw.units.units, by = new Map(U.map(u => [u.id, u]));
  const PP = U.filter(u => presentPart(u, by)).map(u => u.id).sort();
  assert.deepEqual(PP, ['us-5c-1d-sweitzer-32ma', 'us-art-reserve-taft-1ctheavy']);
  const after = allocateStrengths(U), off = U.map(u => (PP.includes(u.id) ? { ...u, status: 'never_on_field' } : u)), before = allocateStrengths(off);
  const owners = new Set(PP.map(id => after.claimed.get(id))); assert.equal(owners.size, 2, 'the two present parts are in two different pools'); assert.ok(PP.every(id => after.claimed.has(id)), 'each present part is claimed by a figured ancestor');
  const poolOf = new Map(after.pools.map(p => [p.owner, p])), poolB = new Map(before.pools.map(p => [p.owner, p]));
  for (const [id, sa] of after.strengths) {
    const sb = before.strengths.get(id), owner = after.claimed.get(id);
    if (!owners.has(owner)) { assert.deepEqual(sa, sb, `${id}: outside the two pools nothing changes`); continue; }
    if (PP.includes(id)) { assert.ok(sa.drawn > 0 && sb.drawn === 0); continue; }
    if (sa.kind === 'procedural' && sb.kind === 'procedural' && !sa.shared_entry) {
      const pa = poolOf.get(owner), pb = poolB.get(owner);
      assert.equal(sb.drawn, Math.round(pb.pool / pb.leaves_on_field), `${id}: before = pool / n`);
      assert.equal(sa.drawn, Math.round(pa.pool / pa.leaves_on_field), `${id}: after = pool / (n + 1)`); assert.equal(pa.leaves_on_field, pb.leaves_on_field + (PP.filter(x => after.claimed.get(x) === owner).length));
    }
  }
});
