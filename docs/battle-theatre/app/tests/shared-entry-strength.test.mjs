// Node tests (no browser): a printed entry that stands for ONE consolidated battery draws its men once, not once per roster unit, and its card says so.
// The roster expands "1st Pennsylvania Light, Batteries F and G" into two units. history/units.json names the entry on each member (`entry`, from kit/verified_oob.json via tools/bt/oob_adopt.py): the entry takes ONE
// pool share and its members divide it (strength.mjs); a documented figure that is the entry's (`strength_verified.shared_with`) is divided between the members on the field (real.mjs). The members together
// draw exactly the entry's figure; the split is plausible-procedural and marked; the entry's own figure stays documented.
//   node --test docs/battle-theatre/app/tests/shared-entry-strength.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { allocateStrengths, entryShare, entryMembers } from '../src/history/strength.mjs';
import { sharedEntryRows } from '../src/ui/card-sections.mjs';

const GROUPS = [['us-art-reserve-huntington-1paf', 'us-art-reserve-huntington-1pag'], ['us-art-reserve-ransom-3usf', 'us-art-reserve-ransom-3usk'], ['us-art-reserve-mcgilvery-pac', 'us-art-reserve-mcgilvery-paf']];
const raw = loadRawFromDisk(), TM = terrainMeta(), helpers = { civilDawn: m => m + 4 * 60 + 3 };
const build = r => createRealHistory({ raw: r, T: TM, helpers });
const L = build(raw), by = id => L.units.find(u => u.id === id);

test('entryShare: an even split that keeps the total (the remainder to the first members)', () => {
  for (let total = 0; total <= 300; total++) for (const k of [1, 2, 3, 4]) assert.equal(Array.from({ length: k }, (_, i) => entryShare(total, k, i)).reduce((a, b) => a + b, 0), total);
  assert.deepEqual([entryShare(107, 2, 0), entryShare(107, 2, 1)], [54, 53]);
});

