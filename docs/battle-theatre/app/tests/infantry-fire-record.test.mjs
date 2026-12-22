// The infantry fire record (app/data/infantry-fire-record.json, tools/bt/build_infantry_record.py, DEC-INFFIRE-1): every event and window rests on a verified quote of an Official Records report, the tiers follow the rules of
// the extractor, a window exists only where a start and an end are printed (or a printed duration), no unit appears outside the roster or before its documented arrival, a unit without a window is a registered gap with the search made,
// and a conflict is a set of alternatives that no default picks.
//   node --test docs/battle-theatre/app/tests/infantry-fire-record.test.mjs
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path';
import { BT } from './node-world.mjs';
import { resolveFireWindows, weakestTier } from '../src/history/fire-windows.mjs';

const J = f => JSON.parse(fs.readFileSync(path.join(BT, f), 'utf8'));
const REC = J('app/data/infantry-fire-record.json'), UNITS = J('history/units.json').units, ROSTER = new Map(UNITS.map(u => [u.id, u]));
const TIERS = ['documented', 'inferred', 'plausible-procedural'], D = d => (30 + d - 1) * 1440;
const REGS = UNITS.filter(u => u.arm === 'infantry' && ['regiment', 'battalion', 'company'].includes(u.level) && ['on_field', 'partly_on_field'].includes(u.status));

test('the record: schema, unique ids, roster infantry units, tiers by part, the basis of start and end named', () => {
  assert.equal(REC.schema, 'infantry-fire-record-1'); assert.ok(REC.windows.length >= 10, 'windows read from the reports'); const seen = new Set();
  for (const w of REC.windows) {
    assert.ok(!seen.has(w.id), w.id); seen.add(w.id);
    for (const u of w.units) { const r = ROSTER.get(u); assert.ok(r && r.arm === 'infantry', `${w.id}: ${u} is no roster infantry unit`); }
    assert.ok(TIERS.includes(w.tier) && TIERS.includes(w.start_tier) && TIERS.includes(w.end_tier), w.id);
    const expect = w.scope === 'brigade' ? weakestTier(w.start_tier, w.end_tier, 'inferred') : weakestTier(w.start_tier, w.end_tier);
    assert.equal(w.tier, expect, `${w.id}: the window shows the weakest of its start and end (and of its scope)`);
    assert.ok(w.start_basis && w.end_basis, w.id); assert.ok([1, 2, 3].includes(w.day), `${w.id}: day ${w.day}`);
    assert.ok(w.sources.length >= 1 && w.sources.every(s => /^OR27-[12]-R\d+$/.test(s.report_id) && s.quote.length > 10 && s.printed_page && s.offset[1] > s.offset[0] && [1, 2].includes(s.part)), w.id);
    if (w.from_rule) { assert.equal(w.from_rule, 'civil_dawn'); assert.ok(w.start_tier !== 'documented', `${w.id}: a convention start is never documented`); assert.ok(w.to_min != null || w.duration_min > 0, w.id); }
    else { assert.ok(w.from_min >= D(w.day) && w.from_min < D(w.day) + 1440, `${w.id}: the start lies in day ${w.day}`); assert.ok(w.to_min > w.from_min, `${w.id}: an end after the start`); }
    if (w.end_tier === 'plausible-procedural') assert.match(w.end_basis, /UPPER BOUND|CONVENTION/, `${w.id}: a plausible-procedural end says whether it is a bound or a convention`);
    if (w.start_tier === 'documented') assert.match(w.start_basis, /printed/, w.id);
    assert.equal(w.partial, null);
  }
});

