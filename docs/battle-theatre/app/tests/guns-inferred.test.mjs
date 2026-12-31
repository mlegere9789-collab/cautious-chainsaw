// Node tests of how an INFERRED gun count enters the layer (DEC-GUNS-INFERRED-1): a count whose figure is printed by a report but whose unit, day or count is READ from the page (evidence line of tier inferred)
// is drawn as before and marked tier inferred end to end (battery-guns.json `inferred`, the layer's guns.tier, the source key, the card), never listed as documented, never with a number the lines do not print.
//   node --test docs/battle-theatre/app/tests/guns-inferred.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { BT } from './node-world.mjs';
import { verifiedGuns } from '../tools/build-guns.mjs';
import { loadRawFromDisk, terrainMeta } from '../tools/history-report.mjs';
import { createRealHistory } from '../src/history/real.mjs';
import { gunsRows } from '../src/ui/card-sections.mjs';
const J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8')), bg = J('app/data/battery-guns.json'), vb = J('kit/verified_batteries.json');
const r = (lo, hi = lo) => ({ low: lo, high: hi, lines: 1 });
const gl = (as_of, state, total, tier, id) => ({ as_of, state, scope: 'battery', total, tier, pieces: [{ printed: total + ' guns', count: total, type_id: 'napoleon_12pdr_m1857' }], evidence_ids: [id || `e-${state}${total}${as_of || 'u'}`], cite: { source_id: 'OR27-1' } });
const unit = id => ({ id, name: id, arm: 'artillery', level: 'battery', children: [] });
const table = (status, lines, rb) => ({ batteries: { b: { status, unverified: false, guns: lines, range_by_date: rb } } });
const run = (status, lines, rb) => verifiedGuns(table(status, lines, rb), [unit('b')], []);