test('the product: the members of each printed entry together draw ONE pool share, not one each', () => {
  for (const [a, b] of GROUPS) {
    const ua = by(a), ub = by(b), sa = ua.strength.shared_entry, sb = ub.strength.shared_entry;
    assert.ok(sa && sb, `${a} and ${b} name their entry`);
    assert.deepEqual(sa.members, [a, b]); assert.deepEqual(sb.members, [a, b]);
    // DEC-OOB-INFERRED-1: Thompson's C and F (McGilvery) now adopt the entry's INFERRED figure (105, 2-3 July) instead of the pool share (107): the members together draw the entry's figure, marked inferred; the other entries keep the pool share
    const total = sa.entry_max != null ? sa.entry_max : sa.entry_share; if (sa.entry_max != null) assert.equal(sa.entry_tier, 'inferred', `${a}: the entry's own figure is inferred in the table, never documented`);
    assert.equal(ua.strength.drawn + ub.strength.drawn, total, `${a} + ${b} draw the entry's one figure (${total}), not twice it`);
    assert.equal(ua.strength.drawn, entryShare(total, 2, 0)); assert.equal(ub.strength.drawn, entryShare(total, 2, 1));
    assert.equal(ua.strength.tier, 'plausible-procedural'); assert.equal(sa.split_tier, 'plausible-procedural');
    if (sa.entry_max != null) { assert.match(ua.strength.basis, /^INFERRED, not documented/); assert.match(ua.strength.basis, /One figure for the printed entry of 2 roster units/); assert.match(ua.strength.basis, /This unit draws 53 of the entry's 105/); } else { assert.match(ua.strength.basis, /One figure for 2 roster units/); assert.match(ua.strength.basis, /printed once, as one battery/); }   /* DEC-OOB-INFERRED-1: an adopted entry's basis is the table record's, which names the entry */
    if (a !== 'us-art-reserve-ransom-3usf') assert.ok((Array.isArray(sa.entry_alternatives) && sa.entry_alternatives.length) || (sa.entry_max != null && ua.strength.alternatives.length), 'the entry\'s own figures of the verified table stay on the record (an adopted entry carries them as the unit\'s alternatives)');
    else assert.equal(sa.entry_alternatives, undefined, 'the table holds no strength for Turnbull\'s F and K (a recorded gap): nothing to carry');
  }
  const loner = by('us-art-reserve-huntington-1nh'); assert.equal(loner.strength.shared_entry, undefined); // DEC-RECON-STRENGTHS-1: Huntington's 1st New Hampshire battery has no printed strength; it was drawn at the pool share (107) and is now drawn at the top of its marked reconstruction (the interquartile range of the five battery strengths of its corps, 103 to 104),
  // the pool share it replaced stays on the record. It is still a unit of its own (no entry), drawn once.
  assert.equal(loner.strength.kind, 'reconstructed'); assert.equal(L.strengths.get(loner.id).shares_replaced, 103)   /* DEC-GROUND-EXTEND-1: 107 before Taft's 1st Connecticut Heavy (its present part) became a leaf of the Artillery Reserve pool: pool / (n + 1) */ ;; assert.deepEqual([loner.strength.min, loner.strength.max, loner.strength.drawn], [103, 104, 104], 'a battery that is a unit of its own is drawn once, at the top of its reconstructed range'); assert.equal(loner.strength.tier, 'plausible-procedural');
});

test('the world draws what the layer says: one soldier per figure, entry members included', () => {
  for (const [a, b] of GROUPS) for (const id of [a, b]) { const u = by(id); assert.ok(u.drawn, id); assert.ok(u.strength.drawn > 0); }
});

test('allocateStrengths: a printed entry is one share; with no entry the members take one share each', () => {
  const units = [
    { id: 'c', level: 'corps', parent: null, children: ['a', 'b', 'x', 'y'], status: 'on_field', strength: { strength: 400, label: 'C', lost: 40, basis_printed: 'p' } },
    ...['a', 'b', 'x', 'y'].map(id => ({ id, level: 'battery', arm: 'artillery', parent: 'c', children: [], status: 'on_field', strength: null })),
  ];
  const plain = allocateStrengths(units).strengths;
  assert.deepEqual(['a', 'b', 'x', 'y'].map(id => plain.get(id).drawn), [100, 100, 100, 100]);
  const withEntry = units.map(u => (u.id === 'a' || u.id === 'b' ? { ...u, entry: { members: ['a', 'b'], printed: 'Batteries A and B' } } : u)), s = allocateStrengths(withEntry).strengths;
  assert.deepEqual(['a', 'b', 'x', 'y'].map(id => s.get(id).drawn), [50, 50, 100, 100]);
  assert.equal(s.get('a').drawn + s.get('b').drawn, 100, 'the entry takes one share');
  assert.equal(s.get('a').shared_entry.entry_share, 100); assert.equal(entryMembers(withEntry[1]).join(), 'a,b'); assert.equal(entryMembers(units[3]), null);
  const odd = allocateStrengths(units.map(u => (u.id === 'a' || u.id === 'b' ? { ...u, entry: { members: ['a', 'b'], printed: 'P' } } : u)).map(u => (u.id === 'c' ? { ...u, strength: { ...u.strength, strength: 428 } } : u))).strengths;
  assert.deepEqual([odd.get('a').drawn, odd.get('b').drawn], [54, 53], 'the remainder goes to the first member');
});

test('allocateStrengths: a member of the entry that is not on the field leaves the whole share to the member that is', () => {
  const units = [
    { id: 'c', level: 'corps', parent: null, children: ['a', 'b', 'x'], status: 'on_field', strength: { strength: 300, label: 'C', lost: 30, basis_printed: 'p' } },
    { id: 'a', level: 'battery', arm: 'artillery', parent: 'c', children: [], status: 'on_field', strength: null, entry: { members: ['a', 'b'], printed: 'P' } },
    { id: 'b', level: 'battery', arm: 'artillery', parent: 'c', children: [], status: 'never_on_field', strength: null, entry: { members: ['a', 'b'], printed: 'P' } },
    { id: 'x', level: 'battery', arm: 'artillery', parent: 'c', children: [], status: 'on_field', strength: null },
  ];
  const s = allocateStrengths(units).strengths;
  assert.equal(s.get('a').drawn, 150); assert.equal(s.get('b').drawn, 0); assert.equal(s.get('x').drawn, 150);
});

// ---- the adoption of a documented figure that is the entry's
const adopted = (min, max, sw, extra = {}) => ({ status: 'adopted', basis_key: 'taken_into_action|officers_and_men', min, max, tier: 'documented', basis: 'documented: taken into action; range', sources: ['OR27-1'], cites: [], evidence_ids: [], alternatives: [{ key: 'taken_into_action|officers_and_men', low: min, high: max, tier: 'documented', spans_dates: false, by_as_of: {} }],
  figure_kind: 'officers_and_men', exact: true, as_of: '1863-07-02', shared_with: sw, ...extra });
function withRecords(records) {
  return { ...raw, units: { ...raw.units, units: raw.units.units.map(u => (records[u.id] ? { ...u, strength_verified: records[u.id] } : u)) } };
}

test('a documented figure of the entry is divided between its members: together exactly the entry, the split marked, the entry documented', () => {
  const [a, b] = GROUPS[0], Lx = build(withRecords({ [a]: adopted(144, 144, [b]), [b]: adopted(144, 144, [a]) })), ua = Lx.units.find(u => u.id === a), ub = Lx.units.find(u => u.id === b);
  assert.deepEqual([ua.strength.drawn, ub.strength.drawn], [72, 72]); assert.equal(ua.strength.drawn + ub.strength.drawn, 144);
  assert.deepEqual([ua.strength.min, ua.strength.max], [72, 72]);
  for (const u of [ua, ub]) { assert.equal(u.strength.tier, 'plausible-procedural'); assert.equal(u.strength.shared_entry.entry_tier, 'documented'); assert.equal(u.strength.shared_entry.entry_max, 144); assert.equal(u.strength.shared_entry.split_tier, 'plausible-procedural'); assert.equal(u.strength.basis_key, 'taken_into_action|officers_and_men'); }
  assert.match(ua.strength.basis, /This unit draws 72 of the entry's 144/);
});

test('an odd documented figure: the remainder to the first member; a range is divided end by end', () => {
  const [a, b] = GROUPS[2], Lx = build(withRecords({ [a]: adopted(103, 105, [b]), [b]: adopted(103, 105, [a]) })), ua = Lx.units.find(u => u.id === a), ub = Lx.units.find(u => u.id === b);
  assert.deepEqual([ua.strength.max, ub.strength.max], [53, 52]); assert.equal(ua.strength.max + ub.strength.max, 105);
  assert.deepEqual([ua.strength.min, ub.strength.min], [52, 51]); assert.equal(ua.strength.min + ub.strength.min, 103);
  assert.equal(ua.strength.drawn + ub.strength.drawn, 105, 'the top of the range is drawn, as for every adopted range');
});

test('a documented upper bound of the entry clamps the entry once, then the members divide it', () => {
  const [a, b] = GROUPS[1], bound = (sw) => ({ status: 'bound_only', flag: 'bound_only', tier: 'documented', default: null, shared_with: sw, bound: { kind: 'upper', value: 60, hedge: 'not more than 60', basis_key: 'x', as_of: '1863-07-02' }, basis: 'bound', sources: [], cites: [], evidence_ids: [], alternatives: [], note: 'n' });
  const Lx = build(withRecords({ [a]: bound([b]), [b]: bound([a]) })), ua = Lx.units.find(u => u.id === a), ub = Lx.units.find(u => u.id === b);
  assert.equal(ua.strength.drawn + ub.strength.drawn, 60, 'the entry is clamped to its bound once (the pool share of the two, 103, is above it)');
  assert.deepEqual([ua.strength.drawn, ub.strength.drawn], [30, 30]);
});

test('the card says that the unit is one battery of a printed entry, who the members are, and what is documented and what is a split', () => {
  const [a, b] = GROUPS[0], u = by(a), nameOf = id => (L.units.find(x => x.id === id) || {}).name || id, html = sharedEntryRows(u, nameOf);
  assert.match(html, /One battery/); assert.match(html, /1st Pennsylvania Light, Batteries F and G/); assert.match(html, /is printed once/); assert.match(html, /never a copy each/); assert.match(html, /EG-0993/);
  assert.ok(html.includes(nameOf(a)) && html.includes(nameOf(b)));
  assert.match(html, /plausible-procedural/); assert.match(html, /aggregate present 144/, 'the entry\'s own figure stays in sight');
  assert.equal(sharedEntryRows(by('us-art-reserve-huntington-1nh'), nameOf), '', 'a battery that is a unit of its own gets no note');
  const g = sharedEntryRows(by('us-art-reserve-ransom-3usf'), nameOf); assert.match(g, /guns: 3 of the entry's 6/);
  assert.match(g, /men: 52 of one pool share of 103/);
});