test('the record: every quote is found again in the Official Records text at the offsets it names (skipped when the OCR text is not on this machine)', t => {
  const TXT = { 1: path.join(BT, '../../tmp/library/or27/cu31924077699761_djvu.txt'), 2: path.join(BT, '../../tmp/library/or27/cu31924077728255_djvu.txt') };
  if (!fs.existsSync(TXT[1]) || !fs.existsSync(TXT[2])) { t.skip('OCR text not present'); return; }
  const text = { 1: fs.readFileSync(TXT[1], 'utf8'), 2: fs.readFileSync(TXT[2], 'utf8') }, norm = x => x.replace(/-\n(?=[a-z])/g, '').replace(/\s+/g, ' ').trim(), squash = x => x.replace(/[^A-Za-z0-9]+/g, '');
  let n = 0;
  for (const e of [...REC.events, ...REC.ammunition, ...REC.windows.flatMap(w => w.sources)]) {
    const rid = e.report_id; assert.match(rid, /^OR27-[12]-R\d+$/);
    const raw = norm(text[e.part].slice(e.offset[0], e.offset[1]).split('\n').filter(l => !/(CAMPAIGN|Chap\.|ETC\.|VOL\.? XXVII)/i.test(l)).join('\n')), q = norm(e.quote);
    assert.ok(squash(raw).includes(squash(q)) || raw === q, `${e.id || rid}: "${e.quote.slice(0, 50)}" is not at its offsets`); n++;
  }
  assert.ok(n > 60, 'quotes checked: ' + n);
});

test('negatives: no window outside 1 to 3 July, none for a unit with no printed start and end, none before the start of the battle, none with an end before its start', () => {
  const byUnitDay = new Map();
  for (const e of REC.events) { const k = e.unit + '|' + e.day; byUnitDay.set(k, [...(byUnitDay.get(k) || []), e]); assert.ok([1, 2, 3].includes(e.day)); }
  for (const w of REC.windows) {
    if (w.scope === 'regiment') {
      const ev = byUnitDay.get(w.units[0] + '|' + w.day) || [];
      assert.ok(ev.some(e => e.role === 'start'), `${w.id}: a window needs a printed start`); assert.ok(ev.some(e => e.role === 'end' || e.role === 'dur') || w.duration_min, `${w.id}: a window needs a printed end or duration`);
    }
    assert.ok((w.from_min == null || w.from_min >= D(1)) && (w.to_min == null || w.to_min <= D(4)), `${w.id}: inside 1 to 3 July`);
  }
  const wUnits = new Set(REC.windows.flatMap(w => w.units));
  for (const g of REC.gaps) assert.ok(!wUnits.has(g.unit), `${g.unit}: a window and a gap`);
});

test('gaps: every roster regiment on the field is a window or a registered gap with the reports read and the counts of the search; none is dropped, none doubled', () => {
  const wUnits = new Set(REC.windows.flatMap(w => w.units)), gapUnits = new Map(REC.gaps.map(g => [g.unit, g]));
  assert.equal(gapUnits.size, REC.gaps.length, 'a gap is listed once');
  for (const u of REGS) assert.ok(wUnits.has(u.id) || gapUnits.has(u.id), `${u.id} is neither windowed nor a registered gap`);
  assert.equal(REGS.length, wUnits.size + REC.gaps.length - [...gapUnits.keys()].filter(k => wUnits.has(k)).length, 'windows and gaps cover the roster exactly');
  const KINDS = ['no_report_held', 'no_own_report', 'no_clocked_fire_event', 'start_only', 'end_only', 'unpaired'];
  for (const g of REC.gaps) {
    assert.ok(KINDS.includes(g.kind) && g.why.length > 30, g.unit);
    if (g.kind === 'no_report_held') assert.equal(g.reports_read.length, 0, `${g.unit}: no report is held, so none was read`);
    if (['no_clocked_fire_event', 'start_only', 'end_only', 'unpaired'].includes(g.kind)) { assert.ok(g.own_reports.length >= 1, `${g.unit}: its own report was read`); assert.ok(g.search.every(s => s.sentences > 0 && s.sentences_with_fire_verb >= s.sentences_with_fire_verb_and_clock), g.unit); }
    if (g.kind === 'start_only') assert.ok(g.events.some(e => ['opened_fire', 'engaged', 'volley'].includes(e.class)) && !g.events.some(e => ['ceased_fire', 'fell_back', 'continued_until', 'continued_fire', 'ammo_exhausted'].includes(e.class)), g.unit);
  }
});