test('the builder: a battery whose only figure is inferred is drawn, tier inferred, count_tier inferred, the lines named, and the basis says INFERRED, not documented', () => {
  const [x] = run('inferred', [gl('1863-07-02', 'present', 6, 'inferred', 'e1')], { '1863-07-02': { present: r(6) } });
  assert.equal(x.total, 6); assert.equal(x.tier, 'inferred'); assert.equal(x.count_tier, 'inferred'); assert.deepEqual(x.inferred_lines, ['e1']); assert.match(x.basis, /^INFERRED, not documented/); assert.deepEqual(x.evidence_ids, ['e1']);
});
test('the builder: negative controls. Documented lines on a verified row stay documented; a documented count that depends on an inferred figure is NOT documented; the number is never invented', () => {
  const [d] = run('verified', [gl('1863-07-02', 'present', 6, 'documented', 'd1')], { '1863-07-02': { present: r(6) } }); assert.equal(d.count_tier, 'documented'); assert.equal(d.tier, 'documented'); assert.equal(d.inferred_lines, undefined);
  // an inferred line that AGREES with the documented one adds nothing and takes nothing: the count stays documented
  const [a] = run('verified', [gl('1863-07-02', 'present', 6, 'documented', 'd1'), gl('1863-07-02', 'present', 6, 'inferred', 'i1')], { '1863-07-02': { present: r(6) } }); assert.equal(a.count_tier, 'documented');
  // an inferred line that DISAGREES (documented 4, inferred 6 on one day): the drawn top of the range (6) rests on the inferred figure, so it is inferred (it was wrongly documented before)
  const [m] = run('verified', [gl('1863-07-01', 'present', 6, 'inferred', 'i1'), gl('1863-07-01', 'present', 4, 'documented', 'd1')], { '1863-07-01': { present: r(4, 6) } }); assert.equal(m.total, 6); assert.equal(m.count_tier, 'inferred'); assert.deepEqual(m.inferred_lines, ['i1']);
  // the count is one the lines print: no line, no count
  assert.equal(run('inferred', [], {}).length, 0); assert.equal(run('gap', [gl('1863-07-02', 'present', 6, 'inferred')], { '1863-07-02': { present: r(6) } }).length, 0);
  assert.equal(run('unverified', [gl('1863-07-02', 'present', 6, 'inferred')], { '1863-07-02': { present: r(6) } }).length, 0);
  // a conflict row of inferred alternatives that disagree draws nothing (no default)
  assert.equal(run('conflict', [{ ...gl('1863-07-02', 'present', 6, 'inferred', 'a'), alt: 'A' }, { ...gl('1863-07-02', 'present', 4, 'inferred', 'b'), alt: 'B' }], { '1863-07-02': { present: r(4, 6) } }).length, 0);
});
test('the builder: figures dated wholly outside 1 to 3 July are no count of the battle: nothing is drawn (1st RI, 3rd NY; Stuart\'s six pieces of 24 June)', () => {
  assert.equal(run('inferred', [gl('1863-07-10', 'present', 6, 'inferred')], { '1863-07-10': { present: r(6) } }).length, 0);
  assert.equal(run('inferred', [gl('1863-05-03', 'present', 6, 'inferred')], { '1863-05-03': { present: r(6) } }).length, 0);
  assert.equal(run('inferred', [gl(null, 'present', 6, 'inferred')], { undated: { present: r(6) } }).length, 1, 'an undated figure of the guns present is admitted as before for the documented ones (marked inferred here)');
});
test('the data: every battery of verified is documented and every battery of inferred is inferred, no battery is in both, no inferred count has an invented number (each total is a total of one of its own lines)', () => {
  const ids = new Set(bg.verified.map(x => x.history)); for (const x of bg.verified) { assert.equal(x.count_tier, 'documented', x.history); assert.equal(x.tier === 'documented' || x.tier === 'plausible-procedural', true); }
  assert.ok(bg.inferred.length >= 28 && bg.verified.length >= 30, `${bg.verified.length} documented, ${bg.inferred.length} inferred`);
  for (const x of bg.inferred) {
    assert.ok(!ids.has(x.history), x.history + ' is in both'); assert.equal(x.count_tier, 'inferred', x.history); assert.notEqual(x.tier, 'documented', x.history); assert.ok(x.evidence_ids.length, x.history);
    const row = vb.batteries[x.history] || vb.formations[x.history], tot = new Set(row.guns.filter(g => g.total != null).map(g => g.total)); assert.ok(x.schedule ? x.schedule.steps.every(s => tot.has(s.count) || x.shared_entry) : (tot.has(x.total) || !!x.shared_entry), x.history + ': ' + x.total + ' is no figure of the table');
    assert.ok(['inferred'].includes(row.status) || row.guns.some(g => g.tier !== 'documented'), x.history);
  }
  // none of the batteries the table keeps as a conflict or a gap is adopted
  for (const x of [...bg.verified, ...bg.inferred]) { const row = vb.batteries[x.history] || vb.formations[x.history]; assert.ok(['verified', 'inferred', 'conflict'].includes(row.status), x.history); assert.equal(row.unverified, false); }
});
test('the data: the 22 batteries that lost a drawn count in the chain of 2026-12-30 have it again, the same number, marked inferred; the one with no battle-day figure (Stuart\'s horse artillery) stays undrawn', () => {
  const back = { 'cs-1c-res-art-alexander-bath': 4, 'cs-1c-res-art-alexander-madisonla': 4, 'us-11c-art-13ny': 4, 'us-12c-art-1nym': 4, 'us-3c-art-1njb': 6, 'us-3c-art-1nyd': 6, 'us-3c-art-1rie': 6, 'us-3c-art-4ny': 6, 'us-art-reserve-huntington-1nh': 6, 'us-art-reserve-huntington-1ohh': 6, 'us-art-reserve-taft-2ct': 6 };
  // DEC-RECON-ROSTER-2: five battalions of this list became formations of batteries; each draws the SUM of its batteries (Washington Artillery 8 of the 10: its two howitzers held in reserve belong to no company the table names)
  const KIDS_OF = id => JSON.parse(fs.readFileSync(path.join(BT, 'history/units.json'), 'utf8')).units.find(u => u.id === id).children, ALL = new Map([...bg.verified, ...bg.inferred].map(x => [x.history, x]));
  for (const [f, n] of Object.entries({ 'cs-1c-mclaws-cabell': 15, 'cs-1c-res-art-washington': 8, 'cs-2c-johnson-andrews': 16, 'cs-2c-res-art-nelson': 13, 'cs-2c-rodes-carter': 16 })) { assert.equal(KIDS_OF(f).reduce((t, k) => t + (ALL.get(k) ? ALL.get(k).total : 0), 0), n, f); assert.ok(!ALL.has(f), f + ' is a formation and draws nothing of its own'); }
  const sh = { 'us-art-reserve-huntington-1pag': 3, 'us-art-reserve-mcgilvery-pac': 3, 'us-art-reserve-mcgilvery-paf': 3, 'us-art-reserve-ransom-3usf': 3, 'us-art-reserve-ransom-3usk': 3 }, I = new Map(bg.inferred.map(x => [x.history, x]));
  for (const [id, n] of Object.entries(back)) { assert.equal(I.get(id).total, n, id); assert.equal(I.get(id).tier, 'inferred', id); }
  for (const [id, n] of Object.entries(sh)) { const x = I.get(id); assert.equal(x.total, n, id); assert.equal(x.count_tier, 'inferred'); assert.equal(x.tier, 'plausible-procedural', 'the even split of the entry is plausible-procedural, as before'); assert.equal(x.shared_entry.entry_tier, 'inferred', 'the entry figure is no longer documented'); }
  assert.ok(![...I.keys(), ...bg.verified.map(x => x.history)].includes('cs-cav-horse-art'));
});
test('the layer: an inferred count is drawn, guns.tier inferred, the source is KIT-INFERRED-GUNS (never KIT-VERIFIED-GUNS), the card says so; a documented one is unchanged', async () => {
  const L = createRealHistory({ raw: loadRawFromDisk(), T: terrainMeta(), helpers: { civilDawn: m => m + 4 * 60 + 3 } }), get = id => L.units.find(u => u.id === id).guns;
  const i = get('us-3c-art-1njb'), d = get('us-12c-art-4usf');
  assert.equal(i.count, 6); assert.equal(i.tier, 'inferred'); assert.equal(i.count_tier, 'inferred'); assert.ok(i.sources.includes('KIT-INFERRED-GUNS') && !i.sources.includes('KIT-VERIFIED-GUNS')); assert.ok(i.evidence_ids.length); assert.ok(L.sources['KIT-INFERRED-GUNS']);
  assert.equal(d.tier, 'documented'); assert.ok(d.sources.includes('KIT-VERIFIED-GUNS') && !d.sources.includes('KIT-INFERRED-GUNS'));
  const card = gunsRows({ guns: { ...i, status: 'drawn', crew_per_gun: 9, limbers: 'x' } }), cardD = gunsRows({ guns: { ...d, status: 'drawn', crew_per_gun: 9, limbers: 'x' } });
  assert.match(card, /inferred/); assert.match(card, /count is inferred, not documented/); assert.doesNotMatch(cardD, /count is inferred, not documented/);
  assert.equal(get('cs-cav-horse-art').status, 'not_applicable', 'a formation of batteries since DEC-RECON-ROSTER-2: its batteries carry the guns'); for (const b of ['breathed', 'chew', 'griffin', 'hart', 'mcgregor', 'moorman']) assert.equal(get('cs-cav-horse-art-' + b).status, 'not_drawn', b + ': no figure of the battle days (the horse artillery prints no total of the scene days)');
});