test('conflicts: every alternative is a declared candidate, one alternative per key and unit set, at least two per conflict; the rule is range_end and no candidate is marked as the default', () => {
  const C = new Map(REC.conflicts.map(c => [c.id, c])), groups = new Map();
  for (const w of REC.windows) {
    if (!w.conflict) { assert.equal(w.alt, null, w.id); continue; }
    const c = C.get(w.conflict); assert.ok(c, `${w.id}: conflict ${w.conflict} not declared`); assert.ok(c.candidates.some(k => k.key === w.alt), `${w.id}: ${w.alt} is no candidate of ${c.id}`);
    const g = w.conflict + '|' + w.units.join(','), a = groups.get(g) || new Set(); assert.ok(!a.has(w.alt), `${w.id}: two windows with alternative ${w.alt}`); a.add(w.alt); groups.set(g, a);
  }
  for (const [, a] of groups) assert.ok(a.size >= 2);
  for (const c of C.values()) { assert.equal(c.rule, 'range_end'); assert.match(c.register, /^EG-INFFIRE-\d+$/); assert.ok(c.candidates.every(k => !('default' in k) && !('recommended' in k)), c.id + ': no candidate is a default'); }
  for (const c of REC.event_conflicts) { assert.ok(c.alternatives.length >= 2 && new Set(c.alternatives.map(a => a.clock_min)).size >= 2, c.id); assert.match(c.register, /^EG-INFFIRE-\d+$/); }
});

test('conflicts resolve through the same rule as the guns: a choice selects one alternative, an unset choice takes the rule view and no report is picked', () => {
  const mk = (id, alt, from, to) => ({ id, units: ['u1'], day: 2, from_min: D(2) + from, to_min: D(2) + to, from_rule: null, duration_min: null, conflict: 'CF-T', alt, tier: 'documented', start_tier: 'documented', end_tier: 'documented', partial: null });
  const rec = { conflicts: [{ id: 'CF-T', rule: 'range_end', candidates: [{ key: 'a', label: 'A' }, { key: 'b', label: 'B' }] }], windows: [mk('W-a', 'a', 960, 1140), mk('W-b', 'b', 990, 1110)] };
  assert.deepEqual(resolveFireWindows(rec, { 'CF-T': 'a' }).windows.map(w => w.id), ['W-a']); assert.deepEqual(resolveFireWindows(rec, { 'CF-T': 'b' }).windows.map(w => w.id), ['W-b']);
  const unset = resolveFireWindows(rec, {}).windows; assert.equal(unset.length, 1); assert.equal(unset[0].view, 'rule', 'an unset choice is the rule view, not a pick'); assert.equal(unset[0].id, 'W-b', 'the latest start, then the earliest end: no report has the unit fire before it began or after it stopped');
  assert.deepEqual(resolveFireWindows(rec, { 'CF-T': 'zz' }).windows.map(w => w.view), ['rule'], 'a key the group does not have is the rule view');
});

test('ammunition lines: printed rounds per man with a verified quote; the play basis names the box allowance and the manuals', () => {
  assert.ok(REC.ammunition.length >= 3); for (const a of REC.ammunition) { assert.ok(a.rounds_per_man > 0 && ['supplied_per_man', 'expended_per_man'].includes(a.kind) && a.tier === 'documented', a.id); }
  assert.equal(REC.play.stock.union_box_rounds, 40); assert.deepEqual(REC.play.stock.confederate_box_rounds, [30, 40]); assert.ok(REC.play.cycle_s.min >= 20 && REC.play.cycle_s.max <= 30 + 1e-9, 'inside the three rounds a minute of the manuals');
  assert.match(REC.play.cycle_s.basis, /plausible-procedural/); assert.match(REC.play.cycle_s.basis, /Casey|Hardee/);
});
